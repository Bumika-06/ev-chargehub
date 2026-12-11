import { NavLink, useNavigate } from 'react-router-dom';

export default function Navbar() {
  const navigate = useNavigate();
  const loggedIn = Boolean(localStorage.getItem('ev_chargehub_token'));
  function logout() {
    localStorage.removeItem('ev_chargehub_token');
    localStorage.removeItem('ev_chargehub_user');
    navigate('/');
    window.location.reload();
  }
  return <header>
    <NavLink className="brand" to="/">⚡ EV ChargeHub</NavLink>
    <nav>
      {[['/', 'Home'], ['/stations', 'Stations'], ['/dashboard', 'Dashboard'], ['/bookings', 'My Bookings']].map(([url, label]) => <NavLink key={url} to={url} end={url === '/'}>{label}</NavLink>)}
      {loggedIn ? <button className="plain" onClick={logout}>Logout</button> : <><NavLink to="/login">Login</NavLink><NavLink to="/register">Get Started</NavLink></>}
    </nav>
  </header>;
}
