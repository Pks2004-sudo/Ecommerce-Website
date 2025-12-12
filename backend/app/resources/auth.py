from flask import Blueprint, request, jsonify
from ..extensions import db, bcrypt
from ..models import User
from ..schemas import UserSchema
from flask_jwt_extended import create_access_token
from datetime import datetime

auth_bp = Blueprint("auth", __name__)
user_schema = UserSchema()

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    name = data.get("name")

    if not email or not password:
        return jsonify({"msg":"email and password required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"msg":"User already exists"}), 400

    pwd_hash = bcrypt.generate_password_hash(password).decode("utf-8")
    user = User(email=email, password_hash=pwd_hash, name=name)
    db.session.add(user)
    db.session.commit()
    return user_schema.jsonify(user), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")
        user = User.query.filter_by(email=email).first()

        if not user or not bcrypt.check_password_hash(user.password_hash, password):
            return {"msg": "Invalid credentials"}, 401

        # ❗ Fix identity issue (Subject must be a string)
        token = create_access_token(identity=str(user.id))

        return {"access_token": token, "user": user_schema.dump(user)}, 200

    except Exception as e:
        import traceback
        return {
            "msg": str(e),
            "error_type": type(e).__name__,
            "trace": traceback.format_exc()
        }, 500
