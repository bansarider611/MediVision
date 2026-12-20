import time
import logging

import torch

from services.model_loader import load_model


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def test_model_loader():

    print("=" * 60)
    print("MEDIVISION MODEL LOADER TEST")
    print("=" * 60)

    # Step 1: Load trained model
    start_time = time.perf_counter()

    model = load_model()

    loading_time = time.perf_counter() - start_time

    # Step 2: Verify model configuration
    device = next(model.parameters()).device

    total_params = sum(
        p.numel() for p in model.parameters()
    )

    trainable_params = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    frozen_params = total_params - trainable_params

    print("\nMODEL INFORMATION")
    print("-" * 60)

    print("Model:", model.__class__.__name__)
    print("Device:", device)
    print("Classifier:", model.classifier)
    print("Total parameters:", f"{total_params:,}")
    print("Trainable parameters:", f"{trainable_params:,}")
    print("Frozen parameters:", f"{frozen_params:,}")
    print("Evaluation mode:", not model.training)
    print(f"Model loading time: {loading_time:.3f} seconds")

    # Step 3: Create dummy input
    torch.manual_seed(42)

    dummy_input = torch.randn(
        1, 3, 224, 224,
        device=device
    )

    # Step 4: Perform inference
    start_time = time.perf_counter()

    with torch.inference_mode():

        logits = model(dummy_input)

        probabilities = torch.softmax(
            logits,
            dim=1
        )

    inference_time = time.perf_counter() - start_time

    print("\nFORWARD PASS RESULTS")
    print("-" * 60)

    print("Input shape:", dummy_input.shape)
    print("Output shape:", logits.shape)
    print("Logits:", logits)
    print("Probabilities:", probabilities)
    print("Probability sum:", probabilities.sum().item())
    print("Gradient tracking:", logits.requires_grad)
    print(f"Inference time: {inference_time:.3f} seconds")

    # Step 5: Verify all conditions
    assert device.type == "cpu"
    assert total_params == 6955906
    assert trainable_params == 2050
    assert frozen_params == 6953856
    assert not model.training

    assert all(
        not module.training
        for module in model.modules()
    )

    assert dummy_input.shape == (1, 3, 224, 224)
    assert logits.shape == (1, 2)

    assert torch.isfinite(logits).all()
    assert torch.isfinite(probabilities).all()

    assert (
        (probabilities >= 0) &
        (probabilities <= 1)
    ).all()

    assert torch.allclose(
        probabilities.sum(dim=1),
        torch.ones(1, device=device),
        atol=1e-6,
        rtol=0
    )

    assert not logits.requires_grad

    print("\n" + "=" * 60)
    print("ALL MODEL LOADER TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    test_model_loader()