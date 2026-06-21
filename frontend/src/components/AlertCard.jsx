export default function AlertCard({ alert, prediction }) {
  if (!alert) {
    return (
      <section className="card">
        <h2>Alert Center</h2>
        <p className="muted">No alert triggered yet. System is monitoring incoming telemetry.</p>
        <p className="muted">Current probability: {prediction ? (prediction.crash_probability * 100).toFixed(1) : "0.0"}%</p>
      </section>
    );
  }

  return (
    <section className="card alert-card">
      <h2>Alert Center</h2>
      <p className="alert-badge">Emergency Alert Sent</p>
      <p>{alert.message}</p>
      <p className="muted">Sent: {alert.sent ? "Yes" : "No"}</p>
    </section>
  );
}
