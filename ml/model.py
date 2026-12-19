import torch
import torch.nn as nn
from torchvision import models


NUM_CLASSES = 2

CLASS_NAMES = ["NORMAL", "PNEUMONIA"]


def create_model(pretrained=True, freeze_backbone=True):

    # 1. Select pretrained weights
    weights = (
        models.DenseNet121_Weights.DEFAULT
        if pretrained else None
    )

    # 2. Load DenseNet121
    model = models.densenet121(weights=weights)

    # 3. Freeze feature extraction layers
    if freeze_backbone:
        for param in model.features.parameters():
            param.requires_grad = False

    # 4. Get classifier input features
    num_features = model.classifier.in_features

    # 5. Replace original classifier
    model.classifier = nn.Linear(
        num_features,
        NUM_CLASSES
    )

    return model


def count_parameters(model):

    total_params = sum(
        p.numel() for p in model.parameters()
    )

    trainable_params = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    frozen_params = total_params - trainable_params

    return total_params, trainable_params, frozen_params


if __name__ == "__main__":

    print("Loading DenseNet121 model...")

    model = create_model()

    total, trainable, frozen = count_parameters(model)

    print("\nMEDIVISION MODEL SUMMARY")
    print("-" * 40)

    print("Architecture: DenseNet121")
    print("Classes:", CLASS_NAMES)
    print("Classifier:", model.classifier)

    print(f"\nTotal parameters: {total:,}")
    print(f"Trainable parameters: {trainable:,}")
    print(f"Frozen parameters: {frozen:,}")

    print(
        f"Trainable percentage: "
        f"{trainable / total * 100:.4f}%"
    )

    print("\nModel created successfully!")