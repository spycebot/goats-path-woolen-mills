#!/usr/bin/env python3

# app.py
# Goats Path Woollen Mills
# developed by Terzo Technical
# (c) 2025 Shannon Douglas Ware

from datetime import datetime, timezone

from flask import Flask, render_template

from config import get_config


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or get_config())

    @app.context_processor
    def inject_current_year():
        return {"current_year": datetime.now(timezone.utc).year}

    @app.route("/")
    def home():
        return render_template("index.html")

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
