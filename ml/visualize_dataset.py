import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from PIL import Image


# Dataset configuration
BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "chest_xray"

MANIFEST_PATH = BASE_DIR / "dataset" / "manifests"


def visualize_dataset():

    # Load training manifest
    df = pd.read_csv(MANIFEST_PATH / "train.csv")

    classes = ["NORMAL", "PNEUMONIA"]

    # Create 2 rows and 4 columns
    fig, axes = plt.subplots(
        2, 4, figsize=(14, 7)
    )

    for row, class_name in enumerate(classes):

        # Select 4 random images from each class
        samples = df[
            df["label"] == class_name
        ].sample(n=4, random_state=42)

        for col, (_, record) in enumerate(samples.iterrows()):

            image_path = DATASET_PATH / record["image_path"]

            with Image.open(image_path) as image:

                image = image.convert("L")

                width, height = image.size

                axes[row, col].imshow(
                    image, cmap="gray"
                )

                axes[row, col].set_title(
                    f"{class_name}\n{width} x {height}"
                )

                axes[row, col].axis("off")

    fig.suptitle(
        "MediVision - Chest X-ray Dataset Samples",
        fontsize=16
    )

    plt.tight_layout()

    plt.show()


if __name__ == "__main__":
    visualize_dataset()