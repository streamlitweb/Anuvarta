import os
from datetime import timedelta

basedir = os.path.abspath(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
)


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-jwt-secret-key")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(basedir, 'data', 'app.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    TURSO_AUTH_TOKEN = os.environ.get("TURSO_AUTH_TOKEN", "")
    if TURSO_AUTH_TOKEN:
        SQLALCHEMY_ENGINE_OPTIONS = {
            "connect_args": {"auth_token": TURSO_AUTH_TOKEN},
            "pool_pre_ping": True,
            "pool_recycle": 280,
        }

    GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
    GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

    CHROMA_PERSIST_DIRECTORY = os.environ.get(
        "CHROMA_PERSIST_DIRECTORY", os.path.join(basedir, "data", "chroma")
    )
    EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")

    CLOUDINARY_URL = os.environ.get("CLOUDINARY_URL", "")

    # Matching weights (must sum to 1.0) — documented in README
    MATCH_WEIGHT_A_TO_B = float(os.environ.get("MATCH_WEIGHT_A_TO_B", 0.45))
    MATCH_WEIGHT_B_TO_A = float(os.environ.get("MATCH_WEIGHT_B_TO_A", 0.45))
    MATCH_WEIGHT_SHARED_INTERESTS = float(os.environ.get("MATCH_WEIGHT_SHARED_INTERESTS", 0.10))

    TOP_MATCHES_COUNT = int(os.environ.get("TOP_MATCHES_COUNT", 5))
    CANDIDATE_POOL_SIZE = int(os.environ.get("CANDIDATE_POOL_SIZE", 50))

    # Face verification (login security gate — separate from ProfileTrust,
    # which is NOT identity verification; see app/models/trust.py).
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", os.path.join(basedir, "data", "uploads"))
    MAX_PHOTO_SIZE_BYTES = int(os.environ.get("MAX_PHOTO_SIZE_BYTES", 5 * 1024 * 1024))
    FACE_DETECTOR_MODEL_PATH = os.environ.get(
        "FACE_DETECTOR_MODEL_PATH",
        os.path.join(basedir, "backend", "app", "ai", "models", "face_detection_yunet_2023mar.onnx"),
    )
    FACE_RECOGNIZER_MODEL_PATH = os.environ.get(
        "FACE_RECOGNIZER_MODEL_PATH",
        os.path.join(basedir, "backend", "app", "ai", "models", "face_recognition_sface_2021dec.onnx"),
    )
    # SFace's documented cosine-similarity match threshold (OpenCV Zoo sample
    # code). Needs empirical tuning against real faces before production use.
    FACE_MATCH_THRESHOLD = float(os.environ.get("FACE_MATCH_THRESHOLD", 0.363))


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    CHROMA_PERSIST_DIRECTORY = os.path.join(basedir, "data", "chroma_test")
    UPLOAD_FOLDER = os.path.join(basedir, "data", "uploads_test")
