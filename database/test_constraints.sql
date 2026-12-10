-- Every INSERT below is WRONG on purpose. Each one must show an ERROR.
-- Run with --force so MySQL continues after each error.
USE ev_chargehub;
START TRANSACTION;

-- Test 1: duplicate email
INSERT INTO users (full_name, email, phone, password_hash)
VALUES ('Copy', 'asha@example.com', '9000000009', 'x');

-- Test 2: charger for a station that does not exist
INSERT INTO chargers (station_id, charger_code, connector_type, power_kw, price_per_kwh)
VALUES (999, 'ZZ-01', 'CCS2', 50, 18);

-- Test 3: booking ends before it starts
INSERT INTO bookings (user_id, charger_id, start_time, end_time)
VALUES (2, 1, '2030-01-01 11:00:00', '2030-01-01 10:00:00');

-- Test 4: second session for the same booking
INSERT INTO charging_sessions (booking_id) VALUES (1);

ROLLBACK;
