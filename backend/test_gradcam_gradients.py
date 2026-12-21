
import torch
import torch.nn.functional as F

from services.model_loader import load_model
from ml.model import CLASS_NAMES


def test_gradcam_gradients():

    print("=" * 60)
    print("MEDIVISION - GRADIENT VERIFICATION")
    print("=" * 60)

    # 1. Load trained model
    model = load_model()
    device = next(model.parameters()).device

    assert not model.training

    print("\n1. Model verification")
    print("Device:", device)
    print("Training mode:", model.training)

    # Save original parameters for comparison
    original_parameters = {
        name: param.detach().clone()
        for name, param in model.named_parameters()
    }

    # 2. Create dummy input
    torch.manual_seed(42)

    image_tensor = torch.randn(
        1, 3, 224, 224,
        device=device
    )

    image_tensor.requires_grad_(True)

    print("\n2. Input verification")
    print("Input shape:", image_tensor.shape)
    print("Requires gradient:", image_tensor.requires_grad)

    # 3. Forward pass with gradient tracking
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

        probabilities = torch.softmax(
            logits, dim=1
        )

        predicted_index = logits.argmax(
            dim=1
        ).item()

        predicted_class = CLASS_NAMES[predicted_index]

        confidence = probabilities[
            0, predicted_index
        ].item()

        print("\n3. Forward pass verification")
        print("Activation shape:", activations.shape)
        print("Activations require gradient:",
              activations.requires_grad)
        print("Logits:", logits.detach())
        print("Predicted class:", predicted_class)
        print(f"Confidence: {confidence * 100:.2f}%")

        assert activations.requires_grad

        # 4. Select target class score
        target_score = logits[0, predicted_index]

        print("\n4. Target class verification")
        print("Target index:", predicted_index)
        print("Target class:", predicted_class)
        print("Target logit:", target_score.item())

        # 5. Calculate predicted-class gradients
        gradients = torch.autograd.grad(
            outputs=target_score,
            inputs=activations,
            retain_graph=True
        )[0]

        # 6. Calculate other-class gradients
        other_index = 1 - predicted_index

        other_score = logits[0, other_index]

        other_gradients = torch.autograd.grad(
            outputs=other_score,
            inputs=activations
        )[0]

    # 7. Verify gradients
    assert gradients.shape == (1, 1024, 7, 7)
    assert gradients.shape == activations.shape
    assert torch.isfinite(gradients).all()
    assert torch.isfinite(other_gradients).all()
    assert torch.count_nonzero(gradients).item() > 0

    print("\n5. Gradient verification")
    print("Gradient shape:", gradients.shape)
    print("Data type:", gradients.dtype)
    print("Total values:", gradients.numel())
    print("Minimum:", gradients.min().item())
    print("Maximum:", gradients.max().item())
    print("Mean:", gradients.mean().item())
    print("Nonzero values:",
          torch.count_nonzero(gradients).item())
    print("All gradients finite: True")

    # 8. Verify class-specific gradients
    assert not torch.allclose(
        gradients,
        other_gradients
    )

    print("\n6. Class-specific gradient verification")
    print("Target class:", predicted_class)
    print("Other class:", CLASS_NAMES[other_index])
    print("Gradients are different: True")

    # 9. Verify gradients mathematically
    expected_gradients = (
        model.classifier.weight[predicted_index]
        .detach()
        .view(1, 1024, 1, 1)
        / (7 * 7)
    ).expand_as(gradients)

    assert torch.allclose(
        gradients,
        expected_gradients,
        atol=1e-7,
        rtol=1e-5
    )

    print("\n7. Mathematical verification")
    print("Gradients match analytical calculation: True")

    # 10. Verify parameters remain unchanged
    for name, param in model.named_parameters():

        assert torch.equal(
            param.detach(),
            original_parameters[name]
        ), f"Parameter changed: {name}"

        assert param.grad is None

    print("\n8. Model safety verification")
    print("Model parameters unchanged: True")
    print("No parameter gradients accumulated: True")

    print("\n" + "=" * 60)
    print("ALL GRADIENT CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    test_gradcam_gradients()
