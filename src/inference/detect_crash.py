import argparse
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

try:
    from src.config import InferenceConfig
except ModuleNotFoundError:
    from config import InferenceConfig


def smooth_scores(scores: list[float], window: int) -> list[float]:
    if window <= 1:
        return scores
    arr = np.array(scores, dtype=np.float32)
    kernel = np.ones(window, dtype=np.float32) / float(window)
    smoothed = np.convolve(arr, kernel, mode="same")
    return smoothed.tolist()


def preprocess_frame(frame: np.ndarray, image_size: int) -> np.ndarray:
    frame_resized = cv2.resize(frame, (image_size, image_size))
    frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
    return np.expand_dims(frame_rgb.astype(np.float32), axis=0)


def run_inference(video_path: Path, model_path: Path, output_csv: Path, threshold: float, smooth_window: int) -> None:
    import tensorflow as tf

    model = tf.keras.models.load_model(model_path)
    image_size = model.input_shape[1]

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    frame_numbers = []
    timestamps = []
    raw_scores = []

    idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        x = preprocess_frame(frame, image_size)
        score = float(model.predict(x, verbose=0)[0][0])

        frame_numbers.append(idx)
        timestamps.append(idx / fps)
        raw_scores.append(score)

        idx += 1

    cap.release()

    smoothed = smooth_scores(raw_scores, smooth_window)
    labels = ["crash" if s >= threshold else "normal" for s in smoothed]

    df = pd.DataFrame(
        {
            "frame": frame_numbers,
            "time_sec": timestamps,
            "score": raw_scores,
            "smoothed_score": smoothed,
            "prediction": labels,
        }
    )

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False)

    crash_events = (df["prediction"] == "crash").sum()
    print(f"[DONE] Predictions saved to: {output_csv}")
    print(f"[INFO] Total frames: {len(df)} | Crash-labeled frames: {crash_events}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run crash detection inference on a video")
    parser.add_argument("--video", type=Path, required=True, help="Video file path")
    parser.add_argument("--model-path", type=Path, required=True, help="Trained model path")
    parser.add_argument("--output", type=Path, required=True, help="Output CSV path")
    parser.add_argument("--threshold", type=float, default=InferenceConfig.positive_threshold, help="Crash decision threshold")
    parser.add_argument("--smooth-window", type=int, default=InferenceConfig.smooth_window, help="Rolling smooth window")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_inference(args.video, args.model_path, args.output, args.threshold, args.smooth_window)
