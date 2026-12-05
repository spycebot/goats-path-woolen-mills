#!/usr/bin/env python3
"""Seed (or re-seed) the products table with the current featured lots.

Run from the repo root with the app's venv active and DATABASE_URL pointing
at the real database:

    python scripts/seed_db.py

Safe to re-run: upserts by slug rather than duplicating rows.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from fallback_products import FEATURED_PRODUCTS
from models import Product, db


def seed():
    app = create_app()
    with app.app_context():
        for index, item in enumerate(FEATURED_PRODUCTS):
            product = Product.query.filter_by(slug=item.slug).first()
            if product is None:
                product = Product(slug=item.slug)
                db.session.add(product)

            product.name = item.name
            product.category = item.category
            product.badge_class = item.badge_class
            product.description = item.description
            product.detail = item.detail
            product.image_filename = item.image_filename
            product.image_alt = item.image_alt
            product.image_container_class = item.image_container_class
            product.image_class = item.image_class
            product.is_featured = True
            product.sort_order = index

        db.session.commit()
        print(f"Seeded {len(FEATURED_PRODUCTS)} product(s).")


if __name__ == "__main__":
    seed()
