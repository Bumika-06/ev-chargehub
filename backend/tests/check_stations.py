"""Checks the station and charger APIs. Start the server first (run.py).

Each run adds one test station and hides it again at the end.
"""
import time

from check_helpers import call, check, login, summary

admin = login("admin@example.com", "Test@123")
user = login("asha@example.com", "Test@123")

check("list stations", call("GET", "/stations"), 200)
check("filter by city", call("GET", "/stations?city=Tumakuru&q=road"), 200)
check("station details", call("GET", "/stations/1"), 200)
check("unknown station", call("GET", "/stations/999999"), 404)

station = {"name": f"Test Station {int(time.time())}",
           "address": "Test Road 1", "city": "Tumakuru"}
check("add, no token", call("POST", "/admin/stations", station), 401)
check("add, normal user", call("POST", "/admin/stations", station, user), 403)
body = check("add station", call("POST", "/admin/stations", station, admin), 201)
station_id = body["data"]["station"]["id"]
check("same station again", call("POST", "/admin/stations", station, admin), 409)
check("bad station", call("POST", "/admin/stations", {"name": "x"}, admin), 400)

charger = {"charger_code": "T-01", "connector_type": "CCS2",
           "power_kw": 50, "price_per_kwh": 18}
path = f"/admin/stations/{station_id}/chargers"
body = check("add charger", call("POST", path, charger, admin), 201)
charger_id = body["data"]["charger"]["id"]
check("same code again", call("POST", path, charger, admin), 409)
check("bad charger", call("POST", path, {**charger, "power_kw": -5}, admin), 400)
check("edit charger", call("PATCH", f"/admin/chargers/{charger_id}",
      {"status": "maintenance"}, admin), 200)
check("edit with nothing", call("PATCH", f"/admin/chargers/{charger_id}", {}, admin), 400)
check("unknown charger", call("PATCH", "/admin/chargers/999999",
      {"status": "available"}, admin), 404)
check("admin list", call("GET", "/admin/stations", token=admin), 200)
check("admin details", call("GET", f"/admin/stations/{station_id}", token=admin), 200)
check("deactivate station", call("PATCH", f"/admin/stations/{station_id}",
      {"is_active": False}, admin), 200)
check("hidden from users", call("GET", f"/stations/{station_id}"), 404)

summary()
