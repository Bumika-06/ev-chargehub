import { Routes, Route, Link } from 'react-router-dom';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import Auth from './pages/Auth';
import Stations from './pages/Stations';
import StationDetails from './pages/StationDetails';
import Booking from './pages/Booking';
import BookingHistory from './pages/BookingHistory';
import Dashboard from './pages/Dashboard';

export default function App() {
  return <>
    <Navbar />
    <main>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Auth key="login" />} />
        <Route path="/register" element={<Auth key="register" register />} />
        <Route path="/stations" element={<Stations />} />
        <Route path="/stations/:id" element={<StationDetails />} />
        <Route path="/booking/:stationId" element={<Booking />} />
        <Route path="/bookings" element={<BookingHistory />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="*" element={<section className="wrap"><h1>Page not found</h1><Link to="/">Return home</Link></section>} />
      </Routes>
    </main>
    <footer><strong>⚡ EV ChargeHub</strong><p>Plan your next electric journey.</p><small>Simulated charging and payments · No real payment gateway.</small></footer>
  </>;
}
