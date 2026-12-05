from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(120), nullable=False)
    badge_class = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    detail = db.Column(db.String(200), nullable=False)
    image_filename = db.Column(db.String(300), nullable=False)
    image_alt = db.Column(db.String(300), nullable=False)
    image_container_class = db.Column(db.String(200), nullable=False, default="")
    image_class = db.Column(db.String(200), nullable=False, default="object-cover")
    is_featured = db.Column(db.Boolean, nullable=False, default=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f"<Product {self.slug!r}>"
