import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Stations from "./pages/Stations";
import StationDetails from "./pages/StationDetails";
import Booking from "./pages/Booking";
import BookingHistory from "./pages/BookingHistory";
import NotFound from "./pages/NotFound";

export default function App() {
  return (
    <>
      <Navbar />
      <main className="container">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/stations" element={<Stations />} />
          <Route path="/stations/:id" element={<StationDetails />} />
          <Route path="/booking/:stationId" element={<Booking />} />
          <Route path="/bookings" element={<BookingHistory />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <footer className="footer">
        EV ChargeHub | ABL 1 | Software Simulation
      </footer>
    </>
  );
}
