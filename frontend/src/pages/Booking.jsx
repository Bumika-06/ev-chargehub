import { useEffect, useState } from 'react';
import { useNavigate, useParams, useSearchParams, Link } from 'react-router-dom';
import { stationService } from '../services/stationService';
import { bookingService } from '../services/bookingService';

function localDateTimeValue(date) {
  const offset = date.getTimezoneOffset();
  return new Date(date.getTime() - offset * 60000).toISOString().slice(0, 16);
}

export default function Booking() {
  const { stationId } = useParams();
  const [search] = useSearchParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [chargerId, setChargerId] = useState(search.get('charger') || '');
  const [start, setStart] = useState('');
  const [end, setEnd] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const now = new Date();
    setStart(localDateTimeValue(new Date(now.getTime() + 60 * 60000)));
    setEnd(localDateTimeValue(new Date(now.getTime() + 120 * 60000)));
    let active = true;
    stationService.details(stationId)
      .then((r) => active && setData(r.data.data))
      .catch(() => active && setError('Station not found or server unavailable.'));
    return () => { active = false; };
  }, [stationId]);

  async function submit(e) {
    e.preventDefault();
    if (!localStorage.getItem('ev_chargehub_token')) {
      navigate('/login');
      return;
    }
    if (!chargerId) { setError('Choose an available charger.'); return; }
    setBusy(true); setError('');
    try {
      await bookingService.create({
        charger_id: Number(chargerId),
        start_time: `${start.replace('T', ' ')}:00`,
        end_time: `${end.replace('T', ' ')}:00`,
      });
      navigate('/bookings');
    } catch (e2) {
      setError(e2.response?.data?.error?.message || 'Could not create booking.');
    } finally { setBusy(false); }
  }

  if (!data) return <section className="wrap"><p>{error || 'Loading…'}</p></section>;
  const available = data.chargers.filter((c) => c.status === 'available');
  return <section className="wrap">
    <form className="card narrow" onSubmit={submit}>
      <h1>Reserve a charger</h1><p>{data.station.name} · {data.station.city}</p>
      <label>Charger<select value={chargerId} onChange={(e) => setChargerId(e.target.value)} required>
        <option value="">Select charger</option>
        {available.map((c) => <option value={c.id} key={c.id}>{c.charger_code} · {c.connector_type} · {c.power_kw} kW · ₹{c.price_per_kwh}/kWh</option>)}
      </select></label>
      <label>Start time<input type="datetime-local" value={start} min={localDateTimeValue(new Date())} onChange={(e) => setStart(e.target.value)} required /></label>
      <label>End time<input type="datetime-local" value={end} min={start} onChange={(e) => setEnd(e.target.value)} required /></label>
      <p role="alert">{error}</p>
      <button className="button" disabled={busy || !available.length}>{busy ? 'Reserving…' : 'Confirm reservation'}</button>
      {!available.length && <p>No available chargers at this station.</p>}
      <p><Link to={`/stations/${stationId}`}>Back to station</Link></p>
    </form>
  </section>;
}
