from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models import CartItem, Product
from ..schemas import CartItemSchema
from flask_jwt_extended import jwt_required, get_jwt_identity

cart_bp = Blueprint("cart", __name__)
cart_schema = CartItemSchema()
carts_schema = CartItemSchema(many=True)


def _safe_user_id():
    """Convert JWT identity to int; return (user_id, error_response_or_None)."""
    identity = get_jwt_identity()
    try:
        return int(identity), None
    except Exception:
        return None, (jsonify({"msg": "Invalid token identity"}), 401)


@cart_bp.route("/", methods=["GET"])
@jwt_required()
def get_cart():
    user_id, err = _safe_user_id()
    if err:
        return err
    items = CartItem.query.filter_by(user_id=user_id).all()
    return carts_schema.jsonify(items), 200


@cart_bp.route("/add", methods=["POST"])
@jwt_required()
def add_to_cart():
    user_id, err = _safe_user_id()
    if err:
        return err

    data = request.get_json() or {}
    product_id = data.get("product_id")
    if product_id is None:
        return jsonify({"msg": "product_id required"}), 400

    try:
        qty = int(data.get("quantity", 1))
        if qty < 1:
            raise ValueError()
    except Exception:
        return jsonify({"msg": "quantity must be a positive integer"}), 400

    # ensure product exists (will raise 404 if not)
    product = Product.query.get_or_404(product_id)

    item = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()
    if item:
        item.quantity = item.quantity + qty
    else:
        item = CartItem(user_id=user_id, product_id=product_id, quantity=qty)
        db.session.add(item)

    db.session.commit()
    return cart_schema.jsonify(item), 201


@cart_bp.route("/remove/<int:item_id>", methods=["DELETE"])
@jwt_required()
def remove_cart(item_id):
    user_id, err = _safe_user_id()
    if err:
        return err

    item = CartItem.query.get_or_404(item_id)
    if item.user_id != user_id:
        return jsonify({"msg": "Not allowed"}), 403

    db.session.delete(item)
    db.session.commit()
    return jsonify({"msg": "removed"}), 200
