import { useEffect, useState } from 'react';
import StationCard from '../components/StationCard';
import { stationService } from '../services/stationService';

export default function Stations() {
  const [stations, setStations] = useState([]);
  const [q, setQ] = useState('');
  const [error, setError] = useState('');
  useEffect(() => {
    let active = true;
    stationService.list()
      .then((response) => active && setStations(response.data.data.stations))
      .catch(() => active && setError('Could not load stations. Check that the Flask server and MySQL are running.'));
    return () => { active = false; };
  }, []);
  const filtered = stations.filter((s) => `${s.name} ${s.address} ${s.city}`.toLowerCase().includes(q.toLowerCase()));
  return <section className="wrap">
    <h1>Charging stations</h1>
    <p>Choose a station and reserve one of its available chargers.</p>
    <div className="filters"><input aria-label="Search stations" placeholder="Search name or location" value={q} onChange={(e) => setQ(e.target.value)} /></div>
    {error && <p role="alert">{error}</p>}
    <div className="grid">{filtered.map((station) => <StationCard key={station.id} station={station} />)}</div>
    {!error && !filtered.length && <p>No stations found. Add stations and chargers using the admin account.</p>}
  </section>;
}
