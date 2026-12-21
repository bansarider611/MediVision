
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torchxrayvision as xrv

from torchxrayvision.baseline_models.chestx_det import PSPNet


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[3]

CACHE_DIR = BASE_DIR / "ml" / "roi" / "checkpoints"

DATASET_PATH = BASE_DIR / "dataset" / "chest_xray"

DEVICE = torch.device("cpu")

CACHE_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = (
    DATASET_PATH
    / "train"
    / "NORMAL"
    / "NORMAL2-IM-1337-0001.jpeg"
)


# ==================================================
# LOAD PRETRAINED MODEL
# ==================================================

def load_segmentation_model():

    print("\nLoading pretrained PSPNet...")

    start = time.perf_counter()

    model = PSPNet(
        cache_dir=str(CACHE_DIR)
    )

    model = model.to(DEVICE)
    model.eval()

    elapsed = time.perf_counter() - start

    print("PSPNet loaded successfully.")
    print(f"Loading time: {elapsed:.3f} seconds")

    return model


# ==================================================
# PREPROCESS IMAGE
# ==================================================

def preprocess_image(image_path):

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_GRAYSCALE
    )

    if image is None:
        raise ValueError(
            f"Unable to read image: {image_path}"
        )

    print(f"\nOriginal shape: {image.shape}")
    print(f"Original dtype: {image.dtype}")

    # Convert intensity range from 0-255
    # to the expected -1024 to +1024 range.

    normalized = xrv.datasets.normalize(
        image,
        maxval=255
    )

    normalized = cv2.resize(
        normalized,
        (512, 512),
        interpolation=cv2.INTER_LINEAR
    )

    tensor = torch.from_numpy(
        normalized.astype(np.float32)
    )

    # [512, 512] -> [1, 1, 512, 512]

    tensor = tensor.unsqueeze(0).unsqueeze(0)

    tensor = tensor.to(DEVICE)

    print(f"Input shape: {tensor.shape}")
    print(f"Input dtype: {tensor.dtype}")
    print(f"Minimum: {tensor.min().item():.3f}")
    print(f"Maximum: {tensor.max().item():.3f}")

    return tensor


# ==================================================
# MODEL INFORMATION
# ==================================================

def print_model_information(model):

    total_parameters = sum(
        p.numel()
        for p in model.parameters()
    )

    print("\nMODEL INFORMATION")
    print("-" * 60)

    print(f"Model: {model}")
    print(f"Device: {next(model.parameters()).device}")
    print(f"Total parameters: {total_parameters:,}")
    print(f"Evaluation mode: {not model.training}")

    print("\nANATOMICAL TARGETS")

    for index, name in enumerate(model.targets):

        print(f"{index:02d}: {name}")

    weights_path = Path(
        model.weights_filename_local
    )

    print(f"\nWeights path: {weights_path}")

    if weights_path.exists():

        size_mb = (
            weights_path.stat().st_size
            / (1024 ** 2)
        )

        print(f"Weights size: {size_mb:.2f} MiB")


# ==================================================
# TEST FORWARD PASS
# ==================================================

def test_forward_pass(model, tensor):

    start = time.perf_counter()

    with torch.inference_mode():

        output = model(tensor)

    elapsed = time.perf_counter() - start

    print("\nFORWARD PASS RESULTS")
    print("-" * 60)

    print(f"Output shape: {output.shape}")
    print(f"Output dtype: {output.dtype}")
    print(f"Minimum output: {output.min().item():.6f}")
    print(f"Maximum output: {output.max().item():.6f}")
    print(f"Gradient tracking: {output.requires_grad}")
    print(f"Inference time: {elapsed:.3f} seconds")

    assert output.shape == (1, 14, 512, 512)

    assert torch.isfinite(output).all().item()

    assert not output.requires_grad

    print("\nSELECTED ANATOMICAL CHANNELS")
    print("-" * 60)

    selected_targets = [
        "Left Lung",
        "Right Lung",
        "Heart",
        "Facies Diaphragmatica"
    ]

    for target in selected_targets:

        index = model.targets.index(target)

        channel = output[0, index]

        print(
            f"{target:25s} | "
            f"Shape: {tuple(channel.shape)} | "
            f"Min: {channel.min().item():.4f} | "
            f"Max: {channel.max().item():.4f}"
        )

    return output


# ==================================================
# MAIN
# ==================================================

def main():

    print("=" * 65)
    print("MEDIVISION - PSPNET SEGMENTATION MODEL TEST")
    print("=" * 65)

    model = load_segmentation_model()

    print_model_information(model)

    tensor = preprocess_image(IMAGE_PATH)

    test_forward_pass(model, tensor)

    print("\n" + "=" * 65)
    print("ALL SEGMENTATION MODEL SETUP TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    main()
