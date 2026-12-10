from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, g, request

from .db import get_db
from .errors import ApiError


def create_token(user_id):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(hours=current_app.config["TOKEN_HOURS"]),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def unauthorized():
    return ApiError("UNAUTHORIZED", "Please log in.", 401)


def load_current_user():
    """Check the token and return the user it belongs to."""
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise unauthorized()
    try:
        payload = jwt.decode(
            token,
            current_app.config["SECRET_KEY"],
            algorithms=["HS256"],
            options={"require": ["exp", "sub"]},
        )
    except jwt.InvalidTokenError as error:
        raise unauthorized() from error

    # Read the user again, so a changed role takes effect immediately.
    cursor = get_db().cursor(dictionary=True)
    cursor.execute(
        "SELECT id, full_name, email, phone, role FROM users WHERE id = %s",
        (payload["sub"],),
    )
    user = cursor.fetchone()
    cursor.close()
    if user is None:
        raise unauthorized()
    return user


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.user = load_current_user()
        return view(*args, **kwargs)

    return wrapper


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.user = load_current_user()  # 401 if not logged in
        if g.user["role"] != "admin":
            raise ApiError("FORBIDDEN", "Admin access only.", 403)
        return view(*args, **kwargs)

    return wrapper
