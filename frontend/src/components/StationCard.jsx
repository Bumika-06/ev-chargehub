import { Link } from 'react-router-dom';

export default function StationCard({ station: s }) {
  return <article className="card">
    <div className="station-art">⚡</div>
    <small>{s.city}</small>
    <h3>{s.name}</h3>
    <p>{s.address}</p>
    <p>{s.charger_count} chargers · {s.available_count} available</p>
    <Link className="button" to={`/stations/${s.id}`}>View details →</Link>
  </article>;
}
