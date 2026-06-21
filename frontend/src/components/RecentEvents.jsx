function formatTimestamp(value) {
  if (!value) return "No time";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Unknown";
  return date.toLocaleTimeString();
}

export default function RecentEvents({ events }) {
  return (
    <section className="card">
      <h2>Recent Sensor Events</h2>
      {!events.length ? <p className="muted">No recent data yet.</p> : null}
      <ul className="event-list">
        {events.map((event, index) => (
          <li key={event.sample_id || index} className="event-item">
            <div>
              <strong>{formatTimestamp(event.timestamp)}</strong>
              <p className="muted">Speed {Number(event.speed).toFixed(1)} km/h</p>
            </div>
            <div className="event-dot" />
          </li>
        ))}
      </ul>
    </section>
  );
}
