import os
import hashlib
import logging
import shutil
import tempfile

from pathlib import Path

from huggingface_hub import hf_hub_download

from config import (
    MODEL_PATH,
    MODEL_SHA256,
    MODEL_DOWNLOAD_ENABLED,
    HF_MODEL_REPO,
    HF_MODEL_FILENAME,
    HF_MODEL_REVISION,
)


logger = logging.getLogger(__name__)


class ModelDownloadError(RuntimeError):
    pass


# Calculate checkpoint SHA256

def calculate_sha256(file_path: Path) -> str:

    digest = hashlib.sha256()

    with file_path.open("rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):

            digest.update(chunk)

    return digest.hexdigest()


# Verify checkpoint integrity

def verify_checkpoint(file_path: Path) -> bool:

    if not file_path.is_file():
        return False

    actual_hash = calculate_sha256(file_path)

    return actual_hash.lower() == MODEL_SHA256.lower()


# Download checkpoint securely

def download_checkpoint() -> Path:

    token = os.getenv("HF_TOKEN", "").strip()

    if not token:

        raise ModelDownloadError(
            "HF_TOKEN is required to download "
            "the private model checkpoint"
        )

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    logger.info(
        "Downloading MediVision checkpoint "
        "from Hugging Face"
    )

    temporary_path = None

    try:

        downloaded_path = Path(
            hf_hub_download(
                repo_id=HF_MODEL_REPO,
                filename=HF_MODEL_FILENAME,
                revision=HF_MODEL_REVISION,
                repo_type="model",
                token=token,
            )
        )

        # Verify downloaded checkpoint.

        if not verify_checkpoint(downloaded_path):

            raise ModelDownloadError(
                "Downloaded checkpoint SHA256 mismatch"
            )

        # Copy to a temporary file before replacing
        # the final checkpoint.

        with tempfile.NamedTemporaryFile(
            dir=MODEL_PATH.parent,
            prefix=".medivision-",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:

            temporary_path = Path(
                temporary_file.name
            )

        shutil.copyfile(
            downloaded_path,
            temporary_path
        )

        # Verify the copied file as well.

        if not verify_checkpoint(temporary_path):

            raise ModelDownloadError(
                "Copied checkpoint SHA256 mismatch"
            )

        # Atomically install verified checkpoint.

        os.replace(
            temporary_path,
            MODEL_PATH
        )

        logger.info(
            "Model checkpoint downloaded successfully"
        )

        logger.info(
            "Checkpoint SHA256 verification passed"
        )

        return MODEL_PATH

    except ModelDownloadError:

        raise

    except Exception as error:

        logger.error(
            "Checkpoint download failed: %s",
            type(error).__name__
        )

        raise ModelDownloadError(
            "Unable to download model checkpoint"
        ) from None

    finally:

        if temporary_path is not None:

            temporary_path.unlink(
                missing_ok=True
            )


# Ensure checkpoint is available and verified

def ensure_model_checkpoint() -> Path:

    if MODEL_PATH.is_file():

        logger.info(
            "Existing model checkpoint found"
        )

        if not verify_checkpoint(MODEL_PATH):

            raise ModelDownloadError(
                "Existing checkpoint SHA256 mismatch"
            )

        logger.info(
            "Checkpoint SHA256 verification passed"
        )

        return MODEL_PATH

    if not MODEL_DOWNLOAD_ENABLED:

        raise FileNotFoundError(
            f"Model checkpoint not found: {MODEL_PATH}"
        )

    return download_checkpoint()