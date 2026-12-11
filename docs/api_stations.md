# Station and charger APIs

Base URL: `http://127.0.0.1:5000/api`. Success and error shapes follow
`api_conventions.md`. Admin APIs need `Authorization: Bearer <token>`.

## Public (no login)
| Method and URL | Returns |
|---|---|
| GET /stations?city=&q= (both optional) | Active stations with `charger_count`, `available_count` |
| GET /stations/{id} | One active station and its chargers |

`q` searches the name and address. "available" means the charger is working;
it does not mean the time slot is free (that is checked when booking).

## Admin only
| Method and URL | Body | Success |
|---|---|---|
| GET /admin/stations | none | 200, all stations including inactive |
| GET /admin/stations/{id} | none | 200, station and all chargers |
| POST /admin/stations | name, address, city | 201 |
| PATCH /admin/stations/{id} | any of name, address, city, is_active | 200 |
| POST /admin/stations/{id}/chargers | charger_code, connector_type, power_kw, price_per_kwh, status (optional) | 201 |
| PATCH /admin/chargers/{id} | any charger field | 200 |

There is no delete. Set `is_active` to false, or charger `status` to `inactive`.

Rules: name 2-100, address 5-255, city 2-80 characters; charger_code 1-20
letters, numbers or hyphens (saved in capitals); connector_type `CCS2`,
`CHAdeMO` or `Type2`; power_kw 1-1000; price_per_kwh 0-1000; status
`available`, `maintenance` or `inactive`.

## Samples
GET /stations
```json
{ "success": true, "data": { "stations": [
  { "id": 1, "name": "ChargeHub BH Road", "address": "BH Road",
    "city": "Tumakuru", "is_active": true,
    "charger_count": 2, "available_count": 2 } ] } }
```
GET /stations/1
```json
{ "success": true, "data": {
  "station": { "id": 1, "name": "ChargeHub BH Road", "address": "BH Road",
               "city": "Tumakuru", "is_active": true },
  "chargers": [ { "id": 1, "station_id": 1, "charger_code": "BH-01",
    "connector_type": "CCS2", "power_kw": 50.0, "price_per_kwh": 18.0,
    "status": "available" } ] } }
```
POST /admin/stations
```json
{ "name": "ChargeHub SIT", "address": "SIT Main Road", "city": "Tumakuru" }
```
POST /admin/stations/1/chargers
```json
{ "charger_code": "BH-03", "connector_type": "CCS2",
  "power_kw": 60, "price_per_kwh": 19.5 }
```
Responses return `data.station` or `data.charger` in the shapes above.

## Errors
400 `VALIDATION_ERROR` (with `details`), 401 `UNAUTHORIZED`, 403 `FORBIDDEN`,
404 `NOT_FOUND`, 409 `STATION_ALREADY_EXISTS` or `CHARGER_CODE_EXISTS`,
503 `DATABASE_UNAVAILABLE`.
