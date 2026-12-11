-- EV ChargeHub Phase 5 + Phase 6 schema verification.
-- Safe to run repeatedly. This file does not modify or delete project data.
USE ev_chargehub;

SELECT expected.table_name,
       CASE WHEN actual.table_name IS NULL THEN 'MISSING' ELSE 'OK' END AS schema_status
FROM (
  SELECT 'users' AS table_name
  UNION ALL SELECT 'stations'
  UNION ALL SELECT 'chargers'
  UNION ALL SELECT 'bookings'
  UNION ALL SELECT 'charging_sessions'
  UNION ALL SELECT 'payments'
) AS expected
LEFT JOIN information_schema.tables AS actual
  ON actual.table_schema = DATABASE()
 AND actual.table_name = expected.table_name
ORDER BY FIELD(
  expected.table_name, 'users', 'stations', 'chargers',
  'bookings', 'charging_sessions', 'payments'
);

-- Confirm the uniqueness rules required by the APIs.
SELECT required.table_name, required.index_name,
       CASE WHEN stats.index_name IS NULL THEN 'MISSING' ELSE 'OK' END AS index_status
FROM (
  SELECT 'charging_sessions' AS table_name, 'uq_sessions_booking' AS index_name
  UNION ALL
  SELECT 'payments', 'uq_payments_session'
) AS required
LEFT JOIN information_schema.statistics AS stats
  ON stats.table_schema = DATABASE()
 AND stats.table_name = required.table_name
 AND stats.index_name = required.index_name
GROUP BY required.table_name, required.index_name, stats.index_name;
