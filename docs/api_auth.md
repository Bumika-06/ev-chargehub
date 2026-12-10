# Auth and admin user APIs (agreed by Members 1, 2 and 3)

Base URL: `http://127.0.0.1:5000/api`
Success and error shapes follow `api_conventions.md`.
Logged-in requests send: `Authorization: Bearer <token>`
A token lasts 8 hours. To log out, React deletes the token.

## POST /api/auth/register
```json
{ "full_name": "Meena S", "email": "meena@example.com",
  "phone": "9876543210", "password": "Secret123" }
```
- full_name: 2 to 100 characters
- email: valid, up to 150 characters, saved in lowercase
- phone: 10 digits starting with 6, 7, 8 or 9
- password: 8 to 64 characters with a letter and a number
- The role is always `user`. A `role` sent by the client is ignored.
- React sends the user to the login page afterwards.

201:
```json
{ "success": true, "data": { "user": { "id": 4, "full_name": "Meena S",
  "email": "meena@example.com", "phone": "9876543210", "role": "user" } } }
```
400:
```json
{ "success": false, "error": { "code": "VALIDATION_ERROR",
  "message": "Please check your input.",
  "details": { "phone": "Enter 10 digits starting with 6, 7, 8 or 9." } } }
```
409: `EMAIL_ALREADY_EXISTS`

## POST /api/auth/login (users and admins)
```json
{ "email": "asha@example.com", "password": "Test@123" }
```
200:
```json
{ "success": true, "data": { "token": "<token>", "user": { "id": 2,
  "full_name": "Asha Rao", "email": "asha@example.com",
  "phone": "9000000002", "role": "user" } } }
```
Errors: 400 `VALIDATION_ERROR`, 401 `INVALID_CREDENTIALS`
React reads `data.user.role` to choose the dashboard.

## GET /api/auth/me
200: `{ "success": true, "data": { "user": { "id": 2, "full_name": "Asha Rao",
"email": "asha@example.com", "phone": "9000000002", "role": "user" } } }`
Errors: 401 `UNAUTHORIZED`

## GET /api/admin/users (admin only)
Optional query: `q` (part of name, email or phone), `role` (`user` or `admin`).
Example: `/api/admin/users?q=asha&role=user`

200:
```json
{ "success": true, "data": { "total": 1, "users": [
  { "id": 2, "full_name": "Asha Rao", "email": "asha@example.com",
    "phone": "9000000002", "role": "user",
    "created_at": "2026-12-10 12:00:00" } ] } }
```
Errors: 400 `VALIDATION_ERROR`, 401 `UNAUTHORIZED`, 403 `FORBIDDEN`

## GET /api/admin/users/{id} (admin only)
User details with booking history, newest first.

200:
```json
{ "success": true, "data": {
  "user": { "id": 2, "full_name": "Asha Rao", "email": "asha@example.com",
            "phone": "9000000002", "role": "user",
            "created_at": "2026-12-10 12:00:00" },
  "bookings": [
    { "id": 2, "start_time": "2026-12-11 10:00:00",
      "end_time": "2026-12-11 11:00:00", "status": "confirmed",
      "station_name": "ChargeHub BH Road", "charger_code": "BH-01" } ] } }
```
Errors: 401 `UNAUTHORIZED`, 403 `FORBIDDEN`, 404 `NOT_FOUND`

All APIs can also return 503 `DATABASE_UNAVAILABLE` or 500 `INTERNAL_SERVER_ERROR`.
