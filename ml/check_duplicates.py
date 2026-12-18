import hashlib
from pathlib import Path
from collections import defaultdict


# Dataset configuration
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "dataset" / "chest_xray"

SPLITS = ["train", "val", "test"]
CLASSES = ["NORMAL", "PNEUMONIA"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


# Calculate image hash
def calculate_hash(file_path: Path) -> str:

    with open(file_path, "rb") as file:
        return hashlib.sha256(file.read()).hexdigest()


# Check duplicate images
def check_duplicates():

    image_hashes = defaultdict(list)
    total_images = 0

    print("Scanning dataset...\n")

    # Scan all dataset folders
    for split in SPLITS:

        print(f"Scanning {split} dataset...")

        for class_name in CLASSES:

            folder = DATASET_PATH / split / class_name

            for file in folder.iterdir():

                if (
                    file.is_file()
                    and file.suffix.lower() in IMAGE_EXTENSIONS
                ):

                    file_hash = calculate_hash(file)

                    image_hashes[file_hash].append(file)

                    total_images += 1

    duplicate_groups = 0
    duplicate_copies = 0
    cross_split_groups = 0
    conflicting_label_groups = 0

    # Identify duplicate groups
    for file_hash, files in image_hashes.items():

        if len(files) > 1:

            duplicate_groups += 1
            duplicate_copies += len(files) - 1

            splits = {
                file.relative_to(DATASET_PATH).parts[0]
                for file in files
            }

            labels = {
                file.relative_to(DATASET_PATH).parts[1]
                for file in files
            }

            print("\nDuplicate group found:")

            for file in files:
                print(" ", file.relative_to(DATASET_PATH))

            # Check cross-split leakage
            if len(splits) > 1:

                cross_split_groups += 1

                print("WARNING: Cross-split data leakage!")

            # Check conflicting labels
            if len(labels) > 1:

                conflicting_label_groups += 1

                print("WARNING: Conflicting class labels!")

    # Final summary
    print("\n========== DUPLICATE CHECK SUMMARY ==========")

    print(f"Total images scanned: {total_images}")
    print(f"Unique file hashes: {len(image_hashes)}")
    print(f"Duplicate groups: {duplicate_groups}")
    print(f"Extra duplicate copies: {duplicate_copies}")
    print(f"Cross-split duplicate groups: {cross_split_groups}")
    print(f"Conflicting label groups: {conflicting_label_groups}")

    if cross_split_groups == 0:
        print("No exact cross-split duplicates detected.")
    else:
        print("WARNING: Dataset contains cross-split duplicates.")


if __name__ == "__main__":
    check_duplicates()