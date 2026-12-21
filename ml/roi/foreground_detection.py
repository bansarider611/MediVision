
import csv
from pathlib import Path

import cv2
import numpy as np
import matplotlib.pyplot as plt

from explore_images import select_images


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    BASE_DIR
    / "ml"
    / "roi"
    / "test_outputs"
    / "foreground"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

THRESHOLDS = [10, 20, 30]


# ==================================================
# DETECT BORDER-CONNECTED BACKGROUND
# ==================================================

def detect_background(image, threshold=20):

    if image.ndim != 2 or image.dtype != np.uint8:
        raise ValueError(
            "Expected a uint8 grayscale image"
        )

    # Reduce small intensity variations
    blurred = cv2.GaussianBlur(
        image,
        (5, 5),
        0
    )

    # Identify potentially dark background pixels
    dark_mask = (
        blurred <= threshold
    ).astype(np.uint8)

    # Identify connected dark regions
    num_labels, labels, stats, centroids = (
        cv2.connectedComponentsWithStats(
            dark_mask,
            connectivity=8
        )
    )

    # Collect labels touching image boundaries
    border_labels = np.unique(
        np.concatenate([
            labels[0, :],
            labels[-1, :],
            labels[:, 0],
            labels[:, -1]
        ])
    )

    # Label 0 is not a dark component
    border_labels = border_labels[
        border_labels != 0
    ]

    # Keep only border-connected dark regions
    background_mask = np.isin(
        labels,
        border_labels
    ).astype(np.uint8) * 255

    # Shrink the removal region to protect boundaries
    kernel_size = max(
        3,
        int(min(image.shape) * 0.005)
    )

    if kernel_size % 2 == 0:
        kernel_size += 1

    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (kernel_size, kernel_size)
    )

    background_mask = cv2.erode(
        background_mask,
        kernel,
        iterations=1
    )

    return background_mask


# ==================================================
# CREATE FOREGROUND MASK
# ==================================================

def create_foreground_mask(background_mask):

    return cv2.bitwise_not(background_mask)


# ==================================================
# APPLY MASK
# ==================================================

def apply_foreground_mask(image, foreground_mask):

    return cv2.bitwise_and(
        image,
        image,
        mask=foreground_mask
    )


# ==================================================
# VISUALIZE REMOVED REGIONS
# ==================================================

def create_removal_overlay(image, background_mask):

    rgb_image = cv2.cvtColor(
        image,
        cv2.COLOR_GRAY2RGB
    )

    overlay = rgb_image.copy()

    selected = background_mask > 0

    red = np.array(
        [255, 0, 0],
        dtype=np.float32
    )

    overlay[selected] = (
        0.45 * rgb_image[selected]
        + 0.55 * red
    ).astype(np.uint8)

    return overlay


# ==================================================
# ANALYZE MASK STATISTICS
# ==================================================

def analyze_mask(image, background_mask):

    removed = background_mask > 0

    height, width = image.shape

    center_mask = removed[
        height // 4 : 3 * height // 4,
        width // 4 : 3 * width // 4
    ]

    removed_percentage = (
        removed.mean() * 100
    )

    center_removed_percentage = (
        center_mask.mean() * 100
    )

    retained_percentage = (
        100 - removed_percentage
    )

    # These are experimental warning rules,
    # not verified anatomical safety checks.
    warning = (
        center_removed_percentage > 0.1
        or removed_percentage > 30
    )

    return {
        "removed_percentage": round(
            float(removed_percentage), 3
        ),
        "retained_percentage": round(
            float(retained_percentage), 3
        ),
        "center_removed_percentage": round(
            float(center_removed_percentage), 3
        ),
        "warning": bool(warning)
    }


# ==================================================
# CREATE COMPARISON GALLERY
# ==================================================

def create_gallery(samples, threshold):

    fig, axes = plt.subplots(
        len(samples),
        4,
        figsize=(16, len(samples) * 3),
        squeeze=False
    )

    results = []

    for row, (class_name, image_path) in enumerate(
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

        background_mask = detect_background(
            image,
            threshold
        )

        foreground_mask = create_foreground_mask(
            background_mask
        )

        processed = apply_foreground_mask(
            image,
            foreground_mask
        )

        overlay = create_removal_overlay(
            image,
            background_mask
        )

        metrics = analyze_mask(
            image,
            background_mask
        )

        result = {
            "filename": image_path.name,
            "class": class_name,
            "threshold": threshold,
            **metrics
        }

        results.append(result)

        axes[row, 0].imshow(
            image,
            cmap="gray",
            vmin=0,
            vmax=255
        )

        axes[row, 0].set_title(
            f"{class_name} - Original\n"
            f"{image_path.name}",
            fontsize=9
        )

        axes[row, 1].imshow(
            foreground_mask,
            cmap="gray",
            vmin=0,
            vmax=255
        )

        axes[row, 1].set_title(
            "Foreground mask"
        )

        axes[row, 2].imshow(overlay)

        axes[row, 2].set_title(
            f"Removed: "
            f"{metrics['removed_percentage']:.2f}%"
        )

        axes[row, 3].imshow(
            processed,
            cmap="gray",
            vmin=0,
            vmax=255
        )

        axes[row, 3].set_title(
            "Processed image"
            + (
                " - WARNING"
                if metrics["warning"]
                else ""
            )
        )

        for ax in axes[row]:
            ax.axis("off")

        print(
            f"{class_name:10s} | "
            f"{image_path.name} | "
            f"Removed: "
            f"{metrics['removed_percentage']:.2f}% | "
            f"Center: "
            f"{metrics['center_removed_percentage']:.3f}% | "
            f"Warning: {metrics['warning']}"
        )

    fig.suptitle(
        f"MediVision - Foreground Detection "
        f"(Threshold {threshold})",
        fontsize=20
    )

    plt.tight_layout()

    output_path = (
        OUTPUT_DIR
        / f"comparison_threshold_{threshold}.png"
    )

    plt.savefig(
        output_path,
        dpi=100,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"\nGallery saved: {output_path}")

    return results


# ==================================================
# SAVE CSV REPORT
# ==================================================

def save_report(results):

    output_path = (
        OUTPUT_DIR / "foreground_statistics.csv"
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
# PRINT SUMMARY
# ==================================================

def print_summary(results):

    print("\n" + "=" * 70)
    print("FOREGROUND DETECTION SUMMARY")
    print("=" * 70)

    for threshold in THRESHOLDS:

        selected = [
            result for result in results
            if result["threshold"] == threshold
        ]

        print(f"\nThreshold: {threshold}")
        print(f"Images: {len(selected)}")

        print(
            "Average removed: "
            f"{np.mean([r['removed_percentage'] for r in selected]):.3f}%"
        )

        print(
            "Average retained: "
            f"{np.mean([r['retained_percentage'] for r in selected]):.3f}%"
        )

        print(
            "Average center removed: "
            f"{np.mean([r['center_removed_percentage'] for r in selected]):.3f}%"
        )

        warnings = sum(
            result["warning"]
            for result in selected
        )

        print(f"Warnings: {warnings}")


# ==================================================
# MAIN
# ==================================================

def main():

    print("=" * 70)
    print("MEDIVISION - FOREGROUND DETECTION")
    print("=" * 70)

    samples = select_images()

    all_results = []

    for threshold in THRESHOLDS:

        print("\n" + "=" * 70)
        print(f"TESTING THRESHOLD: {threshold}")
        print("=" * 70)

        results = create_gallery(
            samples,
            threshold
        )

        all_results.extend(results)

    save_report(all_results)

    print_summary(all_results)

    print(
        "\nForeground detection experiment completed."
    )


if __name__ == "__main__":
    main()
