from pathlib import Path


# Dataset configuration
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "dataset" / "chest_xray"

SPLITS = ["train", "val", "test"]
CLASSES = ["NORMAL", "PNEUMONIA"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


# Count images
def count_images(folder: Path) -> int:

    return sum(
        1 for file in folder.iterdir()
        if file.is_file()
        and file.suffix.lower() in IMAGE_EXTENSIONS
    )


# Explore dataset
def explore_dataset():

    if not DATASET_PATH.is_dir():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    print("Dataset found successfully!")
    print("Dataset location:", DATASET_PATH)

    total_images = 0

    class_totals = {
        class_name: 0 for class_name in CLASSES
    }

    for split in SPLITS:

        print(f"\n{split.upper()} DATASET")

        split_total = 0

        for class_name in CLASSES:

            folder = DATASET_PATH / split / class_name

            count = count_images(folder)

            print(f"{class_name}: {count}")

            split_total += count

            class_totals[class_name] += count

        total_images += split_total

        print(f"Total: {split_total}")

    # Overall dataset summary
    print("\n========== DATASET SUMMARY ==========")

    print(f"Total images: {total_images}")

    if total_images == 0:
        print("No images found.")
        return

    for class_name, count in class_totals.items():

        percentage = (count / total_images) * 100

        print(f"{class_name}: {count} ({percentage:.2f}%)")

    # Calculate class imbalance ratio
    minority_count = min(class_totals.values())
    majority_count = max(class_totals.values())

    if minority_count > 0:
        imbalance_ratio = majority_count / minority_count
        print(f"Class imbalance ratio: {imbalance_ratio:.2f}:1")
    else:
        print("Warning: One or more classes are empty.")


if __name__ == "__main__":
    explore_dataset()