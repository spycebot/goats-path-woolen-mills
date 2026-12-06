from unittest.mock import patch

from models import Order, db
from sumup_client import SumUpError


def make_order(app, **overrides):
    with app.app_context():
        order = Order(
            customer_name="Jane Doe",
            customer_email="jane@example.com",
            description="8kg KNOLL knitting wool, navy",
            amount=45.00,
            currency="EUR",
            **overrides,
        )
        db.session.add(order)
        db.session.commit()
        db.session.refresh(order)
        token = order.token
    return token


def test_order_review_page_shows_order_details(app, client):
    token = make_order(app)
    response = client.get(f"/order/{token}")
    assert response.status_code == 200
    assert b"8kg KNOLL knitting wool, navy" in response.data
    assert b"Jane Doe" in response.data
    assert b"45.00" in response.data


def test_unknown_order_token_returns_404(client):
    response = client.get("/order/does-not-exist")
    assert response.status_code == 404


def test_paid_order_review_redirects_to_status(app, client):
    token = make_order(app, status="PAID")
    response = client.get(f"/order/{token}", follow_redirects=False)
    assert response.status_code == 302
    assert response.location.endswith(f"/order/{token}/status")


def test_pay_order_creates_checkout_and_redirects_to_sumup(app, client):
    token = make_order(app)
    fake_checkout = {
        "id": "co_123",
        "status": "PENDING",
        "hosted_checkout_url": "https://pay.sumup.com/checkout/co_123",
    }
    with patch("app.sumup_client.create_checkout", return_value=fake_checkout) as mock_create:
        response = client.post(f"/order/{token}/pay", follow_redirects=False)

    assert response.status_code == 302
    assert response.location == "https://pay.sumup.com/checkout/co_123"
    assert mock_create.call_count == 1

    with app.app_context():
        order = Order.query.filter_by(token=token).first()
        assert order.sumup_checkout_id == "co_123"
        assert order.hosted_checkout_url == "https://pay.sumup.com/checkout/co_123"
        assert order.status == "PENDING"


def test_pay_order_reuses_live_session_instead_of_creating_a_duplicate(app, client):
    token = make_order(
        app,
        status="PENDING",
        sumup_checkout_id="co_existing",
        sumup_checkout_reference="existing-ref",
        hosted_checkout_url="https://pay.sumup.com/checkout/co_existing",
    )
    with patch("app.sumup_client.get_checkout", return_value={"status": "PENDING"}) as mock_get, \
         patch("app.sumup_client.create_checkout") as mock_create:
        response = client.post(f"/order/{token}/pay", follow_redirects=False)

    assert response.status_code == 302
    assert response.location == "https://pay.sumup.com/checkout/co_existing"
    mock_get.assert_called_once_with("testing-sumup-api-key", "co_existing")
    mock_create.assert_not_called()


def test_pay_order_already_paid_redirects_to_status_without_calling_sumup(app, client):
    token = make_order(app, status="PAID")
    with patch("app.sumup_client.create_checkout") as mock_create:
        response = client.post(f"/order/{token}/pay", follow_redirects=False)

    assert response.status_code == 302
    assert response.location.endswith(f"/order/{token}/status")
    mock_create.assert_not_called()


def test_pay_order_shows_error_if_sumup_api_fails(app, client):
    token = make_order(app)
    with patch("app.sumup_client.create_checkout", side_effect=SumUpError("boom")):
        response = client.post(f"/order/{token}/pay")

    assert response.status_code == 502
    assert b"couldn&#39;t start the payment" in response.data or b"try again shortly" in response.data


def test_pay_order_shows_error_if_sumup_not_configured(app, client):
    token = make_order(app)
    app.config["SUMUP_API_KEY"] = None
    response = client.post(f"/order/{token}/pay")

    assert response.status_code == 503
    assert b"temporarily unavailable" in response.data


def test_order_status_page_re_verifies_with_sumup_and_updates_status(app, client):
    token = make_order(app, status="PENDING", sumup_checkout_id="co_456")
    with patch("app.sumup_client.get_checkout", return_value={"status": "PAID"}):
        response = client.get(f"/order/{token}/status")

    assert response.status_code == 200
    assert b"Thank You" in response.data

    with app.app_context():
        order = Order.query.filter_by(token=token).first()
        assert order.status == "PAID"


def test_order_status_page_never_trusts_a_redirect_without_reverifying(app, client):
    # Simulate someone hitting the redirect_url with the order still PENDING
    # in SumUp's own system — the page must not show "Paid" just because the
    # customer's browser arrived here.
    token = make_order(app, status="PENDING", sumup_checkout_id="co_789")
    with patch("app.sumup_client.get_checkout", return_value={"status": "FAILED"}):
        response = client.get(f"/order/{token}/status")

    assert b"Something Went Wrong" in response.data
    with app.app_context():
        order = Order.query.filter_by(token=token).first()
        assert order.status == "FAILED"


def test_order_status_page_falls_back_to_last_known_status_if_sumup_is_unreachable(app, client):
    token = make_order(app, status="PENDING", sumup_checkout_id="co_999")
    with patch("app.sumup_client.get_checkout", side_effect=SumUpError("unreachable")):
        response = client.get(f"/order/{token}/status")

    assert response.status_code == 200
    assert b"Confirming Your Payment" in response.data


def test_webhook_updates_order_status_after_reverifying(app, client):
    token = make_order(app, status="PENDING", sumup_checkout_id="co_abc")
    with patch("app.sumup_client.get_checkout", return_value={"status": "PAID"}):
        response = client.post("/webhooks/sumup", json={"event_type": "CHECKOUT_STATUS_CHANGED", "id": "co_abc"})

    assert response.status_code == 200
    with app.app_context():
        order = Order.query.filter_by(token=token).first()
        assert order.status == "PAID"


def test_webhook_ignores_unknown_checkout_id(client):
    response = client.post("/webhooks/sumup", json={"event_type": "CHECKOUT_STATUS_CHANGED", "id": "not-a-real-checkout"})
    assert response.status_code == 200


def test_webhook_ignores_malformed_payload(client):
    response = client.post("/webhooks/sumup", data="not json", content_type="text/plain")
    assert response.status_code == 200


def test_webhook_never_trusts_its_own_payload_for_status(app, client):
    # The real SumUp webhook payload never carries a status at all, but
    # guard against a malicious/malformed one trying to smuggle one in too.
    token = make_order(app, status="PENDING", sumup_checkout_id="co_def")
    with patch("app.sumup_client.get_checkout", return_value={"status": "PENDING"}):
        response = client.post(
            "/webhooks/sumup",
            json={"event_type": "CHECKOUT_STATUS_CHANGED", "id": "co_def", "status": "PAID"},
        )

    assert response.status_code == 200
    with app.app_context():
        order = Order.query.filter_by(token=token).first()
        assert order.status == "PENDING"
