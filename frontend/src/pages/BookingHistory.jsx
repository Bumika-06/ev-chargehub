import { useCallback, useEffect, useState } from 'react';
import { bookingService } from '../services/bookingService';

export default function BookingHistory() {
  const [bookings, setBookings] = useState([]);
  const [error, setError] = useState('');
  const [energy, setEnergy] = useState({});
  const [busyId, setBusyId] = useState(null);
  const [receipt, setReceipt] = useState(null);

  const refresh = useCallback(async () => {
    try {
      const response = await bookingService.list();
      setBookings(response.data.data.bookings);
      setError('');
    } catch (e) {
      setError(e.response?.data?.error?.message || 'Please sign in to view your bookings.');
    }
  }, []);

  useEffect(() => { refresh(); }, [refresh]);

  async function run(id, action) {
    setBusyId(id); setError('');
    try { await action(); await refresh(); }
    catch (e) { setError(e.response?.data?.error?.message || 'The action could not be completed.'); }
    finally { setBusyId(null); }
  }

  async function showReceipt(paymentId) {
    try {
      const r = await bookingService.receipt(paymentId);
      setReceipt(r.data.data.receipt);
    } catch (e) { setError(e.response?.data?.error?.message || 'Receipt unavailable.'); }
  }

  return <section className="wrap">
    <h1>My bookings</h1>
    <p>Reservations, charging sessions and simulated payment status.</p>
    {error && <p role="alert">{error}</p>}
    {!bookings.length && !error && <p>No bookings yet.</p>}
    <div className="grid">{bookings.map((b) => <article className="card" key={b.id}>
      <h3>{b.station_name} · {b.charger_code}</h3>
      <p>{b.start_time} to {b.end_time}</p>
      <p>Booking: <strong>{b.status}</strong></p>
      {b.status === 'confirmed' && !b.session_id && <>
        <button className="plain" disabled={busyId === b.id} onClick={() => run(b.id, () => bookingService.cancel(b.id))}>Cancel booking</button>
        <button className="button" disabled={busyId === b.id} onClick={() => run(b.id, () => bookingService.startSession(b.id))}>Start charging session</button>
      </>}
      {b.session_id && <>
        <p>Session: {b.session_status} {b.energy_kwh != null && `· ${b.energy_kwh} kWh`}</p>
        {b.session_status === 'active' && <div>
          <label>Energy delivered (kWh)<input type="number" min="0.01" max="500" step="0.01" value={energy[b.session_id] || ''} onChange={(e) => setEnergy((p) => ({ ...p, [b.session_id]: e.target.value }))} /></label>
          <button className="button" disabled={busyId === b.id || !energy[b.session_id]} onClick={() => run(b.id, () => bookingService.completeSession(b.session_id, Number(energy[b.session_id])))}>Complete session</button>
        </div>}
        {b.session_status === 'completed' && <>
          <p>Cost: ₹{Number(b.cost).toFixed(2)}</p>
          <p>Payment: {b.payment_status}</p>
          {b.payment_status !== 'paid' && <button className="button" disabled={busyId === b.id} onClick={() => run(b.id, () => bookingService.simulatePayment(b.payment_id, 'simulated_upi'))}>Simulate UPI payment</button>}
          {b.payment_status === 'paid' && <button className="plain" onClick={() => showReceipt(b.payment_id)}>View receipt</button>}
        </>}
      </>}
    </article>)}</div>
    {receipt && <article className="card">
      <h2>Payment receipt #{receipt.payment_id}</h2>
      <p>{receipt.full_name} · {receipt.email}</p>
      <p>{receipt.station_name} · {receipt.charger_code}</p>
      <p>Energy: {receipt.energy_kwh} kWh</p>
      <p>Amount: ₹{Number(receipt.amount).toFixed(2)}</p>
      <p>Payment: {receipt.payment_status} ({receipt.method})</p>
      <button className="plain" onClick={() => setReceipt(null)}>Close receipt</button>
    </article>}
  </section>;
}
