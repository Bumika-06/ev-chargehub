import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { bookingService } from '../services/bookingService';

export default function Dashboard() {
  const [bookings, setBookings] = useState([]);
  const [error, setError] = useState('');
  useEffect(() => {
    bookingService.list().then((r) => setBookings(r.data.data.bookings))
      .catch(() => setError('Sign in to see your dashboard.'));
  }, []);
  const count = (status) => bookings.filter((b) => b.status === status).length;
  return <section className="wrap">
    <h1>Your dashboard</h1><p>Your account reservation overview.</p>
    {error && <p role="alert">{error}</p>}
    <div className="grid">
      {[['Total bookings', bookings.length], ['Confirmed', count('confirmed')], ['Completed', count('completed')], ['Cancelled', count('cancelled')]].map(([label, n]) => <article className="card" key={label}><small>{label}</small><h1>{n}</h1></article>)}
    </div>
    <div className="filters"><Link className="button" to="/stations">Find stations</Link><Link className="button" to="/bookings">My bookings</Link></div>
  </section>;
}
