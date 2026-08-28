"""Encapsulates face detection/recognition. Route handlers and other services
must not import cv2 directly — this is the single seam through which the
face-verification model can be swapped later.

Uses OpenCV's YuNet (face detection) and SFace (face embedding/comparison),
loaded lazily and cached per model path, the same pattern as
app/ai/embedding_service.py uses for the sentence-transformers model.

This is a login security gate, not identity verification of the ProfileTrust
kind (see app/models/trust.py) — it only proves the live photo's face is
consistent with the one captured at registration for this account.
"""

import threading

from app.utils.errors import ValidationError

_model_lock = threading.Lock()
_detector_cache: dict[str, object] = {}
_recognizer_cache: dict[str, object] = {}

_TARGET_SIZE = (300, 300)


def _get_detector(model_path: str):
    if model_path not in _detector_cache:
        with _model_lock:
            if model_path not in _detector_cache:
                import cv2

                _detector_cache[model_path] = cv2.FaceDetectorYN.create(
                    model_path, "", _TARGET_SIZE, 0.9, 0.3, 5000
                )
    return _detector_cache[model_path]


def _get_recognizer(model_path: str):
    if model_path not in _recognizer_cache:
        with _model_lock:
            if model_path not in _recognizer_cache:
                import cv2

                _recognizer_cache[model_path] = cv2.FaceRecognizerSF.create(model_path, "")
    return _recognizer_cache[model_path]


class FaceService:
    def __init__(self, detector_model_path: str, recognizer_model_path: str):
        self._detector_model_path = detector_model_path
        self._recognizer_model_path = recognizer_model_path

    def process_upload(self, image_bytes: bytes) -> list[float]:
        """Decode -> detect -> require exactly one face -> align -> embed."""
        import cv2
        import numpy as np

        buffer = np.frombuffer(image_bytes, dtype=np.uint8)
        image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
        if image is None:
            raise ValidationError("Could not read the uploaded image.")

        detector = _get_detector(self._detector_model_path)
        detector.setInputSize((image.shape[1], image.shape[0]))
        _, faces = detector.detect(image)

        if faces is None or len(faces) == 0:
            raise ValidationError("No face detected in the photo. Please try again.")
        if len(faces) > 1:
            raise ValidationError(
                "Multiple faces detected in the photo. Please make sure only your "
                "face is visible."
            )

        recognizer = _get_recognizer(self._recognizer_model_path)
        aligned_face = recognizer.alignCrop(image, faces[0])
        feature = recognizer.feature(aligned_face)
        return feature.flatten().tolist()

    def matches(self, embedding_a: list[float], embedding_b: list[float], threshold: float) -> bool:
        """Uses SFace's own cosine-similarity match score — the documented
        threshold is calibrated specifically against this comparison method,
        not a hand-rolled cosine calculation."""
        import cv2
        import numpy as np

        recognizer = _get_recognizer(self._recognizer_model_path)
        vec_a = np.array(embedding_a, dtype=np.float32).reshape(1, -1)
        vec_b = np.array(embedding_b, dtype=np.float32).reshape(1, -1)
        similarity = recognizer.match(vec_a, vec_b, cv2.FaceRecognizerSF_FR_COSINE)
        return similarity >= threshold
