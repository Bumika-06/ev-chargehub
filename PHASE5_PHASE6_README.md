# EV ChargeHub — Phase 5 + Phase 6 patch

This ZIP is an **incremental patch** for the current project. Extract it into
the existing `ev-chargehub` folder and allow it to merge/overwrite the listed
files. It does not contain `.venv`, `node_modules`, `.env`, or database data.

## What is included

### Phase 5 — Bookings
- Create and view the signed-in user's bookings.
- Cancel a confirmed booking before a charging session starts.
- Prevent overlapping reservations using a transaction and charger-row lock.
- Validate charger status, future start time, interval and maximum duration.

### Phase 6 — Charging sessions and simulated payment
- Start a session during the booking interval.
- Complete the session with energy delivered in kWh.
- Calculate the amount using the charger's per-kWh rate.
- Simulate a UPI or card payment (no real money is charged).
- Display a payment receipt to the booking owner.

### Frontend connection
- Login and registration now call the existing Flask authentication APIs.
- JWT is attached to API requests.
- Stations, station details, booking, booking history and dashboard use the
  backend/database instead of browser-only demo booking state.

## Important database note

Your existing `database/schema.sql` already defines all required tables:
`bookings`, `charging_sessions`, and `payments`, along with the needed foreign
keys, unique keys and checks. **No schema alteration is required.**

Run this safe verification script if you want to confirm the tables and unique
indexes exist:

```sql
SOURCE database/phase5_phase6_verify.sql;
```

Do not run `database/reset.sql`; it drops the entire database.

## Apply the patch

1. Stop the Flask and Vite servers with `Ctrl+C`.
2. Extract this ZIP into:
   `C:\Users\Bhumika B R\Documents\ev-chargehub`
3. When Windows asks, allow the files in the ZIP to merge with the existing
   project and overwrite matching files.
4. Open PowerShell:

```powershell
cd "C:\Users\Bhumika B R\Documents\ev-chargehub"

# Start backend
cd backend
.\.venv\Scripts\python.exe run.py
```

5. Open a second PowerShell window:

```powershell
cd "C:\Users\Bhumika B R\Documents\ev-chargehub\frontend"
npm run dev
```

If dependencies have not been installed on this machine, run `npm install`
inside `frontend` first.

## Before testing

- MySQL must be running.
- The `ev_chargehub` database must already be created using the existing
  `database/schema.sql`.
- `backend/.env` must contain the DB credentials and a `SECRET_KEY` of at
  least 32 characters, as required by your Phase 4 app.
- Your database must contain at least one active station and an available
  charger. The existing `database/seed.sql` provides sample data for an empty
  development database. Do not rerun seed data blindly on a populated database.
- Use a normal user account to test booking/session flows. Admin accounts are
  intended for station administration.

## Test the complete flow

1. Register a new user from the React app, then sign in.
2. Open Stations and select a station that has an available charger.
3. Select Reserve this charger. Choose a future start time and an end time
   after it (maximum four hours).
4. Confirm the reservation. It should appear in My Bookings.
5. A charging session can start only while the current server time is inside
   the reserved interval. For a quick test, create a booking a few minutes in
   the future and wait for its start time.
6. Click Start charging session.
7. Enter energy delivered, e.g. `24.5`, and complete the session.
8. The app calculates the amount from `energy × price_per_kwh`.
9. Click Simulate UPI payment. This is only a local demonstration; no payment
   provider is contacted and no money is transferred.
10. Open the receipt.

## API reference

See `docs/api_bookings_sessions.md` for request bodies, endpoint paths, rules
and error codes.

## Validation performed for this patch

- Python backend files pass Python syntax compilation.
- Frontend dependency installation/build could not be run in the packaging
  environment because the npm package cache was incomplete. Run `npm install`
  and `npm run build` on your Windows project after applying the ZIP.
