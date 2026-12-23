
from io import BytesIO

import cv2
import numpy as np
from PIL import Image


QUALITY_VERSION = "1.0.0"

IMAGE_SIZE = (224, 224)

MIN_BLUR_SCORE = 80
MAX_BLUR_SCORE = 10000

MAX_FLAT_REGION_RATIO = 0.40
FLAT_BLOCK_STD_THRESHOLD = 2

MIN_EDGE_DENSITY = 0.02
MAX_EDGE_DENSITY = 0.25

CENTER_START = 32
CENTER_END = 192
CENTER_SIZE = 160
BLOCK_SIZE = 16

CANNY_LOWER_THRESHOLD = 50
CANNY_UPPER_THRESHOLD = 150


class ImageQualityError(Exception):
    """Raised when image quality cannot be evaluated."""


def calculate_quality_metrics(contents: bytes) -> dict:
    """Calculate quality metrics from uploaded image bytes."""

    if not isinstance(contents, bytes) or not contents:
        raise ImageQualityError("Invalid image contents")

    try:
        with Image.open(BytesIO(contents)) as img:
            gray = np.array(
                img.convert("L").resize(IMAGE_SIZE)
            )

        # 1. Sharpness measurement
        blur_score = cv2.Laplacian(
            gray, cv2.CV_64F
        ).var()

        # 2. Image contrast
        contrast = gray.std()

        # 3. Flat central regions
        center = gray[
            CENTER_START:CENTER_END,
            CENTER_START:CENTER_END
        ]

        flat_blocks = 0
        total_blocks = 0

        for y in range(0, CENTER_SIZE, BLOCK_SIZE):
            for x in range(0, CENTER_SIZE, BLOCK_SIZE):

                block = center[
                    y:y + BLOCK_SIZE,
                    x:x + BLOCK_SIZE
                ]

                total_blocks += 1

                if block.std() < FLAT_BLOCK_STD_THRESHOLD:
                    flat_blocks += 1

        flat_region_ratio = flat_blocks / total_blocks

        # 4. Edge density
        edges = cv2.Canny(
            gray,
            CANNY_LOWER_THRESHOLD,
            CANNY_UPPER_THRESHOLD
        )

        edge_density = (
            np.count_nonzero(edges) / edges.size
        )

        metrics = {
            "blur_score": float(blur_score),
            "contrast": float(contrast),
            "flat_region_ratio": float(flat_region_ratio),
            "edge_density": float(edge_density)
        }

        if not all(np.isfinite(v) for v in metrics.values()):
            raise ImageQualityError(
                "Non-finite quality metrics"
            )

        return metrics

    except ImageQualityError:
        raise

    except Exception as exc:
        raise ImageQualityError(
            "Unable to calculate image quality"
        ) from exc


def check_quality(metrics: dict) -> list[str]:
    """Apply the frozen quality screening rules."""

    reasons = []

    if metrics["blur_score"] < MIN_BLUR_SCORE:
        reasons.append("Low sharpness")

    if metrics["blur_score"] > MAX_BLUR_SCORE:
        reasons.append(
            "Excessive high-frequency detail"
        )

    if metrics["flat_region_ratio"] > MAX_FLAT_REGION_RATIO:
        reasons.append(
            "Large flat central region"
        )

    if metrics["edge_density"] < MIN_EDGE_DENSITY:
        reasons.append(
            "Insufficient structural detail"
        )

    if metrics["edge_density"] > MAX_EDGE_DENSITY:
        reasons.append("Excessive edge density")

    return reasons


def assess_image_quality(contents: bytes) -> dict:
    """Return the complete image quality assessment."""

    metrics = calculate_quality_metrics(contents)

    reasons = check_quality(metrics)

    return {
        "quality_version": QUALITY_VERSION,
        "quality_passed": len(reasons) == 0,
        "metrics": metrics,
        "rejection_reasons": reasons
    }
