"""Public station APIs. No login needed."""
from flask import Blueprint, jsonify, request

from .. import station_data
from ..validators import validation_error

stations_bp = Blueprint("stations", __name__)


@stations_bp.get("/stations")
def list_stations():
    city = request.args.get("city", "").strip()
    search = request.args.get("q", "").strip()
    if len(city) > 80 or len(search) > 100:
        raise validation_error({"query": "The search text is too long."})
    stations = station_data.list_stations(True, city, search)
    return jsonify(success=True, data={"stations": stations})


@stations_bp.get("/stations/<int:station_id>")
def station_details(station_id):
    station = station_data.get_station(station_id)
    if not station["is_active"]:
        raise station_data.not_found("Station")
    # Retired chargers are hidden from users.
    chargers = [
        charger
        for charger in station_data.get_chargers(station_id)
        if charger["status"] != "inactive"
    ]
    return jsonify(success=True, data={"station": station, "chargers": chargers})
