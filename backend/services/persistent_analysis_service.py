
import base64
import logging

from uuid import uuid4
from threading import Lock

from database import SessionLocal

from schemas import AnalysisResponse

from services.database_service import (
    save_analysis,
    find_duplicate_analysis,
)

from services.storage_service import (
    calculate_image_hash,
    sanitize_filename,
    save_analysis_images,
    delete_analysis_images,
    get_image_path,
    read_image,
    StorageError,
)

from services.gradcam_service import generate_gradcam


logger = logging.getLogger(__name__)


# Serialize persistent analysis operations
# for our single-process local MVP.

analysis_lock = Lock()


# ==============================
# Encode Image Bytes
# ==============================

def encode_base64(
    contents: bytes | None
) -> str | None:

    if contents is None:
        return None

    return base64.b64encode(
        contents
    ).decode("ascii")


# ==============================
# Build Fresh Analysis Response
# ==============================

def build_analysis_response(
    result: dict,
    processing_time_ms: float,
) -> AnalysisResponse:

    return AnalysisResponse(

        prediction=result["prediction"],

        confidence=result["confidence"],

        probabilities=result["probabilities"],

        processing_time_ms=round(
            processing_time_ms,
            2
        ),

        gradcam={

            "target_class":
                result["target_class"],

            "heatmap_available":
                result["heatmap_available"],

            "heatmap_base64":
                encode_base64(result["heatmap_png"]),

            "overlay_base64":
                encode_base64(result["overlay_png"]),

            "width": result["width"],

            "height": result["height"],

            "alpha": result["alpha"],

            "image_format": "PNG",
        }
    )


# ==============================
# Restore Existing Analysis
# ==============================

def restore_saved_analysis(
    record
) -> AnalysisResponse:

    if not record.storage_key:

        raise StorageError(
            "Stored analysis images are unavailable"
        )

    if record.gradcam_alpha is None:

        raise StorageError(
            "Stored Grad-CAM settings are unavailable"
        )

    # Verify original image and thumbnail exist.

    get_image_path(
        record.storage_key,
        "original",
        record.original_format
    )

    get_image_path(
        record.storage_key,
        "thumbnail"
    )

    # Restore the saved Grad-CAM images.

    overlay_bytes = read_image(
        record.storage_key,
        "overlay"
    )

    heatmap_bytes = None

    if record.heatmap_available:

        heatmap_bytes = read_image(
            record.storage_key,
            "heatmap"
        )

    return AnalysisResponse(

        analysis_id=record.id,

        prediction=record.prediction,

        confidence=record.confidence,

        probabilities={

            "NORMAL":
                record.normal_probability,

            "PNEUMONIA":
                record.pneumonia_probability,
        },

        processing_time_ms=
            record.processing_time_ms,

        gradcam={

            "target_class":
                record.prediction,

            "heatmap_available":
                record.heatmap_available,

            "heatmap_base64":
                encode_base64(heatmap_bytes),

            "overlay_base64":
                encode_base64(overlay_bytes),

            "width":
                record.image_width,

            "height":
                record.image_height,

            "alpha":
                record.gradcam_alpha,

            "image_format": "PNG",
        }
    )


# ==============================
# Persistent Analysis Workflow
# ==============================

def analyze_and_store(
    model,
    contents: bytes,
    filename: str | None,
    model_version: str,
) -> AnalysisResponse:

    import time

    image_hash = calculate_image_hash(contents)

    with analysis_lock:

        # 1. Search for an existing result.

        with SessionLocal() as db:

            existing = find_duplicate_analysis(
                db,
                image_hash,
                model_version
            )

            if existing is not None:

                logger.info(
                    "Duplicate image detected"
                )

                response = restore_saved_analysis(
                    existing
                )

                logger.info(
                    "Existing analysis reused successfully"
                )

                return response

        # 2. Generate a new AI analysis.

        start_time = time.perf_counter()

        result = generate_gradcam(
            model,
            contents
        )

        processing_time = (
            time.perf_counter() - start_time
        ) * 1000

        response = build_analysis_response(
            result,
            processing_time
        )

        # 3. Generate a unique storage identifier.

        analysis_id = str(uuid4())

        # 4. Save all image files.

        storage_result = save_analysis_images(

            storage_key=analysis_id,

            original_bytes=contents,

            heatmap_bytes=result["heatmap_png"],

            overlay_bytes=result["overlay_png"],
        )

        # 5. Save database metadata.

        try:

            with SessionLocal() as db:

                record = save_analysis(

                    db,

                    response,

                    analysis_id=analysis_id,

                    image_hash=image_hash,

                    file_name=sanitize_filename(
                        filename
                    ),

                    model_version=model_version,

                    storage_key=storage_result[
                        "storage_key"
                    ],

                    original_format=storage_result[
                        "original_format"
                    ],

                    gradcam_alpha=result["alpha"],
                )

                response.analysis_id = record.id

        except Exception:

            # Remove newly created files if
            # database persistence fails.

            try:

                delete_analysis_images(
                    analysis_id
                )

            except Exception:

                logger.exception(
                    "Failed to clean up analysis files"
                )

            raise

        logger.info(
            "Complete analysis saved successfully"
        )

        return response
