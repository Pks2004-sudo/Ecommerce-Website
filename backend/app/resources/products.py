from flask import Blueprint, request, jsonify, current_app, url_for
from ..extensions import db
from ..models import Product, Category
from ..schemas import ProductSchema, CategorySchema
from ..utils import save_file
from flask_jwt_extended import jwt_required, get_jwt_identity

products_bp = Blueprint("products", __name__)
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
category_schema = CategorySchema()
categories_schema = CategorySchema(many=True)

# list products with pagination/search
@products_bp.route("/", methods=["GET"])
def list_products():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 12))
    q = request.args.get("q")
    query = Product.query
    if q:
        query = query.filter(Product.title.ilike(f"%{q}%"))
    pag = query.order_by(Product.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    items = pag.items
    return jsonify({
        "products": products_schema.dump(items),
        "total": pag.total,
        "pages": pag.pages,
        "page": page
    })

@products_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    p = Product.query.get_or_404(product_id)
    return product_schema.jsonify(p)

# create product (admin)
@products_bp.route("/", methods=["POST"])
@jwt_required()
def create_product():
    user_id = get_jwt_identity()
    # you should verify user is admin in real app
    data = request.form.to_dict()
    title = data.get("title")
    price = data.get("price")
    category_id = data.get("category_id")

    file = request.files.get("image")
    image_filename = save_file(file) if file else None

    product = Product(
        title=title,
        description=data.get("description"),
        price=float(price) if price else 0.0,
        quantity=int(data.get("quantity") or 0),
        image=image_filename,
        category_id=category_id
    )
    db.session.add(product)
    db.session.commit()
    return product_schema.jsonify(product), 201

@products_bp.route("/categories", methods=["GET"])
def list_categories():
    cats = Category.query.all()
    return categories_schema.jsonify(cats)
