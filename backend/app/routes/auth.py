import mysql.connector
from flask import Blueprint, g, jsonify
from mysql.connector import errorcode
from werkzeug.security import check_password_hash, generate_password_hash

from ..auth import create_token, login_required
from ..db import get_db
from ..errors import ApiError
from ..validators import get_json_object, validate_login, validate_registration

auth_bp = Blueprint("auth", __name__)

# Used when the email is unknown, so both failures take a similar time.
DUMMY_HASH = generate_password_hash("not-a-real-password")


@auth_bp.post("/register")
def register():
    full_name, email, phone, password = validate_registration(get_json_object())

    cursor = get_db().cursor()
    try:
        cursor.execute(
            "INSERT INTO users (full_name, email, phone, password_hash, role) "
            "VALUES (%s, %s, %s, %s, 'user')",
            (full_name, email, phone, generate_password_hash(password)),
        )
        user_id = cursor.lastrowid
    except mysql.connector.IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            raise ApiError(
                "EMAIL_ALREADY_EXISTS", "This email is already registered.", 409
            ) from error
        raise
    finally:
        cursor.close()

    user = {
        "id": user_id,
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "role": "user",
    }
    return jsonify(success=True, data={"user": user}), 201


@auth_bp.post("/login")
def login():
    email, password = validate_login(get_json_object())

    cursor = get_db().cursor(dictionary=True)
    cursor.execute(
        "SELECT id, full_name, email, phone, role, password_hash "
        "FROM users WHERE email = %s",
        (email,),
    )
    user = cursor.fetchone()
    cursor.close()

    password_hash = user.pop("password_hash") if user else DUMMY_HASH
    if not check_password_hash(password_hash, password) or user is None:
        raise ApiError("INVALID_CREDENTIALS", "Wrong email or password.", 401)

    return jsonify(success=True, data={"token": create_token(user["id"]), "user": user})


@auth_bp.get("/me")
@login_required
def me():
    return jsonify(success=True, data={"user": g.user})
