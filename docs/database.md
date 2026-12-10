# EV ChargeHub database design

```mermaid
erDiagram
    users ||--o{ bookings : makes
    stations ||--o{ chargers : has
    chargers ||--o{ bookings : "is reserved by"
    bookings ||--o| charging_sessions : "may start"
    charging_sessions ||--o| payments : "may have"

    users {
        int id PK
        varchar full_name
        varchar email UK
        varchar phone
        varchar password_hash
        enum role
        datetime created_at
    }
    stations {
        int id PK
        varchar name
        varchar address
        varchar city
        boolean is_active
        datetime created_at
    }
    chargers {
        int id PK
        int station_id FK
        varchar charger_code
        enum connector_type
        decimal power_kw
        decimal price_per_kwh
        enum status
        datetime created_at
    }
    bookings {
        int id PK
        int user_id FK
        int charger_id FK
        datetime start_time
        datetime end_time
        enum status
        datetime cancelled_at
        datetime created_at
    }
    charging_sessions {
        int id PK
        int booking_id FK,UK
        datetime started_at
        datetime ended_at
        decimal energy_kwh
        decimal cost
        enum status
    }
    payments {
        int id PK
        int session_id FK,UK
        decimal amount
        enum method
        enum status
        datetime created_at
        datetime paid_at
    }
```

## Rules the team should know
- Times are Indian local time, written as `YYYY-MM-DD HH:MM:SS`.
- Roles: `user`, `admin`.
- Connector types: `CCS2`, `CHAdeMO`, `Type2`.
- Charger status: `available`, `maintenance`, `inactive`. "Busy" is worked
  out from bookings and sessions, not stored.
- Booking status: `confirmed`, `cancelled`, `completed`.
- Records are not deleted once other records use them. Deactivate instead.
- The database does NOT block overlapping bookings by itself. The booking API
  will do it: start a transaction, lock the charger row with
  `SELECT ... FOR UPDATE`, check for an overlap, insert, commit.
- Overlap rule: `existing.start_time < new_end AND existing.end_time > new_start`.
