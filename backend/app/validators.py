import re

from flask import request

from .errors import ApiError

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_PATTERN = re.compile(r"^[6-9][0-9]{9}$")


def validation_error(details):
    return ApiError("VALIDATION_ERROR", "Please check your input.", 400, details)


def get_json_object():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise validation_error({"body": "Send a JSON object."})
    return data


def text(data, field):
    """Return the field if it is text, otherwise an empty string."""
    value = data.get(field)
    return value if isinstance(value, str) else ""


def validate_registration(data):
    full_name = text(data, "full_name").strip()
    email = text(data, "email").strip().lower()
    phone = text(data, "phone").strip()
    password = text(data, "password")
    errors = {}

    if not 2 <= len(full_name) <= 100:
        errors["full_name"] = "Enter 2 to 100 characters."
    if len(email) > 150 or not EMAIL_PATTERN.match(email):
        errors["email"] = "Enter a valid email address."
    if not PHONE_PATTERN.fullmatch(phone):
        errors["phone"] = "Enter 10 digits starting with 6, 7, 8 or 9."
    if not (
        8 <= len(password) <= 64
        and re.search(r"[A-Za-z]", password)
        and re.search(r"[0-9]", password)
    ):
        errors["password"] = "Use 8 to 64 characters with a letter and a number."

    if errors:
        raise validation_error(errors)
    return full_name, email, phone, password


def validate_login(data):
    email = text(data, "email").strip().lower()
    password = text(data, "password")
    errors = {}

    if not email or len(email) > 150:
        errors["email"] = "Email is required."
    if not password or len(password) > 64:
        errors["password"] = "Password is required."

    if errors:
        raise validation_error(errors)
    return email, password
