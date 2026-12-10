from flask import Blueprint, jsonify, request

from ..auth import admin_required
from ..db import get_db
from ..errors import ApiError
from ..validators import validation_error

admin_users_bp = Blueprint("admin_users", __name__)

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
USER_COLUMNS = "id, full_name, email, phone, role, created_at"


def format_times(row, *fields):
    for field in fields:
        row[field] = row[field].strftime(TIME_FORMAT)
    return row


@admin_users_bp.get("/users")
@admin_required
def list_users():
    search = request.args.get("q", "").strip()
    role = request.args.get("role", "").strip()
    if len(search) > 100:
        raise validation_error({"q": "Use 100 characters or fewer."})
    if role not in ("", "user", "admin"):
        raise validation_error({"role": "Use user or admin."})

    conditions, values = [], []
    if search:
        # Treat % and _ typed by the user as normal characters.
        escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        conditions.append("(full_name LIKE %s OR email LIKE %s OR phone LIKE %s)")
        values += [pattern, pattern, pattern]
    if role:
        conditions.append("role = %s")
        values.append(role)

    # Only our own fixed text is joined into the SQL. User values stay in `values`.
    sql = f"SELECT {USER_COLUMNS} FROM users"
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY id"

    cursor = get_db().cursor(dictionary=True)
    cursor.execute(sql, values)
    users = [format_times(row, "created_at") for row in cursor.fetchall()]
    cursor.close()

    return jsonify(success=True, data={"users": users, "total": len(users)})


@admin_users_bp.get("/users/<int:user_id>")
@admin_required
def user_details(user_id):
    cursor = get_db().cursor(dictionary=True)
    cursor.execute(f"SELECT {USER_COLUMNS} FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    if user is None:
        cursor.close()
        raise ApiError("NOT_FOUND", "User not found.", 404)

    cursor.execute(
        "SELECT b.id, b.start_time, b.end_time, b.status, "
        "       s.name AS station_name, c.charger_code "
        "FROM bookings b "
        "JOIN chargers c ON c.id = b.charger_id "
        "JOIN stations s ON s.id = c.station_id "
        "WHERE b.user_id = %s "
        "ORDER BY b.start_time DESC",
        (user_id,),
    )
    bookings = [format_times(row, "start_time", "end_time") for row in cursor.fetchall()]
    cursor.close()

    format_times(user, "created_at")
    return jsonify(success=True, data={"user": user, "bookings": bookings})
