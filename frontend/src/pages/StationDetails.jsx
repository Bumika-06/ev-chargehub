import { useParams } from "react-router-dom";

export default function StationDetails() {
  const { id } = useParams();

  return (
    <section className="page">
      <h1>Station Details</h1>
      <p>Station ID: {id}</p>
      <p>Charger availability is coming soon.</p>
    </section>
  );
}
