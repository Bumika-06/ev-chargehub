# EV ChargeHub — Phase 5 and Phase 6 implementation notes

This implementation builds on the current Phase 4 branch and existing schema.

## Phase 5 — Bookings
- Authenticated `GET /api/bookings`, `POST /api/bookings`, and cancellation API.
- A booking belongs to the logged-in user; the client cannot choose another user ID.
- Charger-row locking (`SELECT ... FOR UPDATE`) prevents two simultaneous
  requests from reserving overlapping times for the same charger.
- Booking interval overlap is checked using
  `existing.start_time < new_end AND existing.end_time > new_start`.
- The frontend now loads real stations and chargers from Flask instead of
  booking against browser-only mock station IDs.

## Phase 6 — Charging sessions and simulated payments
- Start a session for a confirmed booking during its reserved time.
- Complete a session with the delivered energy in kWh.
- Amount = energy_kwh × charger's price_per_kwh, rounded to two decimals.
- Create a pending payment and allow a simulated UPI/card success.
- Show a receipt to the booking owner.
- This is a classroom simulation. It does not charge money or contact a payment
  provider.

## Database
`database/schema.sql` already creates the required booking, session and payment
tables, indexes, constraints and foreign keys. Therefore this phase does not
need to alter the schema. Run `database/phase5_phase6_verify.sql` to verify the
expected tables and unique indexes exist. Do not run `database/reset.sql` on a
database containing data you want to keep.

## Frontend integration
- `frontend/src/services/api.js` attaches the JWT saved after login.
- `Auth.jsx` now calls the existing register/login APIs.
- Stations, station details, booking, booking history and dashboard use the
  backend instead of the previous in-memory demo reservations.
- Navbar provides logout by clearing the local JWT.

## Session demo flow
1. Sign in with a normal user account.
2. Create a booking for a future time.
3. When the booking start time arrives, open My Bookings and click Start charging.
4. Enter energy delivered (for example `24.5`) and complete the session.
5. Click Simulate UPI payment.
6. View the receipt.

The session start API intentionally rejects attempts outside the booking time
window. For a quick classroom demonstration, create a booking starting a few
minutes in the future and wait until its start time.
