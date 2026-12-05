from unittest.mock import patch

from fallback_products import FEATURED_PRODUCTS
from models import Product, db


def test_homepage_falls_back_to_static_list_when_db_is_empty(client):
    response = client.get("/")
    assert response.status_code == 200
    assert FEATURED_PRODUCTS[0].name.encode() in response.data


def test_homepage_uses_db_products_when_present(app, client):
    with app.app_context():
        db.session.add(
            Product(
                slug="test-product",
                name="Test Product From DB",
                category="Test Category",
                badge_class="bg-stone-100 text-stone-600",
                description="A product that only exists in the test database.",
                detail="1 unit",
                image_filename="wool-not-found.png",
                image_alt="Test product",
                is_featured=True,
                sort_order=0,
            )
        )
        db.session.commit()

    response = client.get("/")
    assert response.status_code == 200
    assert b"Test Product From DB" in response.data
    assert FEATURED_PRODUCTS[0].name.encode() not in response.data


def test_homepage_falls_back_if_the_query_errors(client):
    with patch("app.Product") as mock_product:
        mock_product.query.filter_by.side_effect = Exception("db unreachable")
        response = client.get("/")

    assert response.status_code == 200
    assert FEATURED_PRODUCTS[0].name.encode() in response.data
