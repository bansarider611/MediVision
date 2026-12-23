
import pandas as pd
import torch

from PIL import Image
from torch.utils.data import Dataset

from ml.detector.config import (
    ROOT,
    MANIFEST_DIR
)

from ml.detector.transforms import (
    train_transform,
    eval_transform
)


class DetectorDataset(Dataset):

    def __init__(self, split="train"):

        if split not in ["train", "val", "test"]:
            raise ValueError(
                f"Invalid split: {split}"
            )

        self.split = split

        self.manifest = (
            MANIFEST_DIR / f"{split}.csv"
        )

        if not self.manifest.is_file():
            raise FileNotFoundError(
                self.manifest
            )

        self.data = pd.read_csv(
            self.manifest
        )

        self.transform = (
            train_transform
            if split == "train"
            else eval_transform
        )

    def __len__(self):

        return len(self.data)

    def __getitem__(self, index):

        row = self.data.iloc[index]

        image_path = ROOT / row["image_path"]

        with Image.open(image_path) as image:

            image = image.convert("RGB")
            image = self.transform(image)

        label = torch.tensor(
            int(row["label"]),
            dtype=torch.long
        )

        return image, label
