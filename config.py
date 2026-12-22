"""Configuration settings for FreshVision AI."""

import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _load_dotenv(env_path: Path) -> None:
    """Load simple KEY=VALUE pairs from a local .env file without extra packages."""
    if not env_path.is_file():
        return
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
    except OSError:
        pass


_load_dotenv(BASE_DIR / ".env")


class Config:
    """Default Flask configuration."""

    # Set SECRET_KEY in environment or .env for persistent sessions across restarts.
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

    # SQLite database stored inside the instance directory.
    INSTANCE_DIR = BASE_DIR / "instance"
    DATABASE_PATH = Path(
        os.environ.get("DATABASE_PATH") or (INSTANCE_DIR / "freshvision.db")
    )

    # Uploaded images directory (served through an authenticated Flask route).
    UPLOAD_FOLDER = Path(
        os.environ.get("UPLOAD_FOLDER") or (BASE_DIR / "static" / "uploads")
    )

    # Strict image upload constraints.
    ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
    ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    MIN_IMAGE_DIMENSION = 80  # pixels (required for reliable AI classification)
    MAX_IMAGE_DIMENSION = 8000  # pixels

    # Image quality thresholds (OpenCV Laplacian variance + grayscale exposure).
    BLUR_LAPLACIAN_THRESHOLD = float(os.environ.get("BLUR_LAPLACIAN_THRESHOLD", "35.0"))
    MIN_BRIGHTNESS_MEAN = 12.0
    MAX_BRIGHTNESS_MEAN = 246.0
    MIN_CONTRAST_STD = 8.0

    # AI Vision Model configuration (OpenAI CLIP via Hugging Face Transformers).
    CLIP_MODEL_NAME = os.environ.get("FRESHVISION_CLIP_MODEL", "openai/clip-vit-base-patch32")
    MIN_PRODUCE_PROBABILITY = float(os.environ.get("MIN_PRODUCE_PROBABILITY", "0.52"))
    CERTAIN_PRODUCE_PROBABILITY = float(os.environ.get("CERTAIN_PRODUCE_PROBABILITY", "0.62"))
    MIN_FOOD_ID_CONFIDENCE = float(os.environ.get("MIN_FOOD_ID_CONFIDENCE", "0.18"))
    MIN_FRESHNESS_CONFIDENCE = float(os.environ.get("MIN_FRESHNESS_CONFIDENCE", "0.40"))

    # Session cookie security settings.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("HTTPS_ONLY", "false").lower() in ("1", "true", "yes")

    # Optional default admin credentials (override via .env or environment variables).
    ADMIN_NAME = os.environ.get("FRESHVISION_ADMIN_NAME", "FreshVision Admin")
    ADMIN_EMAIL = os.environ.get("FRESHVISION_ADMIN_EMAIL", "admin@freshvision.local")
    ADMIN_PASSWORD = os.environ.get("FRESHVISION_ADMIN_PASSWORD", "Admin@12345")

    # Pagination defaults.
    HISTORY_PER_PAGE = 12
    ADMIN_SCANS_LIMIT = 50
