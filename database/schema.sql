-- EV ChargeHub database schema (MySQL 8.0.16 or newer)
-- All dates and times are stored as Indian local time (IST).

CREATE DATABASE IF NOT EXISTS ev_chargehub
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

USE ev_chargehub;

CREATE TABLE IF NOT EXISTS users (
  id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
  full_name     VARCHAR(100) NOT NULL,
  email         VARCHAR(150) NOT NULL,
  phone         VARCHAR(15)  NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role          ENUM('user','admin') NOT NULL DEFAULT 'user',
  created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_email (email)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stations (
  id         INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name       VARCHAR(100) NOT NULL,
  address    VARCHAR(255) NOT NULL,
  city       VARCHAR(80)  NOT NULL,
  is_active  BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_stations_name_city (name, city),
  KEY idx_stations_city (city)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS chargers (
  id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
  station_id     INT UNSIGNED NOT NULL,
  charger_code   VARCHAR(20) NOT NULL,
  connector_type ENUM('CCS2','CHAdeMO','Type2') NOT NULL,
  power_kw       DECIMAL(5,1) NOT NULL,
  price_per_kwh  DECIMAL(6,2) NOT NULL,
  status         ENUM('available','maintenance','inactive')
                 NOT NULL DEFAULT 'available',
  created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_chargers_station_code (station_id, charger_code),
  CONSTRAINT fk_chargers_station
    FOREIGN KEY (station_id) REFERENCES stations (id),
  CONSTRAINT chk_chargers_power CHECK (power_kw > 0),
  CONSTRAINT chk_chargers_price CHECK (price_per_kwh >= 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS bookings (
  id           INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id      INT UNSIGNED NOT NULL,
  charger_id   INT UNSIGNED NOT NULL,
  start_time   DATETIME NOT NULL,
  end_time     DATETIME NOT NULL,
  status       ENUM('confirmed','cancelled','completed')
               NOT NULL DEFAULT 'confirmed',
  cancelled_at DATETIME NULL,
  created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_bookings_charger_time (charger_id, status, start_time, end_time),
  KEY idx_bookings_user_time (user_id, start_time),
  CONSTRAINT fk_bookings_user
    FOREIGN KEY (user_id) REFERENCES users (id),
  CONSTRAINT fk_bookings_charger
    FOREIGN KEY (charger_id) REFERENCES chargers (id),
  CONSTRAINT chk_bookings_time CHECK (end_time > start_time)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS charging_sessions (
  id         INT UNSIGNED NOT NULL AUTO_INCREMENT,
  booking_id INT UNSIGNED NOT NULL,
  started_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ended_at   DATETIME NULL,
  energy_kwh DECIMAL(7,2) NULL,
  cost       DECIMAL(9,2) NULL,
  status     ENUM('active','completed') NOT NULL DEFAULT 'active',
  PRIMARY KEY (id),
  UNIQUE KEY uq_sessions_booking (booking_id),
  KEY idx_sessions_status (status),
  CONSTRAINT fk_sessions_booking
    FOREIGN KEY (booking_id) REFERENCES bookings (id),
  CONSTRAINT chk_sessions_time CHECK (ended_at >= started_at),
  CONSTRAINT chk_sessions_energy CHECK (energy_kwh >= 0),
  CONSTRAINT chk_sessions_cost CHECK (cost >= 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS payments (
  id         INT UNSIGNED NOT NULL AUTO_INCREMENT,
  session_id INT UNSIGNED NOT NULL,
  amount     DECIMAL(9,2) NOT NULL,
  method     ENUM('simulated_upi','simulated_card') NOT NULL,
  status     ENUM('pending','paid','failed') NOT NULL DEFAULT 'pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  paid_at    DATETIME NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_payments_session (session_id),
  CONSTRAINT fk_payments_session
    FOREIGN KEY (session_id) REFERENCES charging_sessions (id),
  CONSTRAINT chk_payments_amount CHECK (amount >= 0)
) ENGINE=InnoDB;