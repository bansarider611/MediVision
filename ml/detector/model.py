
import torch
from torch import nn

from torchvision.models import (
    mobilenet_v3_small,
    MobileNet_V3_Small_Weights
)

from ml.detector.config import (
    NUM_CLASSES,
    IMAGE_SIZE,
    CLASS_NAMES
)


def create_model(
    pretrained=True,
    freeze_backbone=True
):

    weights = (
        MobileNet_V3_Small_Weights.DEFAULT
        if pretrained
        else None
    )

    model = mobilenet_v3_small(
        weights=weights
    )

    if freeze_backbone:

        for parameter in model.features.parameters():

            parameter.requires_grad = False

    in_features = (
        model.classifier[-1].in_features
    )

    model.classifier[-1] = nn.Linear(
        in_features,
        NUM_CLASSES
    )

    return model


def count_parameters(model):

    total = sum(
        parameter.numel()
        for parameter in model.parameters()
    )

    trainable = sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )

    frozen = total - trainable

    return total, trainable, frozen


def main():

    print("=" * 60)
    print("MEDIVISION - CHEST X-RAY DETECTOR")
    print("=" * 60)

    model = create_model(
        pretrained=True,
        freeze_backbone=True
    )

    total, trainable, frozen = (
        count_parameters(model)
    )

    print("\nArchitecture: MobileNetV3-Small")
    print(f"Classes: {CLASS_NAMES}")

    print(f"\nTotal parameters     : {total:,}")
    print(f"Trainable parameters : {trainable:,}")
    print(f"Frozen parameters    : {frozen:,}")

    print(
        f"Trainable percentage : "
        f"{100 * trainable / total:.2f}%"
    )

    print("\nClassifier:")
    print(model.classifier)

    model.eval()

    torch.manual_seed(42)

    dummy_input = torch.randn(
        4,
        3,
        IMAGE_SIZE,
        IMAGE_SIZE
    )

    with torch.inference_mode():

        logits = model(dummy_input)

        probabilities = torch.softmax(
            logits,
            dim=1
        )

    print("\nForward pass test")

    print(f"Input shape : {dummy_input.shape}")
    print(f"Output shape: {logits.shape}")

    print("\nLogits:")
    print(logits)

    print("\nProbabilities:")
    print(probabilities)

    assert logits.shape == (4, NUM_CLASSES)

    assert torch.isfinite(logits).all()

    assert torch.allclose(
        probabilities.sum(dim=1),
        torch.ones(4),
        atol=1e-6
    )

    assert all(
        not parameter.requires_grad
        for parameter in model.features.parameters()
    )

    assert all(
        parameter.requires_grad
        for parameter in model.classifier.parameters()
    )

    print("\nForward pass: PASSED")
    print("Frozen backbone check: PASSED")
    print("Classifier check: PASSED")
    print("Probability check: PASSED")

    print("\nALL MODEL CHECKS PASSED")


if __name__ == "__main__":
    main()
