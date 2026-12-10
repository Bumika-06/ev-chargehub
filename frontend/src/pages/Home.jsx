import { Link } from "react-router-dom";

export default function Home() {
  return (
    <section className="hero">

      <span className="project-label">
        ABL 1 - Software Simulation
      </span>

      <h1>Power Your Journey.<br />
        <span>Charge Smarter.</span>
      </h1>

      <p className="subtitle">
        Welcome to EV ChargeHub
      </p>

      <p className="description">
        Find EV charging stations, check charger
        availability and reserve your preferred
        charging slots in one place.
      </p>

      <div className="hero-buttons">
        <Link to="/stations" className="primary-button">
          Explore Stations
        </Link>

        <Link to="/register" className="secondary-button">
          Get Started
        </Link>
      </div>

      <div className="features">

        <div className="feature-card">
          <span className="feature-icon">📍</span>
          <h3>Find Stations</h3>
          <p>Discover EV charging stations.</p>
        </div>

        <div className="feature-card">
          <span className="feature-icon">🔋</span>
          <h3>Check Availability</h3>
          <p>View chargers and available time slots.</p>
        </div>

        <div className="feature-card">
          <span className="feature-icon">📅</span>
          <h3>Reserve Slots</h3>
          <p>Book your preferred charging slot.</p>
        </div>

      </div>

      <p className="simulation-note">
        College project simulation. Station and booking
        functionality is under development.
      </p>

    </section>
  );
}
