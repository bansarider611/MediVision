
import torch
import torch.nn.functional as F
from services.model_loader import load_model, MODEL_PATH


def test_gradcam_setup():

    print("=" * 60)
    print("MEDIVISION - GRAD-CAM SETUP VERIFICATION")
    print("=" * 60)

    # 1. Verify checkpoint
    assert MODEL_PATH.is_file(), "Checkpoint not found"

    size_mb = MODEL_PATH.stat().st_size / (1024 ** 2)

    print("\n1. Checkpoint verification")
    print("Path:", MODEL_PATH)
    print(f"Size: {size_mb:.2f} MiB")

    # 2. Load trained model
    model = load_model()

    device = next(model.parameters()).device

    print("\n2. Model verification")
    print("Model:", type(model).__name__)
    print("Device:", device)
    print("Training mode:", model.training)
    print("Classifier:", model.classifier)

    assert not model.training
    assert model.classifier.in_features == 1024
    assert model.classifier.out_features == 2

    # 3. Verify target layer
    target_layer = model.features.norm5

    print("\n3. Target layer verification")
    print("Target layer: model.features.norm5")
    print("Layer type:", type(target_layer).__name__)
    print("Layer details:", target_layer)

    assert target_layer.num_features == 1024

    # 4. Create dummy input
    torch.manual_seed(42)

    image_tensor = torch.randn(
        1, 3, 224, 224,
        device=device
    )

    print("\n4. Input verification")
    print("Input shape:", image_tensor.shape)
    print("Input dtype:", image_tensor.dtype)

    # 5. Inspect feature extractor
    with torch.no_grad():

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

        original_logits = model(image_tensor)

    print("\n5. Tensor shape verification")
    print("Feature maps:", features.shape)
    print("Activations:", activations.shape)
    print("After GAP:", pooled.shape)
    print("After flatten:", flattened.shape)
    print("Output logits:", logits.shape)

    # 6. Verify expected shapes
    assert features.shape == (1, 1024, 7, 7)
    assert activations.shape == (1, 1024, 7, 7)
    assert pooled.shape == (1, 1024, 1, 1)
    assert flattened.shape == (1, 1024)
    assert logits.shape == (1, 2)

    # 7. Verify numerical correctness
    assert torch.isfinite(features).all()
    assert torch.isfinite(logits).all()

    assert torch.allclose(
        logits,
        original_logits,
        atol=1e-6,
        rtol=1e-5
    ), "Forward pass mismatch"

    print("\n6. Numerical verification")
    print("Feature values finite: True")
    print("Logit values finite: True")
    print("Forward pass matches original model: True")

    print("\n" + "=" * 60)
    print("ALL GRAD-CAM SETUP CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    test_gradcam_setup()
