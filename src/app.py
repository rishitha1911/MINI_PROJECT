from pathlib import Path
import tempfile

import pandas as pd
import streamlit as st

try:
    from src.config import InferenceConfig
except ModuleNotFoundError:
    # Supports running as `streamlit run src/app.py` when script dir is on sys.path.
    from config import InferenceConfig


st.set_page_config(page_title="Bike Crash Detection", page_icon="🚲", layout="wide")
st.title("Bike Crash Detection Demo")
st.write("Upload a video and run crash detection using your trained model.")

model_path_input = st.text_input("Model path", value="models/bike_crash_model.keras")
threshold = st.slider("Crash threshold", min_value=0.1, max_value=0.99, value=InferenceConfig.positive_threshold, step=0.01)
smooth_window = st.slider("Smoothing window", min_value=1, max_value=21, value=InferenceConfig.smooth_window, step=2)
video_file = st.file_uploader("Upload video", type=["mp4", "avi", "mov", "mkv"])

if st.button("Run Detection"):
    model_path = Path(model_path_input)
    if not model_path.exists():
        st.error(f"Model not found: {model_path}")
        st.stop()

    try:
        import tensorflow as tf

        tf.keras.models.load_model(model_path)
    except Exception as exc:
        st.error(f"TensorFlow/model load error: {exc}")
        st.stop()

    try:
        from src.inference.detect_crash import run_inference
    except ModuleNotFoundError:
        try:
            from inference.detect_crash import run_inference
        except Exception as exc:
            st.error(f"Inference module import error: {exc}")
            st.stop()
    except Exception as exc:
        st.error(f"Inference module import error: {exc}")
        st.stop()

    if video_file is None:
        st.error("Please upload a video file.")
        st.stop()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as temp_video:
        temp_video.write(video_file.read())
        temp_video_path = Path(temp_video.name)

    output_csv = Path("reports") / f"pred_{temp_video_path.stem}.csv"

    with st.spinner("Running inference..."):
        run_inference(
            video_path=temp_video_path,
            model_path=model_path,
            output_csv=output_csv,
            threshold=threshold,
            smooth_window=smooth_window,
        )

    df = pd.read_csv(output_csv)
    st.success("Inference complete")
    st.write(f"Output saved at: {output_csv}")

    crash_frames = df[df["prediction"] == "crash"]
    st.metric("Crash-labeled frames", int(len(crash_frames)))
    st.line_chart(df[["score", "smoothed_score"]])
    st.dataframe(df.head(200), use_container_width=True)
