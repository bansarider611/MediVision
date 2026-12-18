import re
import pandas as pd

from pathlib import Path
from sklearn.model_selection import StratifiedGroupKFold
from check_duplicates import calculate_hash


# Dataset configuration
BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "chest_xray"

OUTPUT_PATH = BASE_DIR / "dataset" / "manifests"

SPLITS = ["train", "val", "test"]

CLASSES = ["NORMAL", "PNEUMONIA"]

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

RANDOM_SEED = 42


# Conservative filename grouping
def extract_group_id(filename):

    match = re.match(r"person(\d+)_", filename)

    if match:
        return f"person{match.group(1)}"

    match = re.match(
        r"(NORMAL2-IM-\d+|IM-\d+)-",
        filename
    )

    if match:
        return match.group(1)

    raise ValueError(
        f"Unrecognized filename: {filename}"
    )


# Collect dataset information
def collect_images():

    records = []

    for split in SPLITS:

        print(f"Collecting {split} images...")

        for class_name in CLASSES:

            folder = DATASET_PATH / split / class_name

            for file in sorted(folder.iterdir()):

                if (
                    file.is_file()
                    and file.suffix.lower() in IMAGE_EXTENSIONS
                ):

                    records.append({

                        "image_path": file.relative_to(
                            DATASET_PATH
                        ).as_posix(),

                        "label": class_name,

                        "group_id": extract_group_id(file.name),

                        "original_split": split,

                        "image_hash": calculate_hash(file)

                    })

    return pd.DataFrame(records)


# Prepare cleaned dataset
def prepare_dataset():

    print("Preparing MediVision dataset...\n")

    df = collect_images()

    print(f"\nTotal original images: {len(df)}")

    # Check conflicting labels
    conflicts = df.groupby("image_hash")["label"].nunique()

    if (conflicts > 1).any():
        raise ValueError("Conflicting duplicate labels found.")

    # Keep original test dataset separate
    test_df = df[
        df["original_split"] == "test"
    ].copy()

    # Combine original train and validation
    development_df = df[
        df["original_split"].isin(["train", "val"])
    ].copy()

    print(
        "Development images before cleaning:",
        len(development_df)
    )

    # Ensure no exact overlap with test
    if set(development_df["image_hash"]) & set(test_df["image_hash"]):
        raise ValueError("Exact test leakage detected.")

    # Remove exact duplicate copies
    development_df = development_df.drop_duplicates(
        subset="image_hash"
    ).reset_index(drop=True)

    print(
        "Development images after cleaning:",
        len(development_df)
    )

    # Group-aware stratified splitting
    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_SEED
    )

    train_indices, val_indices = next(
        splitter.split(
            development_df,
            development_df["label"],
            development_df["group_id"]
        )
    )

    train_df = development_df.iloc[
        train_indices
    ].copy()

    val_df = development_df.iloc[
        val_indices
    ].copy()

    # Assign new dataset splits
    train_df["split"] = "train"
    val_df["split"] = "val"
    test_df["split"] = "test"

    # Verify group separation
    group_overlap = (
        set(train_df["group_id"])
        & set(val_df["group_id"])
    )

    if group_overlap:
        raise ValueError("Train-validation group leakage detected.")

    # Verify exact image separation
    hash_overlap = (
        set(train_df["image_hash"])
        & set(val_df["image_hash"])
    )

    if hash_overlap:
        raise ValueError("Duplicate leakage detected.")

    # Create deduplicated test subset
    test_unique_df = test_df.drop_duplicates(
        subset="image_hash"
    ).copy()

    # Create output folder
    OUTPUT_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save CSV manifests
    train_df.to_csv(
        OUTPUT_PATH / "train.csv",
        index=False
    )

    val_df.to_csv(
        OUTPUT_PATH / "val.csv",
        index=False
    )

    test_df.to_csv(
        OUTPUT_PATH / "test.csv",
        index=False
    )

    test_unique_df.to_csv(
        OUTPUT_PATH / "test_unique.csv",
        index=False
    )

    # Print final dataset summary
    print("\n========== FINAL DATASET SUMMARY ==========")

    for name, data in [
        ("TRAIN", train_df),
        ("VALIDATION", val_df),
        ("TEST", test_df),
        ("UNIQUE TEST", test_unique_df)
    ]:

        print(f"\n{name} DATASET")

        print(f"Total images: {len(data)}")

        print(data["label"].value_counts().to_string())

    print("\n========== LEAKAGE CHECK ==========")

    print("Train-validation group overlap:", len(group_overlap))

    print("Train-validation exact duplicates:", len(hash_overlap))

    print(
        "Development-test conservative group overlap:",
        len(
            set(development_df["group_id"])
            & set(test_df["group_id"])
        )
    )

    print("\nCSV manifests saved successfully!")

    print("Output location:", OUTPUT_PATH)


if __name__ == "__main__":
    prepare_dataset()