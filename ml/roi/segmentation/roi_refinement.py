
import csv
import sys
from pathlib import Path

import cv2
import numpy as np
import matplotlib.pyplot as plt

ROI_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROI_DIR))

from explore_images import select_images

from anatomical_segmentation import (
    generate_masks,
    combine_masks,
    extract_chest_roi,
    draw_bbox
)

from test_segmentation_model import (
    load_segmentation_model
)


OUTPUT_DIR = (
    ROI_DIR / "test_outputs" / "refinement"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PADDING_VALUES = [0.10, 0.15, 0.20]

MIN_RETENTION = {
    "Left Lung": 0.995,
    "Right Lung": 0.995,
    "Heart": 0.99,
    "Facies Diaphragmatica": 0.95
}

MIN_IMAGE_RETENTION = 0.50


# ==========================================
# MEASURE ANATOMICAL RETENTION
# ==========================================

def measure_retention(mask, bbox):

    left, top, right, bottom = bbox

    total_pixels = np.count_nonzero(mask)

    if total_pixels == 0:
        return 0.0

    retained_pixels = np.count_nonzero(
        mask[top:bottom, left:right]
    )

    return retained_pixels / total_pixels


# ==========================================
# CHECK ROI SAFETY
# ==========================================

def check_roi(image, masks, bbox):

    left, top, right, bottom = bbox

    height, width = image.shape

    image_retention = (
        (right - left) * (bottom - top)
    ) / (height * width)

    retention = {
        name: measure_retention(mask, bbox)
        for name, mask in masks.items()
    }

    reasons = []

    if image_retention < MIN_IMAGE_RETENTION:
        reasons.append("Excessive cropping")

    for name in ["Left Lung", "Right Lung"]:

        if np.mean(masks[name] > 0) < 0.02:
            reasons.append(f"Small {name} mask")

    for name, minimum in MIN_RETENTION.items():

        if retention[name] < minimum:
            reasons.append(
                f"Insufficient {name} retention"
            )

    return len(reasons) == 0, retention, reasons


# ==========================================
# LUNG-GUIDED ROI V2
# ==========================================

def extract_roi_v2(image, masks, padding):

    height, width = image.shape

    full_bbox = (0, 0, width, height)

    lung_mask = cv2.bitwise_or(
        masks["Left Lung"],
        masks["Right Lung"]
    )

    points = cv2.findNonZero(lung_mask)

    if points is None:

        return full_bbox, True, [
            "Empty lung mask"
        ]

    x, y, w, h = cv2.boundingRect(points)

    pad_x = int(w * padding)
    pad_y = int(h * padding)

    bbox = (
        max(0, x - pad_x),
        max(0, y - pad_y),
        min(width, x + w + pad_x),
        min(height, y + h + pad_y)
    )

    safe, _, reasons = check_roi(
        image, masks, bbox
    )

    if not safe:
        return full_bbox, True, reasons

    return bbox, False, []


# ==========================================
# RECORD EXPERIMENT RESULTS
# ==========================================

def evaluate_roi(
    image,
    masks,
    bbox,
    filename,
    class_name,
    configuration,
    fallback,
    reasons
):

    left, top, right, bottom = bbox

    cropped = image[top:bottom, left:right]

    safe, retention, safety_reasons = check_roi(
        image, masks, bbox
    )

    removed = (
        1 - cropped.size / image.size
    ) * 100

    return {
        "filename": filename,
        "class": class_name,
        "configuration": configuration,
        "cropped_percentage": round(removed, 4),
        "left_lung_retention": round(
            retention["Left Lung"] * 100, 4
        ),
        "right_lung_retention": round(
            retention["Right Lung"] * 100, 4
        ),
        "heart_retention": round(
            retention["Heart"] * 100, 4
        ),
        "diaphragm_retention": round(
            retention["Facies Diaphragmatica"]
            * 100, 4
        ),
        "safe": safe,
        "fallback": fallback,
        "reasons": "; ".join(
            reasons + safety_reasons
        ),
        "bbox": bbox
    }


# ==========================================
# MAIN EXPERIMENT
# ==========================================

def main():

    print("=" * 65)
    print("MEDIVISION - ROI REFINEMENT")
    print("=" * 65)

    model = load_segmentation_model()

    samples = select_images()

    results = []

    for class_name in ["NORMAL", "PNEUMONIA"]:

        selected = [
            (label, path)
            for label, path in samples
            if label == class_name
        ]

        fig, axes = plt.subplots(
            len(selected),
            5,
            figsize=(18, 3 * len(selected)),
            squeeze=False
        )

        for row, (_, path) in enumerate(selected):

            image = cv2.imread(
                str(path),
                cv2.IMREAD_GRAYSCALE
            )

            if image is None:
                raise ValueError(
                    f"Unable to read {path}"
                )

            # Run PSPNet only once per image.

            masks, elapsed = generate_masks(
                model, path, image.shape
            )

            _, anatomical_mask = combine_masks(
                masks
            )

            _, bbox_v1, fallback_v1 = (
                extract_chest_roi(
                    image,
                    masks,
                    anatomical_mask
                )
            )

            configurations = [
                (
                    "V1",
                    bbox_v1,
                    fallback_v1,
                    []
                )
            ]

            for padding in PADDING_VALUES:

                bbox, fallback, reasons = (
                    extract_roi_v2(
                        image,
                        masks,
                        padding
                    )
                )

                configurations.append(
                    (
                        f"V2-{int(padding * 100)}",
                        bbox,
                        fallback,
                        reasons
                    )
                )

            axes[row, 0].imshow(
                image,
                cmap="gray",
                vmin=0,
                vmax=255
            )

            axes[row, 0].set_title(path.name)
            axes[row, 0].axis("off")

            print(f"\nImage: {path.name}")

            for col, config in enumerate(
                configurations, start=1
            ):

                name, bbox, fallback, reasons = config

                stats = evaluate_roi(
                    image,
                    masks,
                    bbox,
                    path.name,
                    class_name,
                    name,
                    fallback,
                    reasons
                )

                results.append(stats)

                removed = stats[
                    "cropped_percentage"
                ]

                print(
                    f"{name:8s} | "
                    f"Cropped: {removed:6.2f}% | "
                    f"Safe: {stats['safe']} | "
                    f"Fallback: {fallback}"
                )

                axes[row, col].imshow(
                    draw_bbox(image, bbox)
                )

                axes[row, col].set_title(
                    f"{name}: {removed:.2f}%"
                    + (" (Fallback)" if fallback else "")
                )

                axes[row, col].axis("off")

        fig.suptitle(
            f"MediVision ROI Comparison - {class_name}",
            fontsize=18
        )

        plt.tight_layout()

        fig.savefig(
            OUTPUT_DIR
            / f"comparison_{class_name.lower()}.png",
            dpi=120,
            bbox_inches="tight"
        )

        plt.close(fig)

    report_path = (
        OUTPUT_DIR / "roi_refinement_results.csv"
    )

    with open(
        report_path,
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

    print("\n" + "=" * 65)
    print("ROI REFINEMENT SUMMARY")
    print("=" * 65)

    for name in [
        "V1", "V2-10", "V2-15", "V2-20"
    ]:

        rows = [
            r for r in results
            if r["configuration"] == name
        ]

        average_crop = np.mean([
            r["cropped_percentage"]
            for r in rows
        ])

        fallbacks = sum(
            r["fallback"] for r in rows
        )

        unsafe = sum(
            not r["safe"] for r in rows
        )

        print(f"\nConfiguration: {name}")
        print(f"Images: {len(rows)}")
        print(f"Average cropped: {average_crop:.3f}%")
        print(f"Fallback count: {fallbacks}")
        print(f"Unsafe count: {unsafe}")

        for label in ["NORMAL", "PNEUMONIA"]:

            class_rows = [
                r for r in rows
                if r["class"] == label
            ]

            class_crop = np.mean([
                r["cropped_percentage"]
                for r in class_rows
            ])

            print(
                f"{label} average cropped: "
                f"{class_crop:.3f}%"
            )

    print(f"\nTotal evaluations: {len(results)}")
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    main()
