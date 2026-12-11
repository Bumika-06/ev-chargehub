# EV ChargeHub – EV Charging Station Reservation and Management System

A web-based Electric Vehicle (EV) Charging Station Reservation and Management System that allows users to discover configured charging stations, reserve charging slots, manage bookings, track charging sessions and view simulated payment receipts.

## 1. Project Overview

As the adoption of electric vehicles increases, users need a convenient way to locate charging stations and plan their charging sessions.

EV ChargeHub provides a centralized platform for managing charging station reservations and charging-related activities. It connects users with configured charging stations through a web application and maintains booking, session and payment records in a MySQL database.

This project is developed as an academic software engineering prototype.

## 2. Problem Statement

EV owners may face difficulties managing charging schedules and finding available charging slots. Manual reservation processes can lead to scheduling conflicts, poor visibility of booking history and inconvenient payment tracking.

EV ChargeHub aims to simplify this process through a web-based reservation and management system.

## 3. Objectives

- Provide user registration and secure login.
- Display configured EV charging stations and charger information.
- Allow users to reserve charging slots.
- Prevent overlapping reservations.
- Allow users to view and cancel eligible bookings.
- Manage charging session start and completion.
- Calculate charging costs based on energy consumption.
- Generate simulated payment records and receipts.
- Maintain persistent user and transaction records.

## 4. Features

### User Management
- User registration and login.
- Authentication using JWT.
- User-specific booking and payment records.
- Logout and protected-page access.

### Charging Station Management
- Display configured charging stations.
- View station and charger details.
- Display charger information and charging rates.
- Administrative station management functionality.

### Booking Management
- Reserve charging slots.
- Prevent overlapping reservations.
- Validate booking details and time intervals.
- View booking history.
- Cancel eligible bookings and release their slots.

### Charging Session Management
- Start a session within the eligible booking interval.
- Complete a charging session.
- Record energy delivered in kWh.
- Calculate the charging amount using the charger's per-kWh rate.

### Payment Management
- Simulated UPI/card payment.
- Payment status tracking.
- Receipt generation and viewing.

**Note:** Payments are simulated. No actual money is transferred.

## 5. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Build tool | Vite |
| Backend | Python Flask |
| Database | MySQL |
| API communication | REST APIs |
| Authentication | JWT |
| Version control | Git and GitHub |

## 6. System Architecture

The application follows a three-layer architecture:

1. **Presentation Layer:** React frontend for user interactions.
2. **Application Layer:** Flask backend for authentication, booking, charging sessions and payment logic.
3. **Database Layer:** MySQL for persistent application data.

The frontend communicates with the backend through REST APIs, and the backend interacts with MySQL to store and retrieve records.

## 7. Main Database Entities

The application uses relational database tables for:

- Users
- Charging stations
- Chargers
- Bookings
- Charging sessions
- Payments

Refer to `database/schema.sql` for the actual database definitions.

## 8. Project Structure

```text
ev-chargehub/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── auth.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── errors.py
│   │   ├── station_data.py
│   │   └── validators.py
│   ├── tests/
│   └── run.py
│
├── frontend/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       └── App.jsx
│
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   └── phase5_phase6_verify.sql
│
├── docs/
│   ├── api_auth.md
│   ├── api_stations.md
│   └── api_bookings_sessions.md
│
├── PHASE5_PHASE6_README.md
└── README.md
```

## 9. Installation and Setup

### Prerequisites

- Python 3
- Node.js and npm
- MySQL Server
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/bhumika06br/ev-chargehub.git
cd ev-chargehub
```

### Step 2: Set up the database

1. Start MySQL Server.
2. Create the project database.
3. Execute `database/schema.sql`.
4. Execute `database/seed.sql` when setting up an empty development database.

Do not execute `database/reset.sql` on an existing database because it drops existing data.

### Step 3: Configure the backend

```bash
cd backend
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the backend dependencies using the project's dependency file, if provided.

Configure the database credentials and a sufficiently strong Flask `SECRET_KEY` in `backend/.env`, following the existing backend configuration.

Start the backend:

```powershell
python run.py
```

### Step 4: Set up the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

## 10. Testing

The following functional tests have been performed successfully:

- Duplicate booking prevention.
- Booking cancellation and slot release.
- Database persistence after backend restart.
- Payment status and receipt verification.
- User-specific booking and payment access.
- Invalid login rejection.
- Logout and protected-page access.

Additional administrative and deployment testing should be performed according to the final evaluation requirements.

## 11. Limitations

- Station information is based on configured project data.
- Live public charging station discovery is not integrated.
- Real-time charger hardware communication is not implemented.
- Charging sessions are simulated through the application.
- Payments are simulated and do not use an actual payment gateway.
- GPS-based nearby station discovery is not currently implemented.

## 12. Future Enhancements

- GPS-based nearby charging station discovery.
- Integration with live charging station operator APIs.
- Real-time charger availability.
- OCPP/OCPI-based charger communication.
- Actual payment gateway integration.
- Interactive station maps.
- Notifications and booking reminders.

## 13. Additional Documentation

- `PHASE5_PHASE6_README.md` – Phase 5 and Phase 6 implementation details.
- `docs/api_auth.md` – Authentication API documentation.
- `docs/api_stations.md` – Station API documentation.
- `docs/api_bookings_sessions.md` – Booking and charging session API documentation.
- `database/schema.sql` – Database structure.

## 14. Repository

GitHub: https://github.com/bhumika06br/ev-chargehub

---

**EV ChargeHub – Simplifying EV Charging Station Reservations and Management.**