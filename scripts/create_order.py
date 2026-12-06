#!/usr/bin/env python3
"""Create a private order link for a customer who's agreed on price/stock by email.

No admin UI exists yet (that's Sprint 6) — until then, this is how staff turn
an email enquiry into a payable order. Prints the private order URL to send
to the customer; nothing else needs to be shared or typed anywhere sensitive.

Usage:
    python scripts/create_order.py \
        --name "Jane Doe" --email jane@example.com \
        --description "8kg KNOLL knitting wool, navy" \
        --amount 45.00 [--currency EUR] [--base-url https://goatspathwoollenmills.com]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from models import Order, db


def create_order(name, email, description, amount, currency, base_url):
    app = create_app()
    with app.app_context():
        order = Order(
            customer_name=name,
            customer_email=email,
            description=description,
            amount=amount,
            currency=currency,
        )
        db.session.add(order)
        db.session.commit()

        url = f"{base_url.rstrip('/')}/order/{order.token}"
        print(f"Order #{order.id} created for {name} — {amount:.2f} {currency}")
        print(f"Send this link to the customer:\n{url}")
        return url


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Customer's full name")
    parser.add_argument("--email", required=True, help="Customer's email address")
    parser.add_argument("--description", required=True, help="What they're buying")
    parser.add_argument("--amount", required=True, type=float, help="Amount due, e.g. 45.00")
    parser.add_argument("--currency", default="EUR", help="ISO currency code (default: EUR)")
    parser.add_argument(
        "--base-url",
        default="https://goatspathwoollenmills.com",
        help="Site base URL to build the order link from",
    )
    args = parser.parse_args()

    create_order(
        args.name, args.email, args.description, args.amount, args.currency, args.base_url
    )


if __name__ == "__main__":
    main()
