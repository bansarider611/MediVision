
import csv
import random
from pathlib import Path

import cv2
import numpy as np
import matplotlib.pyplot as plt


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_PATH = BASE_DIR / "dataset" / "chest_xray" / "train"

OUTPUT_DIR = BASE_DIR / "ml" / "roi" / "test_outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CLASSES = ["NORMAL", "PNEUMONIA"]

SAMPLES_PER_CLASS = 10

RANDOM_SEED = 42

DARK_THRESHOLD = 20

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


# ==================================================
# SELECT RANDOM IMAGES
# ==================================================

def select_images():

    rng = random.Random(RANDOM_SEED)

    samples = []

    for class_name in CLASSES:

        class_path = DATASET_PATH / class_name

        if not class_path.is_dir():
            raise FileNotFoundError(class_path)

        image_paths = sorted(
            path for path in class_path.iterdir()
            if path.is_file()
            and path.suffix.lower() in SUPPORTED_EXTENSIONS
        )

        if len(image_paths) < SAMPLES_PER_CLASS:
            raise ValueError(
                f"Not enough images in {class_name}"
            )

        selected = rng.sample(
            image_paths,
            SAMPLES_PER_CLASS
        )

        for image_path in selected:
            samples.append((class_name, image_path))

    return samples


# ==================================================
# ANALYZE IMAGE
# ==================================================

def analyze_image(image_path, class_name):

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_GRAYSCALE
    )

    if image is None:
        raise ValueError(
            f"Unable to read image: {image_path}"
        )

    height, width = image.shape

    # Use the outer 5% of the image as border regions
    border_h = max(1, int(height * 0.05))
    border_w = max(1, int(width * 0.05))

    border_mask = np.zeros(
        image.shape,
        dtype=bool
    )

    border_mask[:border_h, :] = True
    border_mask[-border_h:, :] = True
    border_mask[:, :border_w] = True
    border_mask[:, -border_w:] = True

    border_pixels = image[border_mask]

    # Extract the central 50% of the image
    center = image[
        height // 4 : 3 * height // 4,
        width // 4 : 3 * width // 4
    ]

    # Calculate intensity statistics
    dark_percentage = (
        np.mean(image <= DARK_THRESHOLD) * 100
    )

    border_dark_percentage = (
        np.mean(border_pixels <= DARK_THRESHOLD) * 100
    )

    center_dark_percentage = (
        np.mean(center <= DARK_THRESHOLD) * 100
    )

    result = {
        "filename": image_path.name,
        "class": class_name,
        "width": width,
        "height": height,
        "min_intensity": int(image.min()),
        "max_intensity": int(image.max()),
        "mean_intensity": round(float(image.mean()), 2),
        "std_intensity": round(float(image.std()), 2),
        "dark_percentage": round(float(dark_percentage), 2),
        "border_mean": round(float(border_pixels.mean()), 2),
        "center_mean": round(float(center.mean()), 2),
        "border_dark_percentage": round(
            float(border_dark_percentage), 2
        ),
        "center_dark_percentage": round(
            float(center_dark_percentage), 2
        )
    }

    return image, result


# ==================================================
# CREATE VISUAL COMPARISON
# ==================================================

def create_gallery(images, results):

    fig, axes = plt.subplots(
        4,
        5,
        figsize=(20, 16)
    )

    for ax, image, result in zip(
        axes.flat,
        images,
        results
    ):

        ax.imshow(
            image,
            cmap="gray",
            vmin=0,
            vmax=255
        )

        ax.set_title(
            f"{result['class']}\n"
            f"{result['width']} x {result['height']}\n"
            f"Dark: {result['dark_percentage']:.1f}%",
            fontsize=10
        )

        ax.axis("off")

    fig.suptitle(
        "MediVision - Original X-ray Exploration",
        fontsize=20
    )

    plt.tight_layout()

    output_path = OUTPUT_DIR / "original_gallery.png"

    plt.savefig(
        output_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"\nGallery saved: {output_path}")


# ==================================================
# CREATE INTENSITY HISTOGRAMS
# ==================================================

def create_histograms(images, results):

    fig, axes = plt.subplots(
        4,
        5,
        figsize=(20, 14)
    )

    for ax, image, result in zip(
        axes.flat,
        images,
        results
    ):

        ax.hist(
            image.ravel(),
            bins=256,
            range=(0, 256),
            color="gray"
        )

        ax.axvline(
            DARK_THRESHOLD,
            color="red",
            linestyle="--",
            label="Dark threshold"
        )

        ax.set_title(
            f"{result['class']}\n"
            f"Mean: {result['mean_intensity']}"
        )

        ax.set_xlim(0, 255)
        ax.set_xlabel("Pixel intensity")
        ax.set_ylabel("Frequency")

    fig.suptitle(
        "MediVision - Pixel Intensity Histograms",
        fontsize=20
    )

    plt.tight_layout()

    output_path = OUTPUT_DIR / "intensity_histograms.png"

    plt.savefig(
        output_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Histograms saved: {output_path}")


# ==================================================
# SAVE CSV REPORT
# ==================================================

def save_report(results):

    output_path = OUTPUT_DIR / "image_statistics.csv"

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

    print(f"CSV report saved: {output_path}")


# ==================================================
# PRINT SUMMARY
# ==================================================

def print_summary(results):

    print("\n" + "=" * 65)
    print("DATASET EXPLORATION SUMMARY")
    print("=" * 65)

    for class_name in CLASSES:

        class_results = [
            result for result in results
            if result["class"] == class_name
        ]

        print(f"\nClass: {class_name}")
        print(f"Images: {len(class_results)}")

        for key in [
            "mean_intensity",
            "dark_percentage",
            "border_mean",
            "center_mean",
            "border_dark_percentage",
            "center_dark_percentage"
        ]:

            average = np.mean([
                result[key]
                for result in class_results
            ])

            print(f"Average {key}: {average:.2f}")


# ==================================================
# MAIN
# ==================================================

def main():

    print("=" * 65)
    print("MEDIVISION - ANATOMICAL ROI EXPLORATION")
    print("=" * 65)

    samples = select_images()

    images = []
    results = []

    for index, (class_name, image_path) in enumerate(
        samples,
        start=1
    ):

        image, result = analyze_image(
            image_path,
            class_name
        )

        images.append(image)
        results.append(result)

        print(
            f"[{index:02d}/{len(samples)}] "
            f"{class_name:10s} | "
            f"{image_path.name} | "
            f"{result['width']}x{result['height']} | "
            f"Dark: {result['dark_percentage']:.2f}%"
        )

    create_gallery(images, results)

    create_histograms(images, results)

    save_report(results)

    print_summary(results)

    print("\nExploration completed successfully.")


if __name__ == "__main__":
    main()
