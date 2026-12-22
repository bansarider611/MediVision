
import hashlib
import logging
import shutil

from io import BytesIO
from pathlib import Path
from uuid import UUID, uuid4

from PIL import Image, ImageOps


logger = logging.getLogger(__name__)


# ==============================
# Storage Configuration
# ==============================

BASE_DIR = Path(__file__).resolve().parents[1]

STORAGE_DIR = BASE_DIR / "storage" / "analyses"

THUMBNAIL_SIZE = (320, 320)

SUPPORTED_FORMATS = {
    "JPEG": "jpeg",
    "PNG": "png",
}


class StorageError(Exception):
    pass


# ==============================
# Generate SHA-256 Image Hash
# ==============================

def calculate_image_hash(contents: bytes) -> str:

    if not isinstance(contents, bytes) or not contents:
        raise StorageError("Image contents are empty")

    return hashlib.sha256(contents).hexdigest()


# ==============================
# Validate Storage Identifier
# ==============================

def validate_storage_key(storage_key: str) -> str:

    try:
        return str(UUID(storage_key))

    except (ValueError, TypeError, AttributeError):
        raise StorageError("Invalid storage key") from None


# ==============================
# Get Analysis Directory
# ==============================

def get_analysis_directory(storage_key: str) -> Path:

    safe_key = validate_storage_key(storage_key)

    root = STORAGE_DIR.resolve()

    directory = (root / safe_key).resolve()

    if directory.parent != root:
        raise StorageError("Invalid storage directory")

    return directory


# ==============================
# Sanitize Original Filename
# ==============================

def sanitize_filename(filename: str | None) -> str:

    if not filename:
        return "uploaded-image"

    filename = filename.replace("\\", "/")

    filename = filename.rsplit("/", 1)[-1]

    filename = "".join(
        char for char in filename
        if char.isprintable()
    ).strip()

    return filename[:255] or "uploaded-image"


# ==============================
# Create Image Thumbnail
# ==============================

def create_thumbnail(contents: bytes) -> bytes:

    with Image.open(BytesIO(contents)) as image:

        image = ImageOps.exif_transpose(image)

        image = image.convert("RGB")

        image.thumbnail(
            THUMBNAIL_SIZE,
            Image.Resampling.LANCZOS
        )

        output = BytesIO()

        image.save(
            output,
            format="PNG",
            optimize=True
        )

        return output.getvalue()


# ==============================
# Save Complete Analysis Images
# ==============================

def save_analysis_images(
    storage_key: str,
    original_bytes: bytes,
    heatmap_bytes: bytes | None,
    overlay_bytes: bytes,
) -> dict:

    directory = get_analysis_directory(storage_key)

    if directory.exists():
        raise StorageError("Analysis storage already exists")

    temporary_directory = None

    try:

        # Identify the actual image format.

        with Image.open(BytesIO(original_bytes)) as image:

            original_format = image.format

            if original_format not in SUPPORTED_FORMATS:
                raise StorageError("Unsupported image format")

            extension = SUPPORTED_FORMATS[original_format]

        # Generate a thumbnail.

        thumbnail_bytes = create_thumbnail(original_bytes)

        if not overlay_bytes:
            raise StorageError("Grad-CAM overlay is missing")

        # Prepare private storage.

        STORAGE_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        temporary_directory = STORAGE_DIR / f".tmp-{uuid4()}"

        temporary_directory.mkdir()

        # Save original image.

        original_path = (
            temporary_directory / f"original.{extension}"
        )

        original_path.write_bytes(original_bytes)

        # Save thumbnail.

        (temporary_directory / "thumbnail.png").write_bytes(
            thumbnail_bytes
        )

        # Save Grad-CAM heatmap if available.

        if heatmap_bytes is not None:

            (temporary_directory / "heatmap.png").write_bytes(
                heatmap_bytes
            )

        # Save Grad-CAM overlay.

        (temporary_directory / "overlay.png").write_bytes(
            overlay_bytes
        )

        # Publish the completed directory.

        temporary_directory.rename(directory)

        return {
            "storage_key": validate_storage_key(storage_key),
            "original_format": original_format,
            "heatmap_available": heatmap_bytes is not None,
        }

    except Exception as error:

        if (
            temporary_directory is not None
            and temporary_directory.exists()
        ):
            shutil.rmtree(
                temporary_directory,
                ignore_errors=True
            )

        logger.exception("Failed to save analysis images")

        raise StorageError(
            "Unable to save analysis images"
        ) from error


# ==============================
# Retrieve Stored Image Path
# ==============================

def get_image_path(
    storage_key: str,
    image_type: str,
    original_format: str | None = None,
) -> Path:

    directory = get_analysis_directory(storage_key)

    if image_type == "original":

        if original_format not in SUPPORTED_FORMATS:
            raise StorageError("Invalid original image format")

        extension = SUPPORTED_FORMATS[original_format]

        filename = f"original.{extension}"

    elif image_type in {
        "thumbnail",
        "heatmap",
        "overlay",
    }:

        filename = f"{image_type}.png"

    else:

        raise StorageError("Unsupported image type")

    path = (directory / filename).resolve()

    if path.parent != directory:
        raise StorageError("Invalid image path")

    if not path.is_file():
        raise FileNotFoundError("Stored image not found")

    return path


# ==============================
# Read Stored Image
# ==============================

def read_image(
    storage_key: str,
    image_type: str,
    original_format: str | None = None,
) -> bytes:

    path = get_image_path(
        storage_key,
        image_type,
        original_format
    )

    return path.read_bytes()


# ==============================
# Delete Stored Analysis Images
# ==============================

def delete_analysis_images(storage_key: str) -> bool:

    directory = get_analysis_directory(storage_key)

    if not directory.exists():
        return False

    try:

        shutil.rmtree(directory)

        return True

    except OSError as error:

        logger.exception("Failed to delete analysis images")

        raise StorageError(
            "Unable to delete analysis images"
        ) from error
