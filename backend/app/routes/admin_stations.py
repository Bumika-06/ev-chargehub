"""Admin APIs to add and edit stations and chargers."""
import mysql.connector
from flask import Blueprint, jsonify
from mysql.connector import errorcode

from .. import station_data
from ..auth import admin_required
from ..errors import ApiError
from ..validators import get_json_object

admin_stations_bp = Blueprint("admin_stations", __name__)


def save(sql, values, code, message):
    """Run an INSERT or UPDATE and turn a duplicate into a 409 error."""
    try:
        return station_data.execute(sql, values)
    except mysql.connector.IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            raise ApiError(code, message, 409) from error
        raise


def save_station(sql, values):
    return save(sql, values, "STATION_ALREADY_EXISTS",
                "A station with this name already exists in this city.")


def save_charger(sql, values):
    return save(sql, values, "CHARGER_CODE_EXISTS",
                "This station already has a charger with this code.")


def set_clause(fields):
    # Field names come from our fixed lists, never directly from the user.
    return ", ".join(f"{field} = %s" for field in fields)


@admin_stations_bp.get("/stations")
@admin_required
def list_all_stations():
    stations = station_data.list_stations(only_active=False)
    return jsonify(success=True, data={"stations": stations})


@admin_stations_bp.get("/stations/<int:station_id>")
@admin_required
def station_details(station_id):
    station = station_data.get_station(station_id)
    chargers = station_data.get_chargers(station_id)
    return jsonify(success=True, data={"station": station, "chargers": chargers})


@admin_stations_bp.post("/stations")
@admin_required
def add_station():
    data = station_data.validate_fields(
        get_json_object(), ("name", "address", "city"), ("name", "address", "city")
    )
    station_id = save_station(
        "INSERT INTO stations (name, address, city) VALUES (%s, %s, %s)",
        (data["name"], data["address"], data["city"]),
    )
    station = station_data.get_station(station_id)
    return jsonify(success=True, data={"station": station}), 201


@admin_stations_bp.patch("/stations/<int:station_id>")
@admin_required
def edit_station(station_id):
    station_data.get_station(station_id)  # 404 if it does not exist
    data = station_data.validate_fields(get_json_object(), station_data.STATION_FIELDS)
    save_station(
        f"UPDATE stations SET {set_clause(data)} WHERE id = %s",
        (*data.values(), station_id),
    )
    station = station_data.get_station(station_id)
    return jsonify(success=True, data={"station": station})


@admin_stations_bp.post("/stations/<int:station_id>/chargers")
@admin_required
def add_charger(station_id):
    station_data.get_station(station_id)
    data = station_data.validate_fields(
        get_json_object(),
        station_data.CHARGER_FIELDS,
        ("charger_code", "connector_type", "power_kw", "price_per_kwh"),
    )
    charger_id = save_charger(
        "INSERT INTO chargers (station_id, charger_code, connector_type, "
        "power_kw, price_per_kwh, status) VALUES (%s, %s, %s, %s, %s, %s)",
        (station_id, data["charger_code"], data["connector_type"],
         data["power_kw"], data["price_per_kwh"], data.get("status", "available")),
    )
    charger = station_data.get_charger(charger_id)
    return jsonify(success=True, data={"charger": charger}), 201


@admin_stations_bp.patch("/chargers/<int:charger_id>")
@admin_required
def edit_charger(charger_id):
    station_data.get_charger(charger_id)
    data = station_data.validate_fields(get_json_object(), station_data.CHARGER_FIELDS)
    save_charger(
        f"UPDATE chargers SET {set_clause(data)} WHERE id = %s",
        (*data.values(), charger_id),
    )
    charger = station_data.get_charger(charger_id)
    return jsonify(success=True, data={"charger": charger})
