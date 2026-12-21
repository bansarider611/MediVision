
import torch
import torch.nn.functional as F

from services.model_loader import load_model
from ml.model import CLASS_NAMES


def test_gradcam_algorithm():

    print("=" * 60)
    print("MEDIVISION - GRAD-CAM ALGORITHM")
    print("=" * 60)

    # 1. Load trained model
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

    # 3. Forward computation
    with torch.enable_grad():

        features = model.features(image_tensor)

        activations = F.relu(
            features,
            inplace=False
        )

        pooled = F.adaptive_avg_pool2d(
            activations, (1, 1)
        )

        flattened = torch.flatten(pooled, 1)

        logits = model.classifier(flattened)

        predicted_index = logits.argmax(
            dim=1
        ).item()

        predicted_class = CLASS_NAMES[predicted_index]

        target_score = logits[0, predicted_index]

        print("\n2. Forward pass")
        print("Activation shape:", activations.shape)
        print("Logits:", logits.detach())
        print("Target class:", predicted_class)
        print("Target score:", target_score.item())

        # 4. Calculate gradients
        gradients = torch.autograd.grad(
            outputs=target_score,
            inputs=activations
        )[0]

    activations = activations.detach()
    gradients = gradients.detach()

    print("\n3. Gradient calculation")
    print("Gradient shape:", gradients.shape)

    # 5. Calculate importance weights
    weights = gradients.mean(
        dim=(2, 3),
        keepdim=True
    )

    print("\n4. Importance weights")
    print("Weight shape:", weights.shape)
    print("Total weights:", weights.numel())
    print("Minimum:", weights.min().item())
    print("Maximum:", weights.max().item())
    print("Mean:", weights.mean().item())

    print("Positive weights:",
          (weights > 0).sum().item())

    print("Negative weights:",
          (weights < 0).sum().item())

    print("Zero weights:",
          (weights == 0).sum().item())

    # 6. Multiply weights with activations
    weighted_activations = weights * activations

    print("\n5. Weighted feature maps")
    print("Shape:", weighted_activations.shape)

    # 7. Sum across channels
    raw_cam = weighted_activations.sum(dim=1)

    print("\n6. Raw activation map")
    print("Shape:", raw_cam.shape)
    print("Minimum:", raw_cam.min().item())
    print("Maximum:", raw_cam.max().item())
    print("Negative values:",
          (raw_cam < 0).sum().item())

    # 8. Apply ReLU
    cam = torch.relu(raw_cam)

    print("\n7. Grad-CAM after ReLU")
    print("Shape:", cam.shape)
    print("Total values:", cam.numel())
    print("Minimum:", cam.min().item())
    print("Maximum:", cam.max().item())
    print("Mean:", cam.mean().item())
    print("Nonzero values:",
          torch.count_nonzero(cam).item())

    # 9. Display the actual 7x7 matrix
    print("\n8. Final 7x7 Grad-CAM matrix")

    for row in cam[0]:
        print(" ".join(
            f"{value.item():8.5f}"
            for value in row
        ))

    # 10. Verify tensor shapes
    assert activations.shape == (1, 1024, 7, 7)
    assert gradients.shape == (1, 1024, 7, 7)
    assert weights.shape == (1, 1024, 1, 1)

    assert weighted_activations.shape == (
        1, 1024, 7, 7
    )

    assert raw_cam.shape == (1, 7, 7)
    assert cam.shape == (1, 7, 7)
    assert cam.numel() == 49

    # 11. Verify numerical correctness
    for tensor in [
        activations,
        gradients,
        weights,
        weighted_activations,
        raw_cam,
        cam
    ]:
        assert torch.isfinite(tensor).all()

    assert (cam >= 0).all()

    # 12. Independent mathematical verification
    expected_cam = torch.zeros_like(raw_cam)

    for channel in range(1024):

        expected_cam += (
            weights[0, channel, 0, 0]
            * activations[:, channel]
        )

    assert torch.allclose(
        raw_cam,
        expected_cam,
        atol=1e-6,
        rtol=1e-5
    )

    # Verify CAM equivalence for GAP + Linear
    classifier_weights = (
        model.classifier.weight[predicted_index]
        .detach()
        .view(1, 1024, 1, 1)
    )

    traditional_cam = (
        classifier_weights * activations
    ).sum(dim=1)

    assert torch.allclose(
        raw_cam,
        traditional_cam / 49,
        atol=1e-6,
        rtol=1e-5
    )

    print("\n9. Mathematical verification")
    print("All tensor shapes correct: True")
    print("All values finite: True")
    print("No negative values after ReLU: True")
    print("Manual weighted sum matches: True")
    print("Traditional CAM equivalence: True")

    print("\n" + "=" * 60)
    print("ALL GRAD-CAM ALGORITHM CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    test_gradcam_algorithm()
