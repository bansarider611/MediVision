
import time
from pathlib import Path
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor

import torch
import numpy as np

from PIL import Image, UnidentifiedImageError

from services.model_loader import load_model
from services.gradcam_service import (
    generate_gradcam,
    normalize_cam,
    create_overlay,
    GradCAMError
)


BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = (
    BASE_DIR
    / "dataset"
    / "chest_xray"
    / "test"
    / "PNEUMONIA"
    / "person123_bacteria_587.jpeg"
)

REPEAT_COUNT = 10

passed = 0
failed = 0


def run_test(name, function):

    global passed, failed

    try:

        function()

        passed += 1

        print(f"[PASS] {name}")

    except Exception as error:

        failed += 1

        print(f"[FAIL] {name}: {error!r}")


def expect_error(function, expected_error):

    try:

        function()

    except expected_error:

        return

    raise AssertionError(
        "Expected exception was not raised"
    )


def decode_png(data):

    with Image.open(BytesIO(data)) as image:

        return np.array(image.convert("RGB"))


def count_hooks(model):

    return sum(
        len(module._forward_hooks)
        + len(module._forward_pre_hooks)
        + len(module._backward_hooks)
        for module in model.modules()
    )


def test_gradcam_edge_cases():

    print("=" * 65)
    print("MEDIVISION - GRAD-CAM EDGE CASE TESTING")
    print("=" * 65)

    model = load_model()

    contents = IMAGE_PATH.read_bytes()

    original_state = {
        name: tensor.detach().clone()
        for name, tensor in model.state_dict().items()
    }

    initial_hooks = count_hooks(model)

    baseline = generate_gradcam(
        model,
        contents
    )

    print("\nModel loaded successfully")
    print("Device:", next(model.parameters()).device)
    print("Initial hooks:", initial_hooks)

    # SECTION A: Invalid inputs

    print("\nA. INVALID INPUT TESTS")
    print("-" * 65)

    run_test(
        "Empty image rejected",
        lambda: expect_error(
            lambda: generate_gradcam(model, b""),
            GradCAMError
        )
    )

    run_test(
        "Invalid image bytes rejected",
        lambda: expect_error(
            lambda: generate_gradcam(
                model,
                b"not an image"
            ),
            UnidentifiedImageError
        )
    )

    run_test(
        "Invalid target class rejected",
        lambda: expect_error(
            lambda: generate_gradcam(
                model,
                contents,
                target_class="INVALID"
            ),
            GradCAMError
        )
    )

    for alpha in [
        -0.1,
        1.1,
        float("nan"),
        float("inf")
    ]:

        run_test(
            f"Invalid alpha {alpha} rejected",
            lambda alpha=alpha: expect_error(
                lambda: generate_gradcam(
                    model,
                    contents,
                    alpha=alpha
                ),
                GradCAMError
            )
        )

    # SECTION B: Model execution modes

    print("\nB. MODEL EXECUTION MODE TESTS")
    print("-" * 65)

    def test_training_mode():

        model.train()

        try:

            expect_error(
                lambda: generate_gradcam(
                    model,
                    contents
                ),
                GradCAMError
            )

        finally:

            model.eval()

    run_test(
        "Training mode rejected",
        test_training_mode
    )

    def test_inference_mode():

        with torch.inference_mode():

            expect_error(
                lambda: generate_gradcam(
                    model,
                    contents
                ),
                GradCAMError
            )

    run_test(
        "Inference mode rejected",
        test_inference_mode
    )

    def test_no_grad_mode():

        with torch.no_grad():

            result = generate_gradcam(
                model,
                contents
            )

        assert (
            result["prediction"]
            == baseline["prediction"]
        )

        assert (
            result["overlay_png"]
            == baseline["overlay_png"]
        )

    run_test(
        "Grad-CAM works inside no_grad",
        test_no_grad_mode
    )

    # SECTION C: Heatmap edge cases

    print("\nC. HEATMAP EDGE CASES")
    print("-" * 65)

    def test_zero_cam():

        cam = torch.zeros(1, 7, 7)

        normalized = normalize_cam(cam)

        assert torch.equal(
            normalized,
            torch.zeros_like(cam)
        )

    run_test(
        "Zero CAM handled correctly",
        test_zero_cam
    )

    def test_constant_cam():

        cam = torch.full((1, 7, 7), 5.0)

        normalized = normalize_cam(cam)

        assert torch.isfinite(normalized).all()

        assert torch.count_nonzero(
            normalized
        ).item() == 0

    run_test(
        "Constant CAM handled correctly",
        test_constant_cam
    )

    run_test(
        "NaN CAM rejected",
        lambda: expect_error(
            lambda: normalize_cam(
                torch.full(
                    (1, 7, 7),
                    float("nan")
                )
            ),
            GradCAMError
        )
    )

    run_test(
        "Infinite CAM rejected",
        lambda: expect_error(
            lambda: normalize_cam(
                torch.full(
                    (1, 7, 7),
                    float("inf")
                )
            ),
            GradCAMError
        )
    )

    # SECTION D: Overlay edge cases

    print("\nD. OVERLAY TESTS")
    print("-" * 65)

    original = np.full(
        (100, 100, 3),
        120,
        dtype=np.uint8
    )

    colored = np.full(
        (100, 100, 3),
        200,
        dtype=np.uint8
    )

    heatmap = np.ones(
        (100, 100),
        dtype=np.float32
    )

    def test_alpha_zero():

        overlay = create_overlay(
            original,
            colored,
            heatmap,
            alpha=0
        )

        assert np.array_equal(
            overlay,
            original
        )

    run_test(
        "Alpha 0 preserves original",
        test_alpha_zero
    )

    def test_alpha_one():

        overlay = create_overlay(
            original,
            colored,
            heatmap,
            alpha=1
        )

        assert np.array_equal(
            overlay,
            colored
        )

    run_test(
        "Alpha 1 returns colored heatmap",
        test_alpha_one
    )

    def test_empty_overlay():

        empty_heatmap = np.zeros(
            (100, 100),
            dtype=np.float32
        )

        overlay = create_overlay(
            original,
            colored,
            empty_heatmap,
            alpha=0.4
        )

        assert np.array_equal(
            overlay,
            original
        )

    run_test(
        "Empty heatmap preserves original",
        test_empty_overlay
    )

    run_test(
        "Mismatched image dimensions rejected",
        lambda: expect_error(
            lambda: create_overlay(
                original,
                colored[:50],
                heatmap
            ),
            GradCAMError
        )
    )

    # SECTION E: Repeated requests

    print("\nE. REPEATED REQUEST TESTS")
    print("-" * 65)

    execution_times = []

    def test_repeated_requests():

        for index in range(REPEAT_COUNT):

            start = time.perf_counter()

            result = generate_gradcam(
                model,
                contents
            )

            elapsed = (
                time.perf_counter() - start
            ) * 1000

            execution_times.append(elapsed)

            assert (
                result["prediction"]
                == baseline["prediction"]
            )

            assert np.isclose(
                result["confidence"],
                baseline["confidence"],
                atol=1e-6,
                rtol=0
            )

            assert np.array_equal(
                decode_png(result["overlay_png"]),
                decode_png(baseline["overlay_png"])
            )

            print(
                f"Request {index + 1}: "
                f"{elapsed:.2f} ms"
            )

    run_test(
        "10 repeated requests consistent",
        test_repeated_requests
    )

    # SECTION F: Concurrent requests

    print("\nF. CONCURRENT REQUEST TESTS")
    print("-" * 65)

    def test_concurrent_requests():

        targets = [
            "NORMAL",
            "PNEUMONIA",
            "NORMAL",
            "PNEUMONIA"
        ]

        expected = {
            target: generate_gradcam(
                model,
                contents,
                target_class=target
            )
            for target in set(targets)
        }

        def process(target):

            return generate_gradcam(
                model,
                contents,
                target_class=target
            )

        start = time.perf_counter()

        with ThreadPoolExecutor(
            max_workers=2
        ) as executor:

            results = list(
                executor.map(process, targets)
            )

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        for target, result in zip(
            targets,
            results
        ):

            assert result["target_class"] == target

            assert (
                result["prediction"]
                == baseline["prediction"]
            )

            assert np.array_equal(
                decode_png(result["overlay_png"]),
                decode_png(
                    expected[target]["overlay_png"]
                )
            )

        print("Concurrent requests: 4")
        print("Worker threads: 2")
        print(f"Total wall time: {elapsed:.2f} ms")

    run_test(
        "Concurrent explanations remain independent",
        test_concurrent_requests
    )

    # SECTION G: Model safety and cleanup

    print("\nG. MODEL SAFETY AND CLEANUP")
    print("-" * 65)

    def test_model_state():

        for name, tensor in model.state_dict().items():

            assert torch.equal(
                tensor,
                original_state[name]
            ), f"Changed state: {name}"

    run_test(
        "Parameters and buffers unchanged",
        test_model_state
    )

    def test_no_gradients():

        assert all(
            parameter.grad is None
            for parameter in model.parameters()
        )

    run_test(
        "No parameter gradients accumulated",
        test_no_gradients
    )

    def test_eval_mode():

        assert all(
            not module.training
            for module in model.modules()
        )

    run_test(
        "Evaluation mode preserved",
        test_eval_mode
    )

    def test_hook_cleanup():

        assert count_hooks(model) == initial_hooks

        print("Final hooks:", count_hooks(model))

    run_test(
        "No additional hooks remaining",
        test_hook_cleanup
    )

    # SECTION H: Recovery after invalid requests

    print("\nH. RECOVERY TEST")
    print("-" * 65)

    def test_recovery():

        result = generate_gradcam(
            model,
            contents
        )

        assert (
            result["prediction"]
            == baseline["prediction"]
        )

        assert np.array_equal(
            decode_png(result["overlay_png"]),
            decode_png(baseline["overlay_png"])
        )

    run_test(
        "Service remains usable after errors",
        test_recovery
    )

    # SECTION I: Performance summary

    print("\nI. PERFORMANCE SUMMARY")
    print("-" * 65)

    if execution_times:

        print(
            f"Average: "
            f"{np.mean(execution_times):.2f} ms"
        )

        print(
            f"Median: "
            f"{np.median(execution_times):.2f} ms"
        )

        print(
            f"Minimum: "
            f"{min(execution_times):.2f} ms"
        )

        print(
            f"Maximum: "
            f"{max(execution_times):.2f} ms"
        )

        print(
            f"95th percentile: "
            f"{np.percentile(execution_times, 95):.2f} ms"
        )

    # FINAL SUMMARY

    print("\n" + "=" * 65)
    print("FINAL EDGE CASE TEST SUMMARY")
    print("=" * 65)

    print("Total tests:", passed + failed)
    print("Passed:", passed)
    print("Failed:", failed)

    if failed == 0:

        print("\nALL EDGE CASE CHECKS PASSED")

    else:

        print("\nSOME EDGE CASE CHECKS FAILED")

    print("=" * 65)

    if failed:

        raise SystemExit(1)


if __name__ == "__main__":

    test_gradcam_edge_cases()
