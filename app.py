#!/usr/bin/env python3

# app.py
# Goats Path Woollen Mills
# developed by Terzo Technical
# (c) 2025 Shannon Douglas Ware

import secrets
from datetime import datetime, timezone

from flask import Flask, redirect, render_template, request, url_for
from flask_migrate import Migrate

import sumup_client
from config import get_config
from fallback_products import FEATURED_PRODUCTS
from models import Order, Product, db
from sumup_client import SumUpError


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

    @app.route("/order/<token>")
    def order_review(token):
        order = Order.query.filter_by(token=token).first_or_404()
        if order.status == "PAID":
            return redirect(url_for("order_status", token=token))
        return render_template("order_review.html", order=order)

    @app.route("/order/<token>/pay", methods=["POST"])
    def pay_order(token):
        order = Order.query.filter_by(token=token).first_or_404()

        if order.status == "PAID":
            return redirect(url_for("order_status", token=token))

        api_key = app.config.get("SUMUP_API_KEY")
        merchant_code = app.config.get("SUMUP_MERCHANT_CODE")
        if not api_key or not merchant_code:
            app.logger.error(
                "SumUp credentials are not configured; cannot start payment for order %s",
                token,
            )
            return render_template(
                "order_review.html",
                order=order,
                error="Payment processing is temporarily unavailable. Please contact us directly.",
            ), 503

        # Reuse a still-live hosted session rather than starting a duplicate
        # one — SumUp sessions last 30 minutes, and checkout_reference must
        # be unique, so re-verify first instead of assuming it's expired.
        if order.sumup_checkout_id and order.status == "PENDING":
            try:
                remote = sumup_client.get_checkout(api_key, order.sumup_checkout_id)
            except SumUpError:
                app.logger.warning(
                    "Could not re-verify existing checkout for order %s", token, exc_info=True
                )
                remote = None
            if remote and remote.get("status") == "PENDING" and order.hosted_checkout_url:
                return redirect(order.hosted_checkout_url)

        reference = f"{order.token}-{secrets.token_hex(4)}"
        try:
            checkout = sumup_client.create_checkout(
                api_key=api_key,
                merchant_code=merchant_code,
                checkout_reference=reference,
                amount=float(order.amount),
                currency=order.currency,
                description=order.description,
                redirect_url=url_for("order_status", token=token, _external=True),
                return_url=url_for("sumup_webhook", _external=True),
            )
        except SumUpError:
            app.logger.error(
                "Failed to create SumUp checkout for order %s", token, exc_info=True
            )
            return render_template(
                "order_review.html",
                order=order,
                error="We couldn't start the payment just now — please try again shortly or contact us.",
            ), 502

        order.sumup_checkout_reference = reference
        order.sumup_checkout_id = checkout["id"]
        order.hosted_checkout_url = checkout["hosted_checkout_url"]
        order.status = "PENDING"
        db.session.commit()

        return redirect(order.hosted_checkout_url)

    @app.route("/order/<token>/status")
    def order_status(token):
        order = Order.query.filter_by(token=token).first_or_404()

        api_key = app.config.get("SUMUP_API_KEY")
        if order.sumup_checkout_id and order.status != "PAID" and api_key:
            try:
                remote = sumup_client.get_checkout(api_key, order.sumup_checkout_id)
                new_status = remote.get("status")
                if new_status and new_status != order.status:
                    order.status = new_status
                    db.session.commit()
            except SumUpError:
                # Keep showing the last confirmed status rather than erroring
                # — the customer can refresh, and the webhook will retry too.
                app.logger.warning(
                    "Could not verify SumUp checkout status for order %s", token, exc_info=True
                )

        return render_template("order_status.html", order=order)

    @app.route("/webhooks/sumup", methods=["POST"])
    def sumup_webhook():
        # SumUp's webhook payload only ever carries {event_type, id} — no
        # status, no signature. It's a nudge to re-check, never a source of
        # truth. See docs/security/threat-model.md Sprint 5 for why this is
        # safe: an attacker can only trigger a re-check of a real checkout
        # id, never set a status directly.
        payload = request.get_json(silent=True) or {}
        checkout_id = payload.get("id")
        if not checkout_id:
            return "", 200

        order = Order.query.filter_by(sumup_checkout_id=checkout_id).first()
        if order is None:
            app.logger.warning("Webhook received for unknown SumUp checkout id %s", checkout_id)
            return "", 200

        api_key = app.config.get("SUMUP_API_KEY")
        if order.status != "PAID" and api_key:
            try:
                remote = sumup_client.get_checkout(api_key, checkout_id)
                new_status = remote.get("status")
                if new_status and new_status != order.status:
                    order.status = new_status
                    db.session.commit()
            except SumUpError:
                app.logger.warning(
                    "Webhook re-verification failed for checkout %s", checkout_id, exc_info=True
                )

        return "", 200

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
