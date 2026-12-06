import secrets
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Possible values for Order.status and the SumUp checkout `status` field they
# mirror. See docs/project-plan.md Sprint 5 and the SumUp Checkouts API.
ORDER_STATUSES = ("PENDING", "PAID", "FAILED", "EXPIRED")


def generate_order_token():
    # Unguessable, non-sequential — this token is the private order link, so
    # it must not be enumerable like an autoincrement id would be.
    return secrets.token_urlsafe(24)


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


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(
        db.String(64), unique=True, nullable=False, default=generate_order_token, index=True
    )
    customer_name = db.Column(db.String(200), nullable=False)
    customer_email = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(3), nullable=False, default="EUR")
    status = db.Column(db.String(20), nullable=False, default="PENDING")

    # Details of the most recent SumUp checkout attempt for this order. Null
    # until pay_order() creates the first one; overwritten (with a freshly
    # generated reference) on each retry, since SumUp checkout_reference
    # values must be unique and a hosted session expires after 30 minutes.
    sumup_checkout_reference = db.Column(db.String(80), unique=True, nullable=True)
    sumup_checkout_id = db.Column(db.String(100), unique=True, nullable=True)
    hosted_checkout_url = db.Column(db.String(500), nullable=True)

    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self):
        return f"<Order {self.token!r} {self.status}>"
