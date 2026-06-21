from math import sqrt
from pathlib import Path

import joblib
import numpy as np


def predict_single(model_path: Path, accel_x: float, accel_y: float, accel_z: float, speed: float, latitude: float, longitude: float) -> dict:
    bundle = joblib.load(model_path)
    model = bundle["model"]
    threshold = float(bundle.get("threshold", 0.65))

    accel_magnitude = sqrt(accel_x ** 2 + accel_y ** 2 + accel_z ** 2)
    impact_delta = abs(accel_magnitude - 9.81)
    jerk_proxy = impact_delta * max(speed, 1.0)

    x = np.array([[accel_magnitude, impact_delta, speed, jerk_proxy, latitude, longitude]], dtype=float)
    probability = float(model.predict_proba(x)[0][1])

    return {
        "is_crash": probability >= threshold and impact_delta >= 3.2,
        "probability": probability,
        "threshold": threshold,
    }


if __name__ == "__main__":
    result = predict_single(
        model_path=Path("ml_model/models/crash_model.joblib"),
        accel_x=12.5,
        accel_y=2.2,
        accel_z=22.0,
        speed=45.0,
        latitude=12.94,
        longitude=77.62,
    )
    print(result)
