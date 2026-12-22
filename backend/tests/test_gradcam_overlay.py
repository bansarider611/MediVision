
import time
from pathlib import Path
from io import BytesIO

import cv2
import numpy as np
import torch
import torch.nn.functional as F
import matplotlib.pyplot as plt

from PIL import Image

from services.model_loader import load_model
from services.preprocessing import preprocess_image
from ml.model import CLASS_NAMES

from tests.test_gradcam_heatmap import normalize_cam


BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = (
    BASE_DIR
    / "dataset"
    / "chest_xray"
    / "test"
    / "PNEUMONIA"
    / "person123_bacteria_587.jpeg"
)

OUTPUT_DIR = (
    BASE_DIR / "backend" / "gradcam" / "test_outputs"
)

ALPHA = 0.4


def create_colored_heatmap(heatmap):

    if heatmap.ndim != 2:
        raise ValueError("Heatmap must be two-dimensional")

    if not np.isfinite(heatmap).all():
        raise ValueError("Heatmap contains invalid values")

    if heatmap.min() < 0 or heatmap.max() > 1:
        raise ValueError("Heatmap must be between 0 and 1")

    # Convert normalized values to uint8
    heatmap_uint8 = np.rint(
        heatmap * 255
    ).astype(np.uint8)

    # Apply JET colormap
    colored_heatmap = cv2.applyColorMap(
        heatmap_uint8,
        cv2.COLORMAP_JET
    )

    # Convert BGR to RGB
    colored_heatmap = cv2.cvtColor(
        colored_heatmap,
        cv2.COLOR_BGR2RGB
    )

    return colored_heatmap


def create_overlay(
    original_image,
    colored_heatmap,
    heatmap,
    alpha=0.4
):

    if not 0 <= alpha <= 1:
        raise ValueError("Alpha must be between 0 and 1")

    if original_image.shape != colored_heatmap.shape:
        raise ValueError("Image dimensions do not match")

    if heatmap.shape != original_image.shape[:2]:
        raise ValueError("Invalid heatmap dimensions")

    if original_image.dtype != np.uint8:
        raise ValueError("Original image must be uint8")

    if colored_heatmap.dtype != np.uint8:
        raise ValueError("Colored heatmap must be uint8")

    # Avoid displaying a misleading blue overlay
    # when there is no meaningful spatial activation
    if np.max(heatmap) <= 1e-8:
        return original_image.copy()

    overlay = cv2.addWeighted(
        original_image,
        1 - alpha,
        colored_heatmap,
        alpha,
        0
    )

    return overlay


def test_gradcam_overlay():

    print("=" * 60)
    print("MEDIVISION - GRAD-CAM OVERLAY")
    print("=" * 60)

    start_time = time.perf_counter()

    # 1. Verify image and create output folder
    assert IMAGE_PATH.is_file(), "Test image not found"

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\n1. Image verification")
    print("Image:", IMAGE_PATH.name)
    print("Actual dataset label: PNEUMONIA")

    # 2. Load model
    model = load_model()
    device = next(model.parameters()).device

    assert not model.training

    print("\n2. Model verification")
    print("Device:", device)

    # 3. Load original image
    contents = IMAGE_PATH.read_bytes()

    with Image.open(BytesIO(contents)) as image:

        image = image.convert("RGB")

        original_image = np.array(image)

    height, width = original_image.shape[:2]

    print("\n3. Original image")
    print("Shape:", original_image.shape)
    print("Data type:", original_image.dtype)
    print("Width:", width)
    print("Height:", height)

    # 4. Preprocess image for model
    image_tensor = preprocess_image(contents)

    image_tensor = (
        image_tensor
        .to(device)
        .detach()
        .requires_grad_(True)
    )

    print("\n4. Preprocessed image")
    print("Shape:", image_tensor.shape)

    # 5. Generate Grad-CAM
    with torch.enable_grad():

        features = model.features(image_tensor)

        activations = F.relu(
            features,
            inplace=False
        )

        pooled = F.adaptive_avg_pool2d(
            activations,
            (1, 1)
        )

        logits = model.classifier(
            torch.flatten(pooled, 1)
        )

        probabilities = torch.softmax(
            logits, dim=1
        )

        target_index = logits.argmax(
            dim=1
        ).item()

        predicted_class = CLASS_NAMES[target_index]

        confidence = probabilities[
            0, target_index
        ].item()

        target_score = logits[0, target_index]

        gradients = torch.autograd.grad(
            outputs=target_score,
            inputs=activations
        )[0]

    print("\n5. Model prediction")
    print("Predicted class:", predicted_class)
    print(f"Confidence: {confidence * 100:.2f}%")

    # 6. Calculate Grad-CAM matrix
    activations = activations.detach()
    gradients = gradients.detach()

    weights = gradients.mean(
        dim=(2, 3),
        keepdim=True
    )

    raw_cam = torch.relu(
        (weights * activations).sum(dim=1)
    )

    normalized_cam = normalize_cam(raw_cam)

    print("\n6. Grad-CAM generation")
    print("Raw shape:", raw_cam.shape)
    print("Raw minimum:", raw_cam.min().item())
    print("Raw maximum:", raw_cam.max().item())

    # 7. Resize directly to original image size
    resized_cam = F.interpolate(
        normalized_cam.unsqueeze(1),
        size=(height, width),
        mode="bilinear",
        align_corners=False
    )

    heatmap = (
        resized_cam
        .squeeze(0)
        .squeeze(0)
        .clamp(0, 1)
        .cpu()
        .numpy()
    )

    assert heatmap.shape == (height, width)
    assert np.isfinite(heatmap).all()

    print("\n7. Resized heatmap")
    print("Shape:", heatmap.shape)
    print("Minimum:", heatmap.min())
    print("Maximum:", heatmap.max())

    # 8. Generate colored heatmap
    colored_heatmap = create_colored_heatmap(
        heatmap
    )

    assert colored_heatmap.shape == (
        height, width, 3
    )

    assert colored_heatmap.dtype == np.uint8

    print("\n8. Colored heatmap")
    print("Shape:", colored_heatmap.shape)
    print("Data type:", colored_heatmap.dtype)
    print("Color format: RGB")

    # 9. Create overlay
    overlay = create_overlay(
        original_image,
        colored_heatmap,
        heatmap,
        alpha=ALPHA
    )

    assert overlay.shape == original_image.shape
    assert overlay.dtype == np.uint8

    print("\n9. Overlay generation")
    print("Shape:", overlay.shape)
    print("Heatmap opacity:", ALPHA)
    print("Original contribution:", 1 - ALPHA)

    # 10. Save individual images
    Image.fromarray(original_image).save(
        OUTPUT_DIR / "original.png"
    )

    Image.fromarray(colored_heatmap).save(
        OUTPUT_DIR / "heatmap.png"
    )

    Image.fromarray(overlay).save(
        OUTPUT_DIR / "overlay.png"
    )

    # 11. Create comparison visualization
    fig, axes = plt.subplots(
        1, 3,
        figsize=(15, 5)
    )

    axes[0].imshow(original_image)
    axes[0].set_title("Original X-ray")

    axes[1].imshow(colored_heatmap)
    axes[1].set_title("Grad-CAM Heatmap")

    axes[2].imshow(overlay)
    axes[2].set_title("Grad-CAM Overlay")

    for ax in axes:
        ax.axis("off")

    fig.suptitle(
        f"Prediction: {predicted_class} | "
        f"Model confidence: {confidence * 100:.2f}%"
    )

    fig.text(
        0.5, 0.02,
        "Educational use only - not a medical diagnosis",
        ha="center",
        fontsize=10
    )

    plt.tight_layout(
        rect=[0, 0.05, 1, 0.92]
    )

    fig.savefig(
        OUTPUT_DIR / "comparison.png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("\n10. Saved files")

    for path in sorted(OUTPUT_DIR.glob("*.png")):

        print(
            path.name,
            f"- {path.stat().st_size / 1024:.2f} KB"
        )

    # 12. Verify saved images
    for filename in [
        "original.png",
        "heatmap.png",
        "overlay.png",
        "comparison.png"
    ]:

        path = OUTPUT_DIR / filename

        assert path.is_file()

        with Image.open(path) as image:
            image.verify()

    # 13. Test opacity boundaries
    zero_alpha = create_overlay(
        original_image,
        colored_heatmap,
        heatmap,
        alpha=0
    )

    assert np.array_equal(
        zero_alpha,
        original_image
    )

    full_alpha = create_overlay(
        original_image,
        colored_heatmap,
        heatmap,
        alpha=1
    )

    if np.max(heatmap) > 1e-8:

        assert np.array_equal(
            full_alpha,
            colored_heatmap
        )

    print("\n11. Opacity verification")
    print("Alpha 0 test: Passed")
    print("Alpha 1 test: Passed")

    # 14. Test empty heatmap
    empty_heatmap = np.zeros(
        (height, width),
        dtype=np.float32
    )

    empty_colored = create_colored_heatmap(
        empty_heatmap
    )

    empty_overlay = create_overlay(
        original_image,
        empty_colored,
        empty_heatmap
    )

    assert np.array_equal(
        empty_overlay,
        original_image
    )

    print("\n12. Empty heatmap verification")
    print("Original image preserved: True")

    # 15. Test invalid opacity
    try:

        create_overlay(
            original_image,
            colored_heatmap,
            heatmap,
            alpha=1.5
        )

    except ValueError:
        print("Invalid opacity rejected: True")

    else:
        raise AssertionError(
            "Invalid opacity was accepted"
        )

    elapsed = time.perf_counter() - start_time

    print("\n13. Final verification")
    print("All saved images valid: True")
    print(f"Total execution time: {elapsed:.2f}s")
    print("Output directory:", OUTPUT_DIR)

    print("\n" + "=" * 60)
    print("ALL GRAD-CAM OVERLAY CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    test_gradcam_overlay()
