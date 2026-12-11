"""Charging session and simulated payment APIs. No real payment gateway is used."""
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from flask import Blueprint, g, jsonify
from ..auth import login_required
from ..db import get_db
from ..errors import ApiError
from ..validators import get_json_object, validation_error

sessions_bp = Blueprint("sessions", __name__)
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def owned_session(cursor, session_id, user_id, lock=False):
    suffix = " FOR UPDATE" if lock else ""
    cursor.execute(
        "SELECT cs.id, cs.booking_id, cs.started_at, cs.ended_at, cs.energy_kwh, "
        "cs.cost, cs.status, b.user_id, b.status AS booking_status, "
        "s.name AS station_name, c.charger_code, c.price_per_kwh "
        "FROM charging_sessions cs JOIN bookings b ON b.id=cs.booking_id "
        "JOIN chargers c ON c.id=b.charger_id JOIN stations s ON s.id=c.station_id "
        "WHERE cs.id=%s AND b.user_id=%s" + suffix,
        (session_id, user_id),
    )
    row = cursor.fetchone()
    if row is None:
        raise ApiError("NOT_FOUND", "Charging session not found.", 404)
    return row


@sessions_bp.post("/sessions/start")
@login_required
def start_session():
    data = get_json_object()
    booking_id = data.get("booking_id")
    if isinstance(booking_id, bool) or not isinstance(booking_id, int) or booking_id < 1:
        raise validation_error({"booking_id": "Enter a valid booking ID."})
    db = get_db()
    cursor = db.cursor(dictionary=True)
    db.start_transaction()
    try:
        cursor.execute(
            "SELECT b.id, b.user_id, b.status, b.start_time, b.end_time "
            "FROM bookings b WHERE b.id=%s AND b.user_id=%s FOR UPDATE",
            (booking_id, g.user["id"]),
        )
        booking = cursor.fetchone()
        if booking is None:
            raise ApiError("NOT_FOUND", "Booking not found.", 404)
        if booking["status"] != "confirmed":
            raise ApiError("BOOKING_NOT_ACTIVE", "Only confirmed bookings can start a session.", 409)
        now = datetime.now()
        if now < booking["start_time"] or now > booking["end_time"]:
            raise ApiError("OUTSIDE_BOOKING_WINDOW", "A session can start only during the reserved time.", 409)
        cursor.execute("SELECT id FROM charging_sessions WHERE booking_id=%s", (booking_id,))
        if cursor.fetchone():
            raise ApiError("SESSION_ALREADY_EXISTS", "A session already exists for this booking.", 409)
        cursor.execute(
            "INSERT INTO charging_sessions (booking_id, started_at, status) "
            "VALUES (%s, NOW(), 'active')",
            (booking_id,),
        )
        session_id = cursor.lastrowid
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        cursor.close()
    return jsonify(success=True, data={"session": {"id": session_id, "booking_id": booking_id, "status": "active"}}), 201


@sessions_bp.post("/sessions/<int:session_id>/complete")
@login_required
def complete_session(session_id):
    data = get_json_object()
    energy = data.get("energy_kwh")
    try:
        energy = Decimal(str(energy))
    except (InvalidOperation, ValueError):
        raise validation_error({"energy_kwh": "Enter a valid energy value from 0.01 to 500."})
    if not energy.is_finite() or energy < Decimal("0.01") or energy > Decimal("500"):
        raise validation_error({"energy_kwh": "Enter a valid energy value from 0.01 to 500."})

    db = get_db()
    cursor = db.cursor(dictionary=True)
    db.start_transaction()
    try:
        session = owned_session(cursor, session_id, g.user["id"], lock=True)
        if session["status"] != "active":
            raise ApiError("SESSION_NOT_ACTIVE", "This charging session is already completed.", 409)
        amount = (energy * Decimal(str(session["price_per_kwh"]))).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        cursor.execute(
            "UPDATE charging_sessions SET ended_at=NOW(), energy_kwh=%s, cost=%s, status='completed' "
            "WHERE id=%s",
            (str(energy), str(amount), session_id),
        )
        cursor.execute("UPDATE bookings SET status='completed' WHERE id=%s", (session["booking_id"],))
        cursor.execute(
            "INSERT INTO payments (session_id, amount, method, status) "
            "VALUES (%s, %s, 'simulated_upi', 'pending')",
            (session_id, str(amount)),
        )
        payment_id = cursor.lastrowid
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        cursor.close()
    return jsonify(success=True, data={
        "session": {"id": session_id, "status": "completed", "energy_kwh": float(energy), "cost": float(amount)},
        "payment": {"id": payment_id, "amount": float(amount), "status": "pending"},
    })


@sessions_bp.get("/sessions")
@login_required
def list_sessions():
    cursor = get_db().cursor(dictionary=True)
    cursor.execute(
        "SELECT cs.id, cs.booking_id, cs.started_at, cs.ended_at, cs.energy_kwh, cs.cost, "
        "cs.status, s.name AS station_name, c.charger_code "
        "FROM charging_sessions cs JOIN bookings b ON b.id=cs.booking_id "
        "JOIN chargers c ON c.id=b.charger_id JOIN stations s ON s.id=c.station_id "
        "WHERE b.user_id=%s ORDER BY cs.started_at DESC",
        (g.user["id"],),
    )
    rows = cursor.fetchall()
    cursor.close()
    for row in rows:
        for key in ("started_at", "ended_at"):
            if row[key] is not None:
                row[key] = row[key].strftime(TIME_FORMAT)
        for key in ("energy_kwh", "cost"):
            if row[key] is not None:
                row[key] = float(row[key])
    return jsonify(success=True, data={"sessions": rows})


@sessions_bp.post("/payments/<int:payment_id>/simulate")
@login_required
def simulate_payment(payment_id):
    data = get_json_object()
    method = data.get("method", "simulated_upi")
    if method not in ("simulated_upi", "simulated_card"):
        raise validation_error({"method": "Use simulated_upi or simulated_card."})
    db = get_db()
    cursor = db.cursor(dictionary=True)
    db.start_transaction()
    try:
        cursor.execute(
            "SELECT p.id, p.amount, p.status, b.user_id "
            "FROM payments p JOIN charging_sessions cs ON cs.id=p.session_id "
            "JOIN bookings b ON b.id=cs.booking_id "
            "WHERE p.id=%s AND b.user_id=%s FOR UPDATE",
            (payment_id, g.user["id"]),
        )
        payment = cursor.fetchone()
        if payment is None:
            raise ApiError("NOT_FOUND", "Payment not found.", 404)
        if payment["status"] == "paid":
            raise ApiError("PAYMENT_ALREADY_PAID", "This payment is already complete.", 409)
        cursor.execute(
            "UPDATE payments SET method=%s, status='paid', paid_at=NOW() WHERE id=%s",
            (method, payment_id),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        cursor.close()
    return jsonify(success=True, data={
        "payment": {"id": payment_id, "amount": float(payment["amount"]), "method": method, "status": "paid"}
    })


@sessions_bp.get("/payments/<int:payment_id>/receipt")
@login_required
def payment_receipt(payment_id):
    cursor = get_db().cursor(dictionary=True)
    cursor.execute(
        "SELECT p.id AS payment_id, p.amount, p.method, p.status AS payment_status, p.created_at, p.paid_at, "
        "cs.id AS session_id, cs.energy_kwh, cs.started_at, cs.ended_at, "
        "b.id AS booking_id, s.name AS station_name, c.charger_code, "
        "u.full_name, u.email "
        "FROM payments p JOIN charging_sessions cs ON cs.id=p.session_id "
        "JOIN bookings b ON b.id=cs.booking_id JOIN chargers c ON c.id=b.charger_id "
        "JOIN stations s ON s.id=c.station_id JOIN users u ON u.id=b.user_id "
        "WHERE p.id=%s AND b.user_id=%s",
        (payment_id, g.user["id"]),
    )
    row = cursor.fetchone()
    cursor.close()
    if row is None:
        raise ApiError("NOT_FOUND", "Receipt not found.", 404)
    for key in ("amount", "energy_kwh"):
        if row[key] is not None:
            row[key] = float(row[key])
    for key in ("created_at", "paid_at", "started_at", "ended_at"):
        if row[key] is not None:
            row[key] = row[key].strftime(TIME_FORMAT)
    return jsonify(success=True, data={"receipt": row})
