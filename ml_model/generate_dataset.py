from pathlib import Path

import numpy as np
import pandas as pd


def generate_dataset(output_path: Path, n_samples: int = 3000, seed: int = 42) -> None:
    rng = np.random.default_rng(seed)

    n_normal = n_samples // 2
    n_crash = n_samples - n_normal

    normal = pd.DataFrame(
        {
            "accel_magnitude": rng.normal(9.8, 1.2, n_normal),
            "impact_delta": rng.normal(0.9, 0.7, n_normal).clip(0, None),
            "speed": rng.normal(28.0, 8.0, n_normal).clip(0, None),
            "jerk_proxy": rng.normal(30.0, 12.0, n_normal).clip(0, None),
            "latitude": rng.uniform(12.80, 12.99, n_normal),
            "longitude": rng.uniform(77.50, 77.73, n_normal),
            "crash": 0,
        }
    )

    crash = pd.DataFrame(
        {
            "accel_magnitude": rng.normal(21.0, 5.2, n_crash).clip(9.81, None),
            "impact_delta": rng.normal(11.0, 3.2, n_crash).clip(3.0, None),
            "speed": rng.normal(42.0, 11.0, n_crash).clip(5, None),
            "jerk_proxy": rng.normal(390.0, 100.0, n_crash).clip(60, None),
            "latitude": rng.uniform(12.80, 12.99, n_crash),
            "longitude": rng.uniform(77.50, 77.73, n_crash),
            "crash": 1,
        }
    )

    df = pd.concat([normal, crash], ignore_index=True)
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"Dataset created at: {output_path}")
    print(df["crash"].value_counts().to_string())


if __name__ == "__main__":
    generate_dataset(output_path=Path("ml_model/data/sensor_crash_dataset.csv"))
