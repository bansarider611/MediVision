import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]


def get_bool_env(name: str, default: bool = False) -> bool:

    value = os.getenv(
        name,
        str(default)
    ).strip().lower()

    if value not in {"true", "false"}:
        raise ValueError(
            f"{name} must be true or false"
        )

    return value == "true"


# Application environment

APP_ENV = os.getenv(
    "MEDIVISION_ENV",
    "development"
).strip().lower()

if APP_ENV not in {"development", "production"}:
    raise ValueError("Invalid MEDIVISION_ENV")

IS_PRODUCTION = APP_ENV == "production"


# Model checkpoint

MODEL_PATH = Path(
    os.getenv(
        "MEDIVISION_MODEL_PATH",
        str(
            BASE_DIR
            / "ml"
            / "checkpoints"
            / "best_model.pth"
        )
    )
).expanduser().resolve()


# Hugging Face model configuration

HF_MODEL_REPO = "bansarider611/medivision-densenet121"

HF_MODEL_FILENAME = "best_model.pth"

HF_MODEL_REVISION = (
    "a31f252c284680feedd8f5f714d6fe8ff6018223"
)

MODEL_SHA256 = (
    "e5c2220b58178cb4f17c86b271d4b890f"
    "a6251074c388713d5712c5eeba81565"
)

MODEL_DOWNLOAD_ENABLED = IS_PRODUCTION


# CORS configuration

DEFAULT_ORIGINS = (
    ""
    if IS_PRODUCTION
    else "http://localhost:5173,http://127.0.0.1:5173"
)

ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "MEDIVISION_ALLOWED_ORIGINS",
        DEFAULT_ORIGINS
    ).split(",")
    if origin.strip()
]

if "*" in ALLOWED_ORIGINS:
    raise ValueError(
        "Wildcard CORS origins are not allowed"
    )


# Persistent history

HISTORY_ENABLED = (
    not IS_PRODUCTION
    and get_bool_env(
        "MEDIVISION_ENABLE_HISTORY"
    )
)


# Persistent image storage

IMAGE_STORAGE_ENABLED = (
    HISTORY_ENABLED
    and get_bool_env(
        "MEDIVISION_ENABLE_IMAGE_STORAGE"
    )
)


# Public API safety configuration

SAFETY_ENABLED = IS_PRODUCTION

MAX_REQUEST_BODY_SIZE = 6 * 1024 * 1024

RATE_LIMIT_REQUESTS = 10

RATE_LIMIT_WINDOW_SECONDS = 60

MAX_CONCURRENT_REQUESTS = 2