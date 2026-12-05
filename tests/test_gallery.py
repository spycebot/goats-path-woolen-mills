from unittest.mock import patch

from markupsafe import escape

from fallback_products import FEATURED_PRODUCTS
from models import Product, db


def test_gallery_falls_back_to_static_list_when_db_is_empty(client):
    response = client.get("/gallery")
    assert response.status_code == 200
    assert FEATURED_PRODUCTS[0].name.encode() in response.data


def test_gallery_includes_non_featured_products_that_the_homepage_omits(app, client):
    with app.app_context():
        db.session.add(
            Product(
                slug="not-featured",
                name="Not Featured Product",
                category="Test Category",
                badge_class="bg-stone-100 text-stone-600",
                description="A product that exists but isn't featured on the homepage.",
                detail="1 unit",
                image_filename="wool-not-found.png",
                image_alt="Test product",
                is_featured=False,
                sort_order=0,
            )
        )
        db.session.commit()

    home_response = client.get("/")
    gallery_response = client.get("/gallery")

    assert b"Not Featured Product" not in home_response.data
    assert b"Not Featured Product" in gallery_response.data


def test_gallery_falls_back_if_the_query_errors(client):
    with patch("app.Product") as mock_product:
        mock_product.query.order_by.side_effect = Exception("db unreachable")
        response = client.get("/gallery")

    assert response.status_code == 200
    assert FEATURED_PRODUCTS[0].name.encode() in response.data


def test_gallery_renders_a_filter_button_per_category(client):
    response = client.get("/gallery")
    categories = {product.category for product in FEATURED_PRODUCTS}
    for category in categories:
        assert str(escape(category)).encode() in response.data
