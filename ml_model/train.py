from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

FEATURE_COLUMNS = [
    "accel_magnitude",
    "impact_delta",
    "speed",
    "jerk_proxy",
    "latitude",
    "longitude",
]


def train_model(data_path: Path, model_out: Path, threshold: float = 0.75) -> None:
    df = pd.read_csv(data_path)

    x = df[FEATURE_COLUMNS]
    y = df["crash"]

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=220,
        max_depth=10,
        min_samples_leaf=2,
        random_state=42,
    )
    model.fit(x_train, y_train)

    preds = model.predict(x_test)
    print(classification_report(y_test, preds, digits=4))

    model_out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "threshold": threshold,
            "feature_columns": FEATURE_COLUMNS,
        },
        model_out,
    )
    print(f"Saved model to: {model_out}")


if __name__ == "__main__":
    train_model(
        data_path=Path("ml_model/data/sensor_crash_dataset.csv"),
        model_out=Path("backend/src/models/crash_model.joblib"),
    )
