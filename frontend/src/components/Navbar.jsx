import { NavLink } from "react-router-dom";

export default function Navbar() {
  return (
    <nav className="navbar">
      <NavLink to="/" className="logo">
        EV ChargeHub
      </NavLink>

      <div className="nav-links">
        <NavLink to="/" end>Home</NavLink>
        <NavLink to="/stations">Stations</NavLink>
        <NavLink to="/dashboard">Dashboard</NavLink>
        <NavLink to="/bookings">My Bookings</NavLink>
        <NavLink to="/login">Login</NavLink>
        <NavLink to="/register" className="register-link">
          Register
        </NavLink>
      </div>
    </nav>
  );
}
