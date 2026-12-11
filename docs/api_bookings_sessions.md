# Booking, charging session and simulated payment APIs

Base URL: `http://127.0.0.1:5000/api`. All endpoints below require
`Authorization: Bearer <token>` and use the success/error envelope described in
`api_conventions.md`. Times are Indian local time: `YYYY-MM-DD HH:MM:SS`.

## Bookings

### `GET /bookings`
Returns the signed-in user's bookings, newest first. Each item includes station
and charger information plus session/payment fields when those records exist.

### `POST /bookings`
Create a reservation.

```json
{
  "charger_id": 1,
  "start_time": "2026-12-15 10:00:00",
  "end_time": "2026-12-15 11:00:00"
}
```

Rules:
- The charger and station must be active; charger status must be `available`.
- Start time must be in the future and end time must be after start time.
- Maximum booking duration is four hours.
- Overlap check: `existing.start_time < new_end AND existing.end_time > new_start`.
- The API starts a transaction and locks the charger row using `SELECT ... FOR UPDATE`
  before checking overlap and inserting. This serializes competing reservations.
- Overlap returns 409 `BOOKING_CONFLICT`; unavailable charger returns 409
  `CHARGER_UNAVAILABLE`.

### `POST /bookings/{id}/cancel`
Cancels the signed-in user's confirmed booking if no charging session exists.
Returns `BOOKING_NOT_CANCELLABLE` or `SESSION_ALREADY_STARTED` on conflict.

## Charging sessions

### `POST /sessions/start`
Start a session for a confirmed booking. The current server time must be within
the booking interval. Body:

```json
{ "booking_id": 2 }
```

A booking can have only one session (the database has a unique key on
`charging_sessions.booking_id`).

### `POST /sessions/{id}/complete`
Complete an active session and calculate the amount using the charger's
`price_per_kwh`.

```json
{ "energy_kwh": 24.5 }
```

The API marks the session and booking completed and creates a pending payment.
Energy must be between 0.01 and 500 kWh.

### `GET /sessions`
Returns the signed-in user's charging sessions.

## Simulated payments and receipts

### `POST /payments/{id}/simulate`
Simulates a successful payment. No payment gateway, bank, UPI app or card is
contacted. Body:

```json
{ "method": "simulated_upi" }
```

`method` can be `simulated_upi` or `simulated_card`. Repeating a paid payment
returns 409 `PAYMENT_ALREADY_PAID`.

### `GET /payments/{id}/receipt`
Returns receipt details only to the user who owns the booking.

## Error codes

Common errors: `VALIDATION_ERROR` (400), `UNAUTHORIZED` (401), `NOT_FOUND`
(404), `BOOKING_CONFLICT`, `CHARGER_UNAVAILABLE`, `BOOKING_NOT_CANCELLABLE`,
`SESSION_ALREADY_STARTED`, `OUTSIDE_BOOKING_WINDOW`, `SESSION_ALREADY_EXISTS`,
`SESSION_NOT_ACTIVE`, and `PAYMENT_ALREADY_PAID` (409).

## Database compatibility

The existing `database/schema.sql` already defines `bookings`,
`charging_sessions`, and `payments`, including their foreign keys, unique keys
and checks. No destructive schema migration is required for these APIs. Run
`database/phase5_phase6_verify.sql` after applying the existing schema to check
that all required tables exist.
