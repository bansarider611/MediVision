import torch
import torch.nn as nn
import pandas as pd

from dataset import MANIFEST_PATH, CLASS_TO_IDX


def calculate_class_weights():

    # Read training dataset manifest
    train_df = pd.read_csv(
        MANIFEST_PATH / "train.csv"
    )

    # Count images in each class
    class_counts = train_df["label"].value_counts()

    total_samples = len(train_df)
    num_classes = len(CLASS_TO_IDX)

    weights = []

    # Maintain correct class ordering
    for class_name, class_index in sorted(
        CLASS_TO_IDX.items(),
        key=lambda item: item[1]
    ):

        count = class_counts.get(class_name, 0)

        if count == 0:
            raise ValueError(
                f"No training images for {class_name}"
            )

        weight = total_samples / (
            num_classes * count
        )

        weights.append(weight)

    return torch.tensor(
        weights,
        dtype=torch.float32
    )


def create_loss_function(device="cpu"):

    class_weights = calculate_class_weights()

    class_weights = class_weights.to(device)

    criterion = nn.CrossEntropyLoss(
        weight=class_weights
    )

    return criterion


if __name__ == "__main__":

    weights = calculate_class_weights()

    print("MEDIVISION CLASS WEIGHTS")
    print("-" * 40)

    for class_name, class_index in CLASS_TO_IDX.items():

        print(
            f"{class_name}: "
            f"{weights[class_index].item():.4f}"
        )

    criterion = create_loss_function()

    print("\nWeight tensor:", weights)
    print("Tensor shape:", weights.shape)
    print("Data type:", weights.dtype)
    print("Loss function:", criterion)

    print("\nWeighted loss created successfully!")