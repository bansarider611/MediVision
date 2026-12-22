
import random
from collections import Counter

from torchvision.datasets import CIFAR10

from ml.detector.config import (
    DATASET_DIR,
    PHOTOS_DIR,
    CIFAR_SAMPLES,
    SEED
)


def download_cifar10():
    print("=" * 60)
    print("MEDIVISION - NEGATIVE DATASET COLLECTION")
    print("=" * 60)

    cache_dir = DATASET_DIR / "downloads"
    output_dir = PHOTOS_DIR / "cifar10"

    cache_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\nDownloading CIFAR-10 dataset...")

    dataset = CIFAR10(
        root=str(cache_dir),
        train=True,
        download=True
    )

    print(f"Available images: {len(dataset)}")
    print(f"Classes: {dataset.classes}")

    rng = random.Random(SEED)

    samples_per_class = (
        CIFAR_SAMPLES // len(dataset.classes)
    )

    counts = Counter()
    grayscale_count = 0
    color_count = 0

    for class_index, class_name in enumerate(
        dataset.classes
    ):
        indices = [
            index
            for index, label in enumerate(dataset.targets)
            if label == class_index
        ]

        selected = rng.sample(
            indices,
            samples_per_class
        )

        for position, index in enumerate(selected):
            image, label = dataset[index]

            if position % 2 == 0:
                image = image.convert("L")
                image_type = "gray"
                grayscale_count += 1
            else:
                image = image.convert("RGB")
                image_type = "color"
                color_count += 1

            filename = (
                f"cifar10_{class_name}_"
                f"{index}_{image_type}.png"
            )

            image.save(output_dir / filename)

            counts[class_name] += 1

        print(
            f"{class_name:<15}: "
            f"{counts[class_name]} images saved"
        )

    print("\n" + "=" * 60)
    print("DOWNLOAD SUMMARY")
    print("=" * 60)

    print(f"Total exported images: {sum(counts.values())}")
    print(f"Color images: {color_count}")
    print(f"Grayscale images: {grayscale_count}")
    print(f"Output folder: {output_dir}")

    print("\nDataset collection completed.")


if __name__ == "__main__":
    download_cifar10()
