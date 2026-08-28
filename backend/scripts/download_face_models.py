"""One-time setup script: downloads the two ONNX model files required for
face verification (YuNet detector + SFace recognizer) into app/ai/models/.

Idempotent — skips files that already exist. Run manually:

    python scripts/download_face_models.py
"""

import os
import urllib.request

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "ai", "models")

MODELS = {
    "face_detection_yunet_2023mar.onnx": (
        "https://github.com/opencv/opencv_zoo/raw/main/models/"
        "face_detection_yunet/face_detection_yunet_2023mar.onnx"
    ),
    "face_recognition_sface_2021dec.onnx": (
        "https://github.com/opencv/opencv_zoo/raw/main/models/"
        "face_recognition_sface/face_recognition_sface_2021dec.onnx"
    ),
}


def download(filename: str, url: str) -> None:
    dest = os.path.join(MODELS_DIR, filename)
    if os.path.exists(dest):
        print(f"skip (already exists): {filename}")
        return
    print(f"downloading {filename} ...")
    urllib.request.urlretrieve(url, dest)
    print(f"saved to {dest}")


def main() -> None:
    os.makedirs(MODELS_DIR, exist_ok=True)
    for filename, url in MODELS.items():
        download(filename, url)


if __name__ == "__main__":
    main()
