import { useEffect, useRef, useState } from "react";

function normalizePayload(raw) {
  const payload = {
    accel_x: Number(raw.accel_x ?? 0),
    accel_y: Number(raw.accel_y ?? 0),
    accel_z: Number(raw.accel_z ?? 9.81),
    speed: Number(raw.speed ?? 0),
    latitude: Number(raw.latitude ?? 12.9352),
    longitude: Number(raw.longitude ?? 77.6245),
    timestamp: raw.timestamp || new Date().toISOString(),
  };
  return payload;
}

export default function BikeConnection({ onBikeData, loading }) {
  const [serviceUuid, setServiceUuid] = useState("0000181a-0000-1000-8000-00805f9b34fb");
  const [characteristicUuid, setCharacteristicUuid] = useState("00002a58-0000-1000-8000-00805f9b34fb");
  const [deviceName, setDeviceName] = useState("Not connected");
  const [connectionState, setConnectionState] = useState("idle");
  const [lastPacket, setLastPacket] = useState("No packet yet");
  const [error, setError] = useState("");
  const [demoOn, setDemoOn] = useState(false);

  const timerRef = useRef(null);
  const characteristicRef = useRef(null);

  const handleNotification = async (event) => {
    try {
      const value = event.target.value;
      const bytes = new Uint8Array(value.buffer);
      const text = new TextDecoder().decode(bytes);
      const parsed = JSON.parse(text);
      const payload = normalizePayload(parsed);
      setLastPacket(text);
      await onBikeData(payload);
    } catch {
      setError("Could not parse BLE packet. Expect JSON with accel_x/accel_y/accel_z/speed/latitude/longitude.");
    }
  };

  const connectBike = async () => {
    setError("");
    if (!navigator.bluetooth) {
      setError("Web Bluetooth is not available in this browser. Use Manual Entry or Demo Stream.");
      return;
    }

    try {
      setConnectionState("connecting");
      const device = await navigator.bluetooth.requestDevice({
        acceptAllDevices: true,
        optionalServices: [serviceUuid],
      });

      const server = await device.gatt.connect();
      const service = await server.getPrimaryService(serviceUuid);
      const characteristic = await service.getCharacteristic(characteristicUuid);

      characteristicRef.current = characteristic;
      await characteristic.startNotifications();
      characteristic.addEventListener("characteristicvaluechanged", handleNotification);

      setDeviceName(device.name || "Unnamed bike sensor");
      setConnectionState("connected");
    } catch (err) {
      setConnectionState("idle");
      setError(err?.message || "Failed to connect with bike sensor.");
    }
  };

  const disconnectBike = async () => {
    try {
      if (characteristicRef.current) {
        characteristicRef.current.removeEventListener("characteristicvaluechanged", handleNotification);
      }
      setConnectionState("idle");
      setDeviceName("Not connected");
    } catch {
      setConnectionState("idle");
    }
  };

  const startDemoStream = () => {
    if (timerRef.current) return;
    setDemoOn(true);
    timerRef.current = setInterval(async () => {
      const now = Date.now();
      const phase = Math.floor((now / 3000) % 3);

      const packet =
        phase === 2
          ? {
              accel_x: 23 + Math.random() * 2,
              accel_y: 1 + Math.random() * 2,
              accel_z: 18 + Math.random() * 3,
              speed: 42 + Math.random() * 8,
              latitude: 12.9352,
              longitude: 77.6245,
            }
          : {
              accel_x: 1 + Math.random() * 2,
              accel_y: Math.random(),
              accel_z: 9.3 + Math.random() * 0.8,
              speed: 12 + Math.random() * 12,
              latitude: 12.9352,
              longitude: 77.6245,
            };

      const payload = normalizePayload(packet);
      setLastPacket(JSON.stringify(packet));
      await onBikeData(payload);
    }, 3500);
  };

  const stopDemoStream = () => {
    setDemoOn(false);
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  };

  useEffect(() => {
    return () => {
      stopDemoStream();
    };
  }, []);

  return (
    <section className="card">
      <h2>Connect Bike Sensor</h2>
      <p className="muted">Option 1: Connect a BLE bike sensor sending JSON packets. Option 2: Use demo stream to test without hardware.</p>

      <div className="form-grid">
        <label>
          BLE Service UUID
          <input value={serviceUuid} onChange={(e) => setServiceUuid(e.target.value)} />
        </label>
        <label>
          BLE Characteristic UUID
          <input value={characteristicUuid} onChange={(e) => setCharacteristicUuid(e.target.value)} />
        </label>
      </div>

      <div className="preset-row">
        <button type="button" className="preset" onClick={connectBike} disabled={loading || connectionState === "connected"}>
          {connectionState === "connecting" ? "Connecting..." : "Connect Bluetooth"}
        </button>
        <button type="button" className="preset" onClick={disconnectBike}>
          Disconnect
        </button>
        <button type="button" className="preset" onClick={startDemoStream} disabled={demoOn || loading}>
          Start Demo Stream
        </button>
        <button type="button" className="preset" onClick={stopDemoStream} disabled={!demoOn}>
          Stop Demo Stream
        </button>
      </div>

      <p className="muted">Device: {deviceName}</p>
      <p className="muted">Last packet: {lastPacket}</p>
      {error ? <p className="error">{error}</p> : null}
    </section>
  );
}
