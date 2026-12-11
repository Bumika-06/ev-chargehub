import { Link } from 'react-router-dom';
import { useEffect, useState } from 'react';
import StationCard from '../components/StationCard';
import { stationService } from '../services/stationService';

export default function Home() {
  const [stations, setStations] = useState([]);
  useEffect(() => {
    stationService.list().then((r) => setStations(r.data.data.stations.slice(0, 3))).catch(() => {});
  }, []);
  return <>
    <section className="hero"><div>
      <small>THE FUTURE IS ELECTRIC</small>
      <h1>Your journey.<br /><em>Fully charged.</em></h1>
      <p>Discover charging stations and reserve a charger for your EV.</p>
      <Link className="button lime" to="/stations">Find a station →</Link>
    </div>
    <svg viewBox="0 0 440 300" role="img" aria-label="Electric car and charger">
      <circle cx="230" cy="145" r="135" fill="#244b3b" /><rect x="320" y="35" width="70" height="210" rx="14" fill="#e4eee7" />
      <rect x="330" y="48" width="50" height="65" rx="6" fill="#12352a" /><path d="M355 55 L339 82 H353 L348 104 L372 74 H357Z" fill="#a3f56b" />
      <path d="M390 125 Q435 125 420 220 Q400 270 285 195" stroke="#a3f56b" strokeWidth="6" fill="none" />
      <path d="M30 185 L85 120 H210 L270 185 Q290 190 290 235 H20 V205 Q20 190 30 185" fill="#a3f56b" />
      <path d="M92 132 H205 L250 180 H52Z" fill="#315c4a" /><circle cx="75" cy="235" r="28" fill="#101f19" /><circle cx="240" cy="235" r="28" fill="#101f19" />
      <circle cx="75" cy="235" r="11" fill="#aabdb0" /><circle cx="240" cy="235" r="11" fill="#aabdb0" />
    </svg></section>
    <section className="wrap"><h2>How it works</h2><div className="grid">
      {['Find a station and charger', 'Choose your reservation time', 'Start a session and simulate payment'].map((s, i) => <article className="card" key={s}><small>STEP 0{i + 1}</small><h3>{s}</h3></article>)}
    </div></section>
    <section className="wrap"><h2>Charging stations</h2><p>Live stations loaded from your EV ChargeHub database.</p>
      <div className="grid">{stations.map((s) => <StationCard key={s.id} station={s} />)}</div>
      {!stations.length && <p>No stations loaded yet. Start the backend and seed the database.</p>}
      <Link className="button" to="/stations">View all stations</Link>
    </section>
  </>;
}
