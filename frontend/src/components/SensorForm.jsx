import { useState } from "react";

const initialState = {
  accel_x: 9.5,
  accel_y: 0.2,
  accel_z: 9.8,
  speed: 25,
  latitude: 12.9352,
  longitude: 77.6245,
};

export default function SensorForm({ onSubmit, loading }) {
  const [formData, setFormData] = useState(initialState);

  const presets = {
    normalRide: {
      accel_x: 1.2,
      accel_y: 0.4,
      accel_z: 9.6,
      speed: 12,
      latitude: 12.9352,
      longitude: 77.6245,
    },
    hardBrake: {
      accel_x: 7.8,
      accel_y: 3.6,
      accel_z: 11.2,
      speed: 28,
      latitude: 12.9361,
      longitude: 77.6239,
    },
    likelyCrash: {
      accel_x: 24.5,
      accel_y: 2.1,
      accel_z: 19.3,
      speed: 46,
      latitude: 12.9352,
      longitude: 77.6245,
    },
  };

  const handleChange = (event) => {
    const { name, value } = event.target;
    setFormData((prev) => ({ ...prev, [name]: Number(value) }));
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    onSubmit({ ...formData, timestamp: new Date().toISOString() });
  };

  const applyPreset = (presetKey) => {
    setFormData(presets[presetKey]);
  };

  const labels = {
    accel_x: "Accelerometer X",
    accel_y: "Accelerometer Y",
    accel_z: "Accelerometer Z",
    speed: "Speed (km/h)",
    latitude: "Latitude",
    longitude: "Longitude",
  };

  return (
    <section className="card">
      <h2>Sensor Simulation</h2>
      <div className="preset-row">
        <button type="button" className="preset" onClick={() => applyPreset("normalRide")}>Normal Ride</button>
        <button type="button" className="preset" onClick={() => applyPreset("hardBrake")}>Hard Brake</button>
        <button type="button" className="preset" onClick={() => applyPreset("likelyCrash")}>Likely Crash</button>
      </div>
      <form className="form-grid" onSubmit={handleSubmit}>
        {Object.entries(formData).map(([key, value]) => (
          <label key={key}>
            {labels[key]}
            <input name={key} value={value} type="number" step="any" onChange={handleChange} required />
          </label>
        ))}
        <button type="submit" className="submit" disabled={loading}>
          {loading ? "Processing..." : "Upload & Predict"}
        </button>
      </form>
    </section>
  );
}
