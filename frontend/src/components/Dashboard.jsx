export default function Dashboard({ prediction, riskBand }) {
  const status = prediction?.is_crash ? "Crash Detected" : "Safe Ride";
  const probability = prediction ? (prediction.crash_probability * 100).toFixed(1) : "0.0";
  const threshold = prediction ? prediction.threshold.toFixed(2) : "0.75";

  return (
    <section className="card">
      <h2>Live Dashboard</h2>
      <div className={prediction?.is_crash ? "status-panel crash" : "status-panel safe"}>
        <p className="status-label">Current status</p>
        <p className="status-value">{status}</p>
      </div>
      <div className="metrics">
        <div>
          <span>Crash Probability</span>
          <strong>{probability}%</strong>
        </div>
        <div>
          <span>Threshold</span>
          <strong>{threshold}</strong>
        </div>
        <div>
          <span>Risk Band</span>
          <strong>{riskBand}</strong>
        </div>
        <div>
          <span>Alert</span>
          <strong>{prediction?.alert_triggered ? "Triggered" : "Standby"}</strong>
        </div>
      </div>
    </section>
  );
}
