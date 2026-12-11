"""Authenticated booking APIs with charger-row locking to prevent overlaps."""
from datetime import datetime
from flask import Blueprint, g, jsonify, request

from ..auth import login_required
from ..db import get_db
from ..errors import ApiError
from ..validators import get_json_object, validation_error

bookings_bp = Blueprint("bookings", __name__)
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def parse_time(value, field):
    if not isinstance(value, str):
        raise validation_error({field: "Use YYYY-MM-DD HH:MM:SS."})
    try:
        return datetime.strptime(value, TIME_FORMAT)
    except ValueError as error:
        raise validation_error({field: "Use YYYY-MM-DD HH:MM:SS."}) from error


def fmt(row, *fields):
    for field in fields:
        if row.get(field) is not None:
            row[field] = row[field].strftime(TIME_FORMAT)
    return row


def owned_booking(cursor, booking_id, user_id, lock=False):
    suffix = " FOR UPDATE" if lock else ""
    cursor.execute(
        "SELECT b.id, b.user_id, b.charger_id, b.start_time, b.end_time, b.status, "
        "s.name AS station_name, c.charger_code, c.price_per_kwh "
        "FROM bookings b JOIN chargers c ON c.id=b.charger_id "
        "JOIN stations s ON s.id=c.station_id "
        "WHERE b.id=%s AND b.user_id=%s" + suffix,
        (booking_id, user_id),
    )
    row = cursor.fetchone()
    if row is None:
        raise ApiError("NOT_FOUND", "Booking not found.", 404)
    return row


@bookings_bp.get("/bookings")
@login_required
def list_bookings():
    cursor = get_db().cursor(dictionary=True)
    cursor.execute(
        "SELECT b.id, b.charger_id, b.start_time, b.end_time, b.status, "
        "s.id AS station_id, s.name AS station_name, c.charger_code, "
        "c.connector_type, c.power_kw, c.price_per_kwh, cs.id AS session_id, "
        "cs.status AS session_status, cs.energy_kwh, cs.cost, p.id AS payment_id, "
        "p.status AS payment_status, p.amount AS payment_amount "
        "FROM bookings b JOIN chargers c ON c.id=b.charger_id "
        "JOIN stations s ON s.id=c.station_id "
        "LEFT JOIN charging_sessions cs ON cs.booking_id=b.id "
        "LEFT JOIN payments p ON p.session_id=cs.id "
        "WHERE b.user_id=%s ORDER BY b.start_time DESC",
        (g.user["id"],),
    )
    rows = cursor.fetchall()
    cursor.close()
    for row in rows:
        fmt(row, "start_time", "end_time")
        for key in ("power_kw", "price_per_kwh", "energy_kwh", "cost", "payment_amount"):
            if row.get(key) is not None:
                row[key] = float(row[key])
    return jsonify(success=True, data={"bookings": rows})


@bookings_bp.post("/bookings")
@login_required
def create_booking():
    data = get_json_object()
    errors = {}
    charger_id = data.get("charger_id")
    if isinstance(charger_id, bool) or not isinstance(charger_id, int) or charger_id < 1:
        errors["charger_id"] = "Enter a valid charger ID."
    start_time = end_time = None
    try:
        start_time = parse_time(data.get("start_time"), "start_time")
    except ApiError as error:
        errors.update(error.details or {"start_time": error.message})
    try:
        end_time = parse_time(data.get("end_time"), "end_time")
    except ApiError as error:
        errors.update(error.details or {"end_time": error.message})
    if start_time and end_time:
        if end_time <= start_time:
            errors["end_time"] = "End time must be after start time."
        if start_time <= datetime.now():
            errors["start_time"] = "Choose a future start time."
        if (end_time - start_time).total_seconds() > 4 * 3600:
            errors["end_time"] = "A booking can be at most 4 hours."
    if errors:
        raise validation_error(errors)

    db = get_db()
    db.start_transaction()
    cursor = db.cursor(dictionary=True)
    try:
        # Serializes booking attempts for this charger, including simultaneous requests.
        cursor.execute(
            "SELECT c.id, c.status, s.is_active FROM chargers c "
            "JOIN stations s ON s.id=c.station_id WHERE c.id=%s FOR UPDATE",
            (charger_id,),
        )
        charger = cursor.fetchone()
        if charger is None or not charger["is_active"]:
            raise ApiError("NOT_FOUND", "Available charger not found.", 404)
        if charger["status"] != "available":
            raise ApiError("CHARGER_UNAVAILABLE", "This charger is not available.", 409)
        cursor.execute(
            "SELECT id FROM bookings WHERE charger_id=%s AND status='confirmed' "
            "AND start_time < %s AND end_time > %s LIMIT 1",
            (charger_id, end_time, start_time),
        )
        if cursor.fetchone():
            raise ApiError("BOOKING_CONFLICT", "This charger is already reserved for that time.", 409)
        cursor.execute(
            "INSERT INTO bookings (user_id, charger_id, start_time, end_time, status) "
            "VALUES (%s, %s, %s, %s, 'confirmed')",
            (g.user["id"], charger_id, start_time, end_time),
        )
        booking_id = cursor.lastrowid
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        cursor.close()

    cursor = db.cursor(dictionary=True)
    row = owned_booking(cursor, booking_id, g.user["id"])
    cursor.close()
    fmt(row, "start_time", "end_time")
    row["price_per_kwh"] = float(row["price_per_kwh"])
    return jsonify(success=True, data={"booking": row}), 201


@bookings_bp.post("/bookings/<int:booking_id>/cancel")
@login_required
def cancel_booking(booking_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    db.start_transaction()
    try:
        row = owned_booking(cursor, booking_id, g.user["id"], lock=True)
        if row["status"] != "confirmed":
            raise ApiError("BOOKING_NOT_CANCELLABLE", "Only confirmed bookings can be cancelled.", 409)
        cursor.execute("SELECT id FROM charging_sessions WHERE booking_id=%s", (booking_id,))
        if cursor.fetchone():
            raise ApiError("SESSION_ALREADY_STARTED", "A booking with a charging session cannot be cancelled.", 409)
        cursor.execute(
            "UPDATE bookings SET status='cancelled', cancelled_at=NOW() WHERE id=%s",
            (booking_id,),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        cursor.close()
    return jsonify(success=True, data={"booking_id": booking_id, "status": "cancelled"})
