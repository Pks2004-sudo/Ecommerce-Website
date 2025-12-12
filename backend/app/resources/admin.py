from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models import Product, Category
from ..schemas import ProductSchema, CategorySchema
from flask_jwt_extended import jwt_required, get_jwt_identity

admin_bp = Blueprint("admin", __name__)
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
category_schema = CategorySchema()
categories_schema = CategorySchema(many=True)

# create category
@admin_bp.route("/categories", methods=["POST"])
@jwt_required()
def create_category():
    # Should check admin privileges in production
    data = request.get_json()
    name = data.get("name")
    if not name:
        return jsonify({"msg":"name required"}), 400
    cat = Category(name=name, description=data.get("description"))
    db.session.add(cat)
    db.session.commit()
    return category_schema.jsonify(cat), 201

# list all products (admin)
@admin_bp.route("/products", methods=["GET"])
@jwt_required()
def admin_list_products():
    prods = Product.query.all()
    return products_schema.jsonify(prods)
