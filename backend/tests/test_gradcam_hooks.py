
import torch
import torch.nn.functional as F

from services.model_loader import load_model


def test_gradcam_hooks():

    print("=" * 60)
    print("MEDIVISION - FORWARD HOOK VERIFICATION")
    print("=" * 60)

    # 1. Load trained model
    model = load_model()
    device = next(model.parameters()).device

    target_layer = model.features.norm5

    print("\n1. Model loaded successfully")
    print("Device:", device)
    print("Target layer: model.features.norm5")

    # 2. Storage for captured activations
    captured = {
        "activations": None,
        "call_count": 0
    }

    # 3. Define forward hook
    def forward_hook(module, inputs, output):

        captured["activations"] = output.detach().clone()
        captured["call_count"] += 1

        print("\nForward hook executed!")
        print("Layer:", type(module).__name__)
        print("Captured shape:", output.shape)

    # 4. Prepare dummy input
    torch.manual_seed(42)

    image_tensor = torch.randn(
        1, 3, 224, 224,
        device=device
    )

    # 5. Get baseline output without hook
    with torch.no_grad():
        baseline_logits = model(image_tensor)
        expected_features = model.features(image_tensor)

    # 6. Register hook
    handle = target_layer.register_forward_hook(
        forward_hook
    )

    print("\n2. Forward hook registered")

    try:

        # 7. Execute forward pass
        with torch.no_grad():
            logits = model(image_tensor)

        activations = captured["activations"]

        # 8. Verify captured activations
        assert activations is not None
        assert captured["call_count"] == 1
        assert activations.shape == (1, 1024, 7, 7)
        assert torch.isfinite(activations).all()

        assert torch.allclose(
            activations,
            expected_features,
            atol=1e-6,
            rtol=1e-5
        )

        print("\n3. Activation verification")
        print("Shape:", activations.shape)
        print("Data type:", activations.dtype)
        print("Total values:", activations.numel())
        print("Minimum:", activations.min().item())
        print("Maximum:", activations.max().item())
        print("Mean:", activations.mean().item())
        print("Hook call count:", captured["call_count"])
        print("Matches feature extractor: True")

        # 9. Inspect post-ReLU activations
        relu_activations = F.relu(
            activations,
            inplace=False
        )

        assert (relu_activations >= 0).all()

        print("\n4. ReLU verification")
        print("Shape:", relu_activations.shape)
        print("Minimum:", relu_activations.min().item())
        print("Maximum:", relu_activations.max().item())

        # 10. Verify prediction is unchanged
        assert torch.allclose(
            baseline_logits,
            logits,
            atol=1e-6,
            rtol=1e-5
        )

        print("\n5. Prediction verification")
        print("Baseline logits:", baseline_logits)
        print("Logits with hook:", logits)
        print("Prediction unchanged: True")

    finally:

        # 11. Remove hook safely
        handle.remove()
        print("\n6. Forward hook removed")

    # 12. Verify hook cleanup
    previous_count = captured["call_count"]

    with torch.no_grad():
        final_logits = model(image_tensor)

    assert captured["call_count"] == previous_count

    assert torch.allclose(
        final_logits,
        baseline_logits,
        atol=1e-6,
        rtol=1e-5
    )

    print("Hook cleanup verified: True")
    print("Final prediction unchanged: True")

    print("\n" + "=" * 60)
    print("ALL FORWARD HOOK CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    test_gradcam_hooks()
