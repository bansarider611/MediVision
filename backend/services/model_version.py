
import hashlib

from services.model_loader import MODEL_PATH


# Increase this version whenever preprocessing,
# Grad-CAM settings or inference logic changes.

PIPELINE_VERSION = "v1"


def get_model_version() -> str:

    if not MODEL_PATH.is_file():

        raise FileNotFoundError(
            "Model checkpoint not found"
        )

    digest = hashlib.sha256()

    with MODEL_PATH.open("rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):

            digest.update(chunk)

    checkpoint_hash = digest.hexdigest()

    return (
        f"densenet121-{PIPELINE_VERSION}-"
        f"{checkpoint_hash}"
    )
