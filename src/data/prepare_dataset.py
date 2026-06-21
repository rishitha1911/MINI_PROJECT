import argparse
from pathlib import Path

import cv2


VALID_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}


def extract_frames(video_path: Path, class_output_dir: Path, sample_every_n_frames: int) -> int:
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        print(f"[WARN] Could not open video: {video_path}")
        return 0

    frame_idx = 0
    saved_count = 0

    while True:
        ret, frame = capture.read()
        if not ret:
            break

        if frame_idx % sample_every_n_frames == 0:
            out_name = f"{video_path.stem}_f{frame_idx:06d}.jpg"
            out_path = class_output_dir / out_name
            cv2.imwrite(str(out_path), frame)
            saved_count += 1

        frame_idx += 1

    capture.release()
    return saved_count


def build_dataset(input_dir: Path, output_dir: Path, sample_every_n_frames: int) -> None:
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    classes = [p for p in input_dir.iterdir() if p.is_dir()]
    if not classes:
        raise ValueError("No class directories found in input directory.")

    output_dir.mkdir(parents=True, exist_ok=True)

    total_saved = 0
    for class_dir in classes:
        class_name = class_dir.name
        class_output_dir = output_dir / class_name
        class_output_dir.mkdir(parents=True, exist_ok=True)

        video_files = [
            p for p in class_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in VALID_EXTENSIONS
        ]

        print(f"[INFO] Class '{class_name}' videos: {len(video_files)}")

        for video_file in video_files:
            saved = extract_frames(video_file, class_output_dir, sample_every_n_frames)
            total_saved += saved

        print(f"[INFO] Class '{class_name}' extracted frames: {len(list(class_output_dir.glob('*.jpg')))}")

    print(f"[DONE] Total extracted frames: {total_saved}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract frames from class-wise videos.")
    parser.add_argument("--input-dir", type=Path, required=True, help="Path to raw videos folder")
    parser.add_argument("--output-dir", type=Path, required=True, help="Path to processed frame folder")
    parser.add_argument("--sample-every-n-frames", type=int, default=4, help="Frame sampling rate")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    build_dataset(args.input_dir, args.output_dir, args.sample_every_n_frames)
