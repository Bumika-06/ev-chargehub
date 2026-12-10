import { useParams } from "react-router-dom";

export default function Booking() {
  const { stationId } = useParams();

  return (
    <section className="page">
      <h1>Reserve a Charging Slot</h1>
      <p>Station ID: {stationId}</p>
      <p>Booking functionality is coming soon.</p>
    </section>
  );
}
