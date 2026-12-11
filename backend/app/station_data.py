"""Station and charger queries and input checks shared by both route files."""
import math
import re

from .db import get_db
from .errors import ApiError
from .validators import validation_error

CONNECTOR_TYPES = ("CCS2", "CHAdeMO", "Type2")
CHARGER_STATUSES = ("available", "maintenance", "inactive")
CODE_PATTERN = re.compile(r"[A-Za-z0-9-]{1,20}")

STATION_FIELDS = ("name", "address", "city", "is_active")
CHARGER_FIELDS = ("charger_code", "connector_type", "power_kw", "price_per_kwh", "status")


def query(sql, values=()):
    cursor = get_db().cursor(dictionary=True)
    cursor.execute(sql, values)
    rows = cursor.fetchall()
    cursor.close()
    return rows


def execute(sql, values):
    cursor = get_db().cursor()
    cursor.execute(sql, values)
    new_id = cursor.lastrowid
    cursor.close()
    return new_id


def not_found(what):
    return ApiError("NOT_FOUND", f"{what} not found.", 404)


def get_station(station_id):
    rows = query(
        "SELECT id, name, address, city, is_active FROM stations WHERE id = %s",
        (station_id,),
    )
    if not rows:
        raise not_found("Station")
    rows[0]["is_active"] = bool(rows[0]["is_active"])
    return rows[0]


def format_charger(row):
    row["power_kw"] = float(row["power_kw"])
    row["price_per_kwh"] = float(row["price_per_kwh"])
    return row


CHARGER_SELECT = (
    "SELECT id, station_id, charger_code, connector_type, power_kw, "
    "price_per_kwh, status FROM chargers "
)


def get_chargers(station_id):
    rows = query(CHARGER_SELECT + "WHERE station_id = %s ORDER BY id", (station_id,))
    return [format_charger(row) for row in rows]


def get_charger(charger_id):
    rows = query(CHARGER_SELECT + "WHERE id = %s", (charger_id,))
    if not rows:
        raise not_found("Charger")
    return format_charger(rows[0])


def list_stations(only_active, city="", search=""):
    conditions, values = [], []
    if only_active:
        conditions.append("s.is_active = TRUE")
    if city:
        conditions.append("s.city = %s")
        values.append(city)
    if search:
        escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        conditions.append("(s.name LIKE %s OR s.address LIKE %s)")
        values += [f"%{escaped}%", f"%{escaped}%"]
    where = "WHERE " + " AND ".join(conditions) if conditions else ""

    rows = query(
        "SELECT s.id, s.name, s.address, s.city, s.is_active, "
        "       COUNT(c.id) AS charger_count, "
        "       COALESCE(SUM(c.status = 'available'), 0) AS available_count "
        "FROM stations s LEFT JOIN chargers c ON c.station_id = s.id "
        f"{where} "
        "GROUP BY s.id, s.name, s.address, s.city, s.is_active "
        "ORDER BY s.city, s.name",
        values,
    )
    for row in rows:
        row["is_active"] = bool(row["is_active"])
        row["available_count"] = int(row["available_count"])
    return rows


def check_text(value, low, high):
    if isinstance(value, str) and low <= len(value.strip()) <= high:
        return value.strip(), None
    return None, f"Enter {low} to {high} characters."


def check_number(value, low, high):
    # bool is a kind of int in Python, so reject it first.
    is_number = isinstance(value, (int, float)) and not isinstance(value, bool)
    if is_number and low <= value <= high and math.isfinite(value):
        return value, None
    return None, f"Enter a number from {low} to {high}."


def check_choice(value, choices):
    if value in choices:
        return value, None
    return None, "Use one of: " + ", ".join(choices) + "."


def check_code(value):
    if isinstance(value, str) and CODE_PATTERN.fullmatch(value.strip()):
        return value.strip().upper(), None
    return None, "Use 1 to 20 letters, numbers or hyphens."


def check_bool(value):
    if isinstance(value, bool):
        return value, None
    return None, "Use true or false."


CHECKS = {
    "name": lambda value: check_text(value, 2, 100),
    "address": lambda value: check_text(value, 5, 255),
    "city": lambda value: check_text(value, 2, 80),
    "is_active": check_bool,
    "charger_code": check_code,
    "connector_type": lambda value: check_choice(value, CONNECTOR_TYPES),
    "power_kw": lambda value: check_number(value, 1, 1000),
    "price_per_kwh": lambda value: check_number(value, 0, 1000),
    "status": lambda value: check_choice(value, CHARGER_STATUSES),
}


def validate_fields(data, allowed, required=()):
    """Return only the allowed fields, after checking each one."""
    clean, errors = {}, {}
    for field in allowed:
        if field in data:
            clean[field], error = CHECKS[field](data[field])
            if error:
                errors[field] = error
        elif field in required:
            errors[field] = "This field is required."
    if errors:
        raise validation_error(errors)
    if not clean:
        raise validation_error({"body": "Send at least one of: " + ", ".join(allowed)})
    return clean
