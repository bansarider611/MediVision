import pandas as pd

from pathlib import Path
from PIL import Image


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "chest_xray"

MANIFEST_PATH = BASE_DIR / "dataset" / "manifests"


def verify_dataset():

    total_images = 0
    valid_images = 0
    invalid_images = []

    for split in ["train", "val", "test_unique"]:

        df = pd.read_csv(
            MANIFEST_PATH / f"{split}.csv"
        )

        print(f"\nVerifying {split} dataset...")

        for _, record in df.iterrows():

            image_path = DATASET_PATH / record["image_path"]

            total_images += 1

            try:

                with Image.open(image_path) as image:
                    image.verify()

                with Image.open(image_path) as image:
                    image.load()
                    image.convert("RGB")

                valid_images += 1

            except Exception as error:

                invalid_images.append(
                    (image_path, str(error))
                )

        print(f"Checked {len(df)} images")

    print("\n========== INTEGRITY SUMMARY ==========")

    print("Total images checked:", total_images)

    print("Valid images:", valid_images)

    print("Invalid images:", len(invalid_images))

    if invalid_images:

        print("\nInvalid image details:")

        for path, error in invalid_images:
            print(path, error)

        raise RuntimeError("Dataset integrity check failed.")

    else:

        print("All selected images passed verification!")


if __name__ == "__main__":
    verify_dataset()