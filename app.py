#!/usr/bin/env python3

# app.py
# Goats Path Woollen Mills
# developed by Terzo Technical
# (c) 2025 Shannon Douglas Ware

from datetime import datetime, timezone

from flask import Flask, render_template
from flask_migrate import Migrate

from config import get_config
from fallback_products import FEATURED_PRODUCTS
from models import Product, db


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or get_config())

    db.init_app(app)
    Migrate(app, db)

    @app.context_processor
    def inject_current_year():
        return {"current_year": datetime.now(timezone.utc).year}

    def load_products(query_fn):
        try:
            products = query_fn()
            if not products:
                products = FEATURED_PRODUCTS
        except Exception:
            # Database not provisioned yet, or briefly unreachable — never
            # let a product listing 500 over it. See docs/project-plan.md Sprint 3.
            app.logger.warning(
                "Product query failed; serving static fallback", exc_info=True
            )
            products = FEATURED_PRODUCTS
        return products

    @app.route("/")
    def home():
        products = load_products(
            lambda: Product.query.filter_by(is_featured=True)
            .order_by(Product.sort_order, Product.id)
            .all()
        )
        return render_template("index.html", products=products)

    @app.route("/gallery")
    def gallery():
        products = load_products(
            lambda: Product.query.order_by(Product.sort_order, Product.id).all()
        )
        categories = sorted({product.category for product in products})
        return render_template("gallery.html", products=products, categories=categories)

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.get('/contact')
    def contact():
        return render_template('contact.html')

    @app.get('/terms')
    def terms():
        return render_template('terms.html')

    @app.get('/privacy')
    def privacy():
        return render_template('privacy.html')

    @app.errorhandler(404)
    def not_found(e):
        return render_template('error_404.html'), 404

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=app.config["DEBUG"], host='0.0.0.0')
