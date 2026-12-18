import re
from pathlib import Path
from collections import defaultdict


# Dataset configuration
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "dataset" / "chest_xray"

SPLITS = ["train", "val", "test"]
CLASSES = ["NORMAL", "PNEUMONIA"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


# Extract inferred patient identifier
def extract_patient_id(filename: str):

    # Pneumonia filename pattern
    match = re.match(
        r"person(\d+)_(bacteria|virus)_",
        filename
    )

    if match:
        person_id = match.group(1)
        subtype = match.group(2)

        return f"{subtype}_person{person_id}"

    # Normal filename pattern
    match = re.match(
        r"(NORMAL2-IM-\d+|IM-\d+)-",
        filename
    )

    if match:
        return match.group(1)

    return None


# Check potential patient overlap
def check_patient_overlap():

    if not DATASET_PATH.is_dir():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    patient_splits = defaultdict(set)
    patient_images = defaultdict(list)

    total_images = 0
    unknown_images = []

    print("Checking patient-level overlap...\n")

    # Scan all dataset folders
    for split in SPLITS:

        print(f"Scanning {split} dataset...")

        for class_name in CLASSES:

            folder = DATASET_PATH / split / class_name

            for file in sorted(folder.iterdir()):

                if (
                    file.is_file()
                    and file.suffix.lower() in IMAGE_EXTENSIONS
                ):

                    total_images += 1

                    patient_id = extract_patient_id(file.name)

                    if patient_id is None:
                        unknown_images.append(file)
                        continue

                    patient_splits[patient_id].add(split)

                    patient_images[patient_id].append(file)

    # Identify overlapping identifiers
    overlapping_patients = 0

    for patient_id, splits in patient_splits.items():

        if len(splits) > 1:

            overlapping_patients += 1

            print(f"\nPotential overlap: {patient_id}")

            print("Splits:", ", ".join(sorted(splits)))

            print(
                "Total images:",
                len(patient_images[patient_id])
            )

            for file in patient_images[patient_id]:
                print(" ", file.relative_to(DATASET_PATH))

    # Final summary
    print("\n========== PATIENT OVERLAP SUMMARY ==========")

    print(f"Total images scanned: {total_images}")

    print(
        f"Unique inferred patient IDs: {len(patient_splits)}"
    )

    print(f"Unrecognized filenames: {len(unknown_images)}")

    print(f"Overlapping patient IDs: {overlapping_patients}")

    if unknown_images:

        print("\nSample unrecognized filenames:")

        for file in unknown_images[:10]:
            print(file.relative_to(DATASET_PATH))

    if overlapping_patients == 0:

        print("No filename-based patient overlap detected.")

    else:

        print("WARNING: Potential patient-level leakage detected.")

    print(
        "\nNOTE: Filename-based identifiers do not guarantee "
        "actual patient-level independence."
    )


if __name__ == "__main__":
    check_patient_overlap()