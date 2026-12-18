import pandas as pd
import torch

from pathlib import Path
from PIL import Image
from torch.utils.data import Dataset

from transforms import train_transform, eval_transform


# Dataset configuration
BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "chest_xray"

MANIFEST_PATH = BASE_DIR / "dataset" / "manifests"


# Class label mapping
CLASS_TO_IDX = {
    "NORMAL": 0,
    "PNEUMONIA": 1
}


class ChestXrayDataset(Dataset):

    # Initialize dataset
    def __init__(self, manifest_file, transform=None):

        self.data = pd.read_csv(manifest_file)

        self.transform = transform


    # Return dataset size
    def __len__(self):

        return len(self.data)


    # Load an individual sample
    def __getitem__(self, index):

        record = self.data.iloc[index]

        image_path = DATASET_PATH / record["image_path"]

        label = CLASS_TO_IDX[record["label"]]

        # Open and convert image
        with Image.open(image_path) as image:

            image = image.convert("RGB")

            if self.transform:
                image = self.transform(image)

        label = torch.tensor(
            label,
            dtype=torch.long
        )

        return image, label


# Test the dataset
if __name__ == "__main__":

    train_dataset = ChestXrayDataset(
        MANIFEST_PATH / "train.csv",
        transform=train_transform
    )

    val_dataset = ChestXrayDataset(
        MANIFEST_PATH / "val.csv",
        transform=eval_transform
    )

    print("Training samples:", len(train_dataset))

    print("Validation samples:", len(val_dataset))

    image, label = train_dataset[0]

    print("\n========== SAMPLE INFORMATION ==========")

    print("Image shape:", image.shape)

    print("Image dtype:", image.dtype)

    print("Label:", label.item())

    print("Label dtype:", label.dtype)

    print("Minimum value:", image.min().item())

    print("Maximum value:", image.max().item())