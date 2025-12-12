# app/__init__.py
import os
from flask import Flask, jsonify
from .config import Config
from .extensions import db, migrate, jwt, ma, bcrypt, cors

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    ma.init_app(app)
    bcrypt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # Import and register blueprints AFTER extensions are initialized
    # (this avoids circular import problems)
    from .resources.auth import auth_bp
    from .resources.products import products_bp
    from .resources.cart import cart_bp
    from .resources.orders import orders_bp
    from .resources.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(products_bp, url_prefix="/api/products")
    app.register_blueprint(cart_bp, url_prefix="/api/cart")
    app.register_blueprint(orders_bp, url_prefix="/api/orders")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")

    # Error handlers (return JSON)
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"message": "Resource not found"}), 404

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"message": "Bad request"}), 400

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"message": "Method Not Allowed"}), 405

    return app
