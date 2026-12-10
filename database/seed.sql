-- Sample data for development only. Run once, on empty tables.
-- Every sample account uses the password: Test@123
USE ev_chargehub;

START TRANSACTION;

INSERT INTO users (id, full_name, email, phone, password_hash, role) VALUES
(1, 'Admin User', 'admin@example.com', '9000000001',
 'scrypt:32768:8:1$P3WyRWK5cxjJcyrd$d5be84f5d99e3828932cbd83a0885c5d5bdd44527c609e41c1d6be420ce16010e05f316847f743a1e141647759a5fad95aeeecdce547f3cb2740508ea33652a2', 'admin'),
(2, 'Asha Rao', 'asha@example.com', '9000000002',
 'scrypt:32768:8:1$719p7qoGwg5PXv4K$b16a2e75c9abaf65d35adce8d3399d80fd9fe18b5583789abfd89538fd8c527d162f73f44cbc16be50c6a3c7f5b91939bac6151c788b7baf44d4781b35817db5', 'user'),
(3, 'Ravi Kumar', 'ravi@example.com', '9000000003',
 'scrypt:32768:8:1$xSiH9QM9cHLdwvop$faf1e6511212a92cee429471622cdcf45e5e31863b8572cc29a9de22be76d0dca32c6df24b9269f325b24acba2df8d6707b054742ecb73cceeb857bbbff64bf5', 'user');

INSERT INTO stations (id, name, address, city) VALUES
(1, 'ChargeHub BH Road', 'BH Road', 'Tumakuru'),
(2, 'ChargeHub Kyathsandra', 'Kyathsandra Main Road', 'Tumakuru');

INSERT INTO chargers
(id, station_id, charger_code, connector_type, power_kw, price_per_kwh, status) VALUES
(1, 1, 'BH-01', 'CCS2',    50.0, 18.00, 'available'),
(2, 1, 'BH-02', 'Type2',   22.0, 14.00, 'available'),
(3, 2, 'KY-01', 'CCS2',    60.0, 19.50, 'available'),
(4, 2, 'KY-02', 'CHAdeMO', 50.0, 18.00, 'maintenance');

-- One past booking (completed) and two upcoming ones.
INSERT INTO bookings (id, user_id, charger_id, start_time, end_time, status) VALUES
(1, 2, 1, TIMESTAMP(CURRENT_DATE - INTERVAL 1 DAY, '10:00:00'),
          TIMESTAMP(CURRENT_DATE - INTERVAL 1 DAY, '11:00:00'), 'completed'),
(2, 2, 1, TIMESTAMP(CURRENT_DATE + INTERVAL 1 DAY, '10:00:00'),
          TIMESTAMP(CURRENT_DATE + INTERVAL 1 DAY, '11:00:00'), 'confirmed'),
(3, 3, 3, TIMESTAMP(CURRENT_DATE + INTERVAL 1 DAY, '14:00:00'),
          TIMESTAMP(CURRENT_DATE + INTERVAL 1 DAY, '15:00:00'), 'confirmed');

INSERT INTO charging_sessions
(id, booking_id, started_at, ended_at, energy_kwh, cost, status) VALUES
(1, 1, TIMESTAMP(CURRENT_DATE - INTERVAL 1 DAY, '10:02:00'),
       TIMESTAMP(CURRENT_DATE - INTERVAL 1 DAY, '10:50:00'),
       30.00, 540.00, 'completed');

INSERT INTO payments (session_id, amount, method, status, paid_at) VALUES
(1, 540.00, 'simulated_upi', 'paid',
 TIMESTAMP(CURRENT_DATE - INTERVAL 1 DAY, '10:52:00'));

COMMIT;
