
import torch
import torch.nn.functional as F
import numpy as np

from services.model_loader import load_model
from ml.model import CLASS_NAMES


def normalize_cam(cam):

    if not torch.isfinite(cam).all():
        raise ValueError("CAM contains non-finite values")

    cam_min = cam.amin(
        dim=(-2, -1),
        keepdim=True
    )

    cam_max = cam.amax(
        dim=(-2, -1),
        keepdim=True
    )

    cam_range = cam_max - cam_min

    normalized = (
        (cam - cam_min)
        / cam_range.clamp_min(1e-8)
    )

    return torch.where(
        cam_range > 1e-8,
        normalized,
        torch.zeros_like(cam)
    )


def test_gradcam_heatmap():

    print("=" * 60)
    print("MEDIVISION - HEATMAP VERIFICATION")
    print("=" * 60)

    # 1. Load model
    model = load_model()
    device = next(model.parameters()).device

    assert not model.training

    print("\n1. Model loaded successfully")
    print("Device:", device)

    # 2. Prepare dummy input
    torch.manual_seed(42)

    image_tensor = torch.randn(
        1, 3, 224, 224,
        device=device
    )

    image_tensor.requires_grad_(True)

    # 3. Generate Grad-CAM
    with torch.enable_grad():

        features = model.features(image_tensor)

        activations = F.relu(
            features,
            inplace=False
        )

        pooled = F.adaptive_avg_pool2d(
            activations, (1, 1)
        )

        logits = model.classifier(
            torch.flatten(pooled, 1)
        )

        target_index = logits.argmax(
            dim=1
        ).item()

        target_score = logits[0, target_index]

        gradients = torch.autograd.grad(
            outputs=target_score,
            inputs=activations
        )[0]

    activations = activations.detach()
    gradients = gradients.detach()

    weights = gradients.mean(
        dim=(2, 3),
        keepdim=True
    )

    raw_cam = torch.relu(
        (weights * activations).sum(dim=1)
    )

    print("\n2. Raw Grad-CAM")
    print("Target class:", CLASS_NAMES[target_index])
    print("Shape:", raw_cam.shape)
    print("Minimum:", raw_cam.min().item())
    print("Maximum:", raw_cam.max().item())
    print("Mean:", raw_cam.mean().item())

    # 4. Normalize heatmap
    normalized_cam = normalize_cam(raw_cam)

    print("\n3. Normalized Grad-CAM")
    print("Shape:", normalized_cam.shape)
    print("Minimum:", normalized_cam.min().item())
    print("Maximum:", normalized_cam.max().item())
    print("Mean:", normalized_cam.mean().item())

    print("\nNormalized 7x7 matrix:")

    for row in normalized_cam[0]:
        print(" ".join(
            f"{value.item():7.4f}"
            for value in row
        ))

    assert normalized_cam.shape == (1, 7, 7)
    assert torch.isfinite(normalized_cam).all()
    assert (normalized_cam >= 0).all()
    assert (normalized_cam <= 1).all()

    # 5. Add channel dimension
    cam_4d = normalized_cam.unsqueeze(1)

    print("\n4. Channel dimension added")
    print("Shape:", cam_4d.shape)

    assert cam_4d.shape == (1, 1, 7, 7)

    # 6. Resize using bilinear interpolation
    resized_cam = F.interpolate(
        cam_4d,
        size=(224, 224),
        mode="bilinear",
        align_corners=False
    )

    resized_cam = resized_cam.clamp(0, 1)

    print("\n5. Resized heatmap")
    print("Shape:", resized_cam.shape)
    print("Minimum:", resized_cam.min().item())
    print("Maximum:", resized_cam.max().item())

    assert resized_cam.shape == (
        1, 1, 224, 224
    )

    # 7. Remove batch and channel dimensions
    final_cam = resized_cam.squeeze(0).squeeze(0)

    print("\n6. Final heatmap")
    print("Shape:", final_cam.shape)
    print("Total pixels:", final_cam.numel())
    print("Data type:", final_cam.dtype)

    assert final_cam.shape == (224, 224)
    assert final_cam.numel() == 50176
    assert torch.isfinite(final_cam).all()
    assert (final_cam >= 0).all()
    assert (final_cam <= 1).all()

    # 8. Convert to NumPy
    heatmap = final_cam.detach().cpu().numpy()

    print("\n7. NumPy conversion")
    print("Type:", type(heatmap))
    print("Shape:", heatmap.shape)
    print("Data type:", heatmap.dtype)
    print("Minimum:", heatmap.min())
    print("Maximum:", heatmap.max())

    assert isinstance(heatmap, np.ndarray)
    assert heatmap.shape == (224, 224)
    assert heatmap.dtype == np.float32
    assert np.isfinite(heatmap).all()

    # 9. Verify uint8 conversion
    heatmap_uint8 = np.rint(
        heatmap * 255
    ).astype(np.uint8)

    print("\n8. Uint8 conversion")
    print("Shape:", heatmap_uint8.shape)
    print("Data type:", heatmap_uint8.dtype)
    print("Minimum:", heatmap_uint8.min())
    print("Maximum:", heatmap_uint8.max())

    assert heatmap_uint8.dtype == np.uint8

    # 10. Test constant activation map
    constant_cam = torch.ones(
        1, 7, 7
    ) * 5

    constant_result = normalize_cam(
        constant_cam
    )

    assert torch.isfinite(constant_result).all()
    assert torch.count_nonzero(constant_result) == 0

    print("\n9. Constant heatmap test")
    print("Input minimum:", constant_cam.min().item())
    print("Input maximum:", constant_cam.max().item())
    print("Output minimum:", constant_result.min().item())
    print("Output maximum:", constant_result.max().item())
    print("Division by zero prevented: True")

    # 11. Test zero activation map
    zero_cam = torch.zeros(1, 7, 7)

    zero_result = normalize_cam(zero_cam)

    assert torch.isfinite(zero_result).all()
    assert torch.count_nonzero(zero_result) == 0

    print("\n10. Zero heatmap test")
    print("Zero map handled correctly: True")

    # 12. Test known numerical example
    sample = torch.tensor([
        [[2.0, 4.0],
         [6.0, 10.0]]
    ])

    expected = torch.tensor([
        [[0.0, 0.25],
         [0.5, 1.0]]
    ])

    assert torch.allclose(
        normalize_cam(sample),
        expected,
        atol=1e-6
    )

    print("\n11. Mathematical verification")
    print("Known normalization example passed: True")

    # 13. Reject invalid activation values
    invalid_cam = torch.full(
        (1, 7, 7),
        float("nan")
    )

    try:
        normalize_cam(invalid_cam)
    except ValueError:
        print("Non-finite CAM rejected: True")
    else:
        raise AssertionError(
            "Invalid CAM was not rejected"
        )

    print("\n" + "=" * 60)
    print("ALL HEATMAP CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    test_gradcam_heatmap()
