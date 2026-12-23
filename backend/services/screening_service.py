
from services.detector_service import detect_chest_xray
from services.image_quality import assess_image_quality


SCREENING_VERSION = "1.0.0"


def screen_image(detector, contents: bytes) -> dict:
    """
    Screen a validated image before disease classification.

    Stage 1: Chest X-ray detection.
    Stage 2: Image quality screening.

    Stop immediately if either stage fails.
    """

    # Stage 1: Chest X-ray detection
    detection = detect_chest_xray(
        detector,
        contents
    )

    if not detection["accepted"]:

        return {
            "screening_version": SCREENING_VERSION,
            "accepted": False,
            "status": "UNSUPPORTED_IMAGE",
            "message": (
                "Please upload a supported frontal "
                "chest X-ray image."
            ),
            "detector": detection,
            "quality": None,
            "rejection_reasons": [
                "Unsupported image type"
            ]
        }

    # Stage 2: Image quality screening
    quality = assess_image_quality(contents)

    if not quality["quality_passed"]:

        return {
            "screening_version": SCREENING_VERSION,
            "accepted": False,
            "status": "LOW_IMAGE_QUALITY",
            "message": (
                "The image did not pass quality screening. "
                "Please upload a clearer, complete chest X-ray."
            ),
            "detector": detection,
            "quality": quality,
            "rejection_reasons": quality[
                "rejection_reasons"
            ]
        }

    # Both screening stages passed
    return {
        "screening_version": SCREENING_VERSION,
        "accepted": True,
        "status": "ACCEPTED",
        "message": "Image screening passed.",
        "detector": detection,
        "quality": quality,
        "rejection_reasons": []
    }
