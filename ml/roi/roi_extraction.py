
import csv
from pathlib import Path

import cv2
import numpy as np
import matplotlib.pyplot as plt

from explore_images import select_images

from foreground_detection import (
    detect_background,
    create_foreground_mask,
    apply_foreground_mask
)


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    BASE_DIR / "ml" / "roi"
    / "test_outputs" / "roi_extraction"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

THRESHOLD = 20

PADDING_RATIO = 0.05

MIN_WIDTH_RATIO = 0.80

MIN_BACKGROUND_COLUMN_RATIO = 0.95


# ==================================================
# EXTRACT CONSERVATIVE ROI
# ==================================================

def extract_roi(image):

    if (
        image.ndim != 2
        or image.dtype != np.uint8
        or image.size == 0
    ):
        raise ValueError(
            "Expected a nonempty uint8 grayscale image"
        )

    height, width = image.shape

    background_mask = detect_background(
        image,
        threshold=THRESHOLD
    )

    foreground_mask = create_foreground_mask(
        background_mask
    )

    # Calculate background coverage for each column
    background_ratio = np.mean(
        background_mask > 0,
        axis=0
    )

    # Columns that are almost entirely background
    background_columns = (
        background_ratio >=
        MIN_BACKGROUND_COLUMN_RATIO
    )

    # Trim only consecutive background columns
    # from the left and right edges
    left = 0
    right = width

    while (
        left < width
        and background_columns[left]
    ):
        left += 1

    while (
        right > left
        and background_columns[right - 1]
    ):
        right -= 1

    # Add a safety margin
    padding = max(
        1,
        int(width * PADDING_RATIO)
    )

    left = max(0, left - padding)
    right = min(width, right + padding)

    fallback = False

    # Reject excessive cropping
    if (
        right <= left
        or (right - left) / width < MIN_WIDTH_RATIO
    ):
        left = 0
        right = width
        fallback = True

    # Preserve the complete vertical dimension
    top = 0
    bottom = height

    # Keep original pixel intensities inside ROI
    cropped = image[
        top:bottom,
        left:right
    ].copy()

    masked = apply_foreground_mask(
        image,
        foreground_mask
    )

    masked_cropped = masked[
        top:bottom,
        left:right
    ].copy()

    bbox = (
        left,
        top,
        right,
        bottom
    )

    return {
        "original": image,
        "foreground_mask": foreground_mask,
        "masked": masked,
        "cropped": cropped,
        "masked_cropped": masked_cropped,
        "bbox": bbox,
        "fallback": fallback
    }


# ==================================================
# DRAW ROI BOUNDING BOX
# ==================================================

def draw_bbox(image, bbox):

    rgb_image = cv2.cvtColor(
        image,
        cv2.COLOR_GRAY2RGB
    )

    left, top, right, bottom = bbox

    thickness = max(
        2,
        int(min(image.shape) * 0.004)
    )

    cv2.rectangle(
        rgb_image,
        (left, top),
        (right - 1, bottom - 1),
        (0, 255, 0),
        thickness
    )

    return rgb_image


# ==================================================
# CALCULATE STATISTICS
# ==================================================

def calculate_statistics(result):

    original = result["original"]
    cropped = result["cropped"]

    height, width = original.shape

    cropped_height, cropped_width = cropped.shape

    left, top, right, bottom = result["bbox"]

    retained = (
        cropped.size / original.size
    ) * 100

    return {
        "original_width": width,
        "original_height": height,
        "cropped_width": cropped_width,
        "cropped_height": cropped_height,
        "left": left,
        "top": top,
        "right": right,
        "bottom": bottom,
        "retained_percentage": round(
            retained, 3
        ),
        "cropped_percentage": round(
            100 - retained, 3
        ),
        "fallback": result["fallback"]
    }


# ==================================================
# CREATE COMPARISON GALLERY
# ==================================================

def create_gallery(samples, class_name):

    fig, axes = plt.subplots(
        len(samples),
        5,
        figsize=(19, len(samples) * 2.8),
        squeeze=False
    )

    results = []

    for row, (_, image_path) in enumerate(
        samples
    ):

        image = cv2.imread(
            str(image_path),
            cv2.IMREAD_GRAYSCALE
        )

        if image is None:
            raise ValueError(
                f"Unable to read {image_path}"
            )

        result = extract_roi(image)

        stats = calculate_statistics(result)

        results.append({
            "filename": image_path.name,
            "class": class_name,
            **stats
        })

        bbox_image = draw_bbox(
            image,
            result["bbox"]
        )

        panels = [
            (
                image,
                f"Original\n{image_path.name}"
            ),
            (
                result["foreground_mask"],
                "Foreground mask"
            ),
            (
                bbox_image,
                "ROI bounding box"
            ),
            (
                result["cropped"],
                f"Crop only\n"
                f"Removed: "
                f"{stats['cropped_percentage']:.2f}%"
            ),
            (
                result["masked_cropped"],
                "Mask + crop"
            )
        ]

        for col, (panel, title) in enumerate(
            panels
        ):

            if panel.ndim == 2:

                axes[row, col].imshow(
                    panel,
                    cmap="gray",
                    vmin=0,
                    vmax=255
                )

            else:

                axes[row, col].imshow(panel)

            axes[row, col].set_title(
                title,
                fontsize=9
            )

            axes[row, col].axis("off")

        print(
            f"{class_name:10s} | "
            f"{image_path.name} | "
            f"{stats['original_width']}x"
            f"{stats['original_height']} -> "
            f"{stats['cropped_width']}x"
            f"{stats['cropped_height']} | "
            f"Cropped: "
            f"{stats['cropped_percentage']:.2f}% | "
            f"Fallback: {stats['fallback']}"
        )

    fig.suptitle(
        f"MediVision - ROI Extraction - {class_name}",
        fontsize=20
    )

    plt.tight_layout(
        rect=[0, 0, 1, 0.97]
    )

    output_path = (
        OUTPUT_DIR
        / f"roi_comparison_{class_name.lower()}.png"
    )

    plt.savefig(
        output_path,
        dpi=120,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"\nGallery saved: {output_path}")

    return results


# ==================================================
# SAVE REPORT
# ==================================================

def save_report(results):

    output_path = (
        OUTPUT_DIR / "roi_statistics.csv"
    )

    with open(
        output_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nReport saved: {output_path}")


# ==================================================
# MAIN
# ==================================================

def main():

    print("=" * 70)
    print("MEDIVISION - ANATOMICAL ROI EXTRACTION")
    print("=" * 70)

    samples = select_images()

    all_results = []

    for class_name in ["NORMAL", "PNEUMONIA"]:

        selected = [
            sample for sample in samples
            if sample[0] == class_name
        ]

        print(f"\nProcessing {class_name}")

        results = create_gallery(
            selected,
            class_name
        )

        all_results.extend(results)

    save_report(all_results)

    print("\n" + "=" * 70)
    print("ROI EXTRACTION SUMMARY")
    print("=" * 70)

    print(f"Images tested: {len(all_results)}")

    print(
        "Average cropped: "
        f"{np.mean([r['cropped_percentage'] for r in all_results]):.3f}%"
    )

    print(
        "Average retained: "
        f"{np.mean([r['retained_percentage'] for r in all_results]):.3f}%"
    )

    print(
        "Images with cropping: "
        f"{sum(r['cropped_percentage'] > 0 for r in all_results)}"
    )

    print(
        "Fallback count: "
        f"{sum(r['fallback'] for r in all_results)}"
    )

    print("\nROI extraction completed successfully.")


if __name__ == "__main__":
    main()
