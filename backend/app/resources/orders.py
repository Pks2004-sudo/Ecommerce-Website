from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models import CartItem, Order, OrderItem, Product
from ..schemas import OrderSchema
from flask_jwt_extended import jwt_required, get_jwt_identity

orders_bp = Blueprint("orders", __name__)
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)

@orders_bp.route("/", methods=["POST"])
@jwt_required()
def place_order():
    user_id = get_jwt_identity()
    # simple implementation: take all cart items
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    if not cart_items:
        return jsonify({"msg":"cart is empty"}), 400

    total = 0
    order = Order(user_id=user_id, total=0)
    db.session.add(order)
    db.session.flush()  # get order.id

    for ci in cart_items:
        product = Product.query.get(ci.product_id)
        line_total = product.price * ci.quantity
        total += line_total
        oi = OrderItem(
            order_id=order.id,
            product_id=product.id,
            title=product.title,
            price=product.price,
            quantity=ci.quantity
        )
        db.session.add(oi)
        db.session.delete(ci)  # remove cart
    order.total = total
    db.session.commit()
    return order_schema.jsonify(order), 201

@orders_bp.route("/", methods=["GET"])
@jwt_required()
def list_orders():
    user_id = get_jwt_identity()
    orders = Order.query.filter_by(user_id=user_id).all()
    return orders_schema.jsonify(orders)
