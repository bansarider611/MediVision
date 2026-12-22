
import random

from PIL import Image

from ml.detector.config import (
    DATASET_DIR,
    MEDICAL_DIR,
    SEED
)

import medmnist


DATASETS = {
    "organamnist": "OrganAMNIST",
    "organcmnist": "OrganCMNIST",
    "organsmnist": "OrganSMNIST",
    "breastmnist": "BreastMNIST",
    "retinamnist": "RetinaMNIST"
}

SAMPLES_PER_DATASET = 400
IMAGE_SIZE = 224


def main():
    cache_dir = DATASET_DIR / "downloads" / "medmnist"

    cache_dir.mkdir(
        parents=True, exist_ok=True
    )

    MEDICAL_DIR.mkdir(
        parents=True, exist_ok=True
    )

    rng = random.Random(SEED)

    total = 0
    failed = []

    print("=" * 65)
    print("MEDIVISION - MEDICAL NEGATIVE DATASET")
    print("=" * 65)

    for dataset_name, class_name in DATASETS.items():

        print(f"\nDownloading {dataset_name}...")

        try:
            dataset_class = getattr(
                medmnist, class_name
            )

            dataset = dataset_class(
                split="train",
                root=str(cache_dir),
                download=True,
                size=IMAGE_SIZE
            )

            output_dir = (
                MEDICAL_DIR / dataset_name
            )

            output_dir.mkdir(
                parents=True, exist_ok=True
            )

            sample_count = min(
                SAMPLES_PER_DATASET,
                len(dataset)
            )

            indices = rng.sample(
                range(len(dataset)),
                sample_count
            )

            saved = 0

            for index in indices:
                image, _ = dataset[index]

                if not isinstance(image, Image.Image):
                    image = Image.fromarray(image)

                image = image.convert("RGB")

                filename = (
                    f"{dataset_name}_train_"
                    f"{index:06d}.png"
                )

                image.save(
                    output_dir / filename
                )

                saved += 1

            total += saved

            print(f"Available: {len(dataset)}")
            print(f"Exported: {saved}")

        except Exception as error:
            failed.append(dataset_name)
            print(f"Download failed: {error}")

    print("\n" + "=" * 65)
    print("MEDICAL DATASET SUMMARY")
    print("=" * 65)

    print(f"Total images exported: {total}")
    print(f"Failed datasets: {failed}")
    print(f"Output directory: {MEDICAL_DIR}")

    if failed:
        raise SystemExit(1)

    print("Medical dataset collection completed.")


if __name__ == "__main__":
    main()
