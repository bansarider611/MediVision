
import csv
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import matplotlib.pyplot as plt

from test_segmentation_model import (
    load_segmentation_model,
    preprocess_image
)


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    BASE_DIR / "dataset" / "chest_xray" / "train"
)

OUTPUT_DIR = (
    BASE_DIR / "ml" / "roi"
    / "test_outputs" / "segmentation"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MASK_THRESHOLD = 0.5

PADDING_RATIO = 0.10

TARGETS = {
    "Left Lung": (66, 184, 131),
    "Right Lung": (82, 141, 220),
    "Heart": (220, 119, 119),
    "Facies Diaphragmatica": (239, 192, 91)
}

SAMPLES = [
    (
        "NORMAL",
        "NORMAL2-IM-1337-0001.jpeg"
    ),
    (
        "NORMAL",
        "IM-0431-0001.jpeg"
    ),
    (
        "NORMAL",
        "IM-0409-0001.jpeg"
    ),
    (
        "PNEUMONIA",
        "person427_bacteria_1868.jpeg"
    ),
    (
        "PNEUMONIA",
        "person336_bacteria_1553.jpeg"
    ),
    (
        "PNEUMONIA",
        "person1065_virus_1768.jpeg"
    )
]


# ==================================================
# GENERATE ANATOMICAL MASKS
# ==================================================

def generate_masks(model, image_path, image_shape):

    tensor = preprocess_image(image_path)

    start = time.perf_counter()

    with torch.inference_mode():

        logits = model(tensor)

        if not torch.isfinite(logits).all().item():
            raise ValueError("Nonfinite segmentation output")

        probabilities = torch.sigmoid(logits)

    elapsed = time.perf_counter() - start

    height, width = image_shape

    masks = {}

    for target in TARGETS:

        index = model.targets.index(target)

        probability_map = (
            probabilities[0, index]
            .cpu()
            .numpy()
        )

        resized = cv2.resize(
            probability_map,
            (width, height),
            interpolation=cv2.INTER_LINEAR
        )

        mask = (
            resized >= MASK_THRESHOLD
        ).astype(np.uint8) * 255

        masks[target] = mask

    return masks, elapsed


# ==================================================
# COMBINE MASKS
# ==================================================

def combine_masks(masks):

    lung_mask = cv2.bitwise_or(
        masks["Left Lung"],
        masks["Right Lung"]
    )

    anatomical_mask = np.zeros_like(lung_mask)

    for mask in masks.values():

        anatomical_mask = cv2.bitwise_or(
            anatomical_mask,
            mask
        )

    return lung_mask, anatomical_mask


# ==================================================
# CREATE ANATOMICAL OVERLAY
# ==================================================

def create_overlay(image, masks):

    rgb = cv2.cvtColor(
        image,
        cv2.COLOR_GRAY2RGB
    )

    overlay = rgb.copy()

    for target, color in TARGETS.items():

        selected = masks[target] > 0

        color_array = np.array(
            color,
            dtype=np.float32
        )

        overlay[selected] = (
            0.55 * overlay[selected]
            + 0.45 * color_array
        ).astype(np.uint8)

    return overlay


# ==================================================
# EXTRACT PADDED CHEST ROI
# ==================================================

def extract_chest_roi(image, masks, anatomical_mask):

    height, width = image.shape

    left_area = np.mean(
        masks["Left Lung"] > 0
    )

    right_area = np.mean(
        masks["Right Lung"] > 0
    )

    points = cv2.findNonZero(anatomical_mask)

    # Experimental fallback checks.
    # These do not establish anatomical correctness.

    if (
        points is None
        or left_area < 0.02
        or right_area < 0.02
    ):

        return image.copy(), (
            0, 0, width, height
        ), True

    x, y, w, h = cv2.boundingRect(points)

    padding_x = int(w * PADDING_RATIO)
    padding_y = int(h * PADDING_RATIO)

    left = max(0, x - padding_x)
    top = max(0, y - padding_y)

    right = min(
        width,
        x + w + padding_x
    )

    bottom = min(
        height,
        y + h + padding_y
    )

    retained_ratio = (
        (right - left) * (bottom - top)
    ) / (width * height)

    if retained_ratio < 0.50:

        return image.copy(), (
            0, 0, width, height
        ), True

    cropped = image[
        top:bottom,
        left:right
    ].copy()

    return cropped, (
        left, top, right, bottom
    ), False


# ==================================================
# DRAW BOUNDING BOX
# ==================================================

def draw_bbox(image, bbox):

    rgb = cv2.cvtColor(
        image,
        cv2.COLOR_GRAY2RGB
    )

    left, top, right, bottom = bbox

    cv2.rectangle(
        rgb,
        (left, top),
        (right - 1, bottom - 1),
        (0, 255, 0),
        4
    )

    return rgb


# ==================================================
# PROCESS ONE IMAGE
# ==================================================

def process_image(model, class_name, filename):

    image_path = (
        DATASET_PATH / class_name / filename
    )

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_GRAYSCALE
    )

    if image is None:

        raise ValueError(
            f"Unable to read {image_path}"
        )

    masks, elapsed = generate_masks(
        model,
        image_path,
        image.shape
    )

    lung_mask, anatomical_mask = combine_masks(
        masks
    )

    overlay = create_overlay(
        image,
        masks
    )

    cropped, bbox, fallback = extract_chest_roi(
        image,
        masks,
        anatomical_mask
    )

    bbox_image = draw_bbox(
        image,
        bbox
    )

    removed_percentage = (
        1 - cropped.size / image.size
    ) * 100

    stats = {
        "filename": filename,
        "class": class_name,
        "left_lung_percentage": round(
            float(np.mean(
                masks["Left Lung"] > 0
            ) * 100), 3
        ),
        "right_lung_percentage": round(
            float(np.mean(
                masks["Right Lung"] > 0
            ) * 100), 3
        ),
        "combined_lung_percentage": round(
            float(np.mean(
                lung_mask > 0
            ) * 100), 3
        ),
        "anatomical_percentage": round(
            float(np.mean(
                anatomical_mask > 0
            ) * 100), 3
        ),
        "cropped_percentage": round(
            removed_percentage, 3
        ),
        "bbox": bbox,
        "fallback": fallback,
        "inference_seconds": round(
            elapsed, 3
        )
    }

    panels = [
        (image, "Original X-ray"),
        (lung_mask, "Combined lung mask"),
        (overlay, "Anatomical overlay"),
        (anatomical_mask, "Anatomical mask"),
        (bbox_image, "Padded chest ROI"),
        (
            cropped,
            f"Cropped: {removed_percentage:.2f}%"
        )
    ]

    return panels, stats


# ==================================================
# CREATE GALLERY
# ==================================================

def main():

    print("=" * 70)
    print("MEDIVISION - ANATOMICAL SEGMENTATION")
    print("=" * 70)

    model = load_segmentation_model()

    results = []

    for class_name in ["NORMAL", "PNEUMONIA"]:

        selected = [
            sample for sample in SAMPLES
            if sample[0] == class_name
        ]

        fig, axes = plt.subplots(
            len(selected),
            6,
            figsize=(21, 10),
            squeeze=False
        )

        for row, (_, filename) in enumerate(
            selected
        ):

            panels, stats = process_image(
                model,
                class_name,
                filename
            )

            results.append(stats)

            print("\n" + "-" * 60)

            for key, value in stats.items():

                print(f"{key}: {value}")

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
                    fontsize=10
                )

                axes[row, col].axis("off")

        fig.suptitle(
            f"MediVision - {class_name} Segmentation",
            fontsize=18
        )

        plt.tight_layout()

        output_path = (
            OUTPUT_DIR
            / f"segmentation_{class_name.lower()}.png"
        )

        fig.savefig(
            output_path,
            dpi=150,
            bbox_inches="tight"
        )

        plt.close(fig)

        print(f"\nGallery saved: {output_path}")

    report_path = (
        OUTPUT_DIR / "segmentation_statistics.csv"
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

    print("\n" + "=" * 70)
    print("SEGMENTATION SUMMARY")
    print("=" * 70)

    print(f"Images tested: {len(results)}")

    print(
        "Average cropped: "
        f"{np.mean([r['cropped_percentage'] for r in results]):.3f}%"
    )

    print(
        "Average inference time: "
        f"{np.mean([r['inference_seconds'] for r in results]):.3f}s"
    )

    print(
        "Fallback count: "
        f"{sum(r['fallback'] for r in results)}"
    )

    print(f"Report saved: {report_path}")

    print("\nExperiment completed successfully.")


if __name__ == "__main__":
    main()
