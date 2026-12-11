import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { stationService } from '../services/stationService';

export default function StationDetails() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    let active = true;
    stationService.details(id)
      .then((response) => active && setData(response.data.data))
      .catch((e) => active && setError(e.response?.data?.error?.message || 'Could not load station.'));
    return () => { active = false; };
  }, [id]);

  if (error) return <section className="wrap"><Link to="/stations">← All stations</Link><p role="alert">{error}</p></section>;
  if (!data) return <section className="wrap"><p>Loading station…</p></section>;
  const { station, chargers } = data;
  return <section className="wrap">
    <Link to="/stations">← All stations</Link>
    <article className="card">
      <h1>{station.name}</h1><p>{station.address}, {station.city}</p>
      <h3>Chargers</h3>
      <div className="grid">{chargers.map((c) => <div className="card" key={c.id}>
        <h3>{c.charger_code}</h3>
        <p>{c.connector_type} · {c.power_kw} kW</p>
        <p>₹{c.price_per_kwh.toFixed(2)} per kWh</p>
        <p>Status: {c.status}</p>
        {c.status === 'available' && <Link className="button" to={`/booking/${station.id}?charger=${c.id}`}>Reserve this charger</Link>}
      </div>)}</div>
      {!chargers.length && <p>No chargers are listed for this station.</p>}
    </article>
  </section>;
}
