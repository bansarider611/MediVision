
import csv
import math
import time
from pathlib import Path
from io import BytesIO

import torch
import numpy as np
import matplotlib.pyplot as plt

from PIL import Image

from services.model_loader import load_model
from services.image_validation import validate_image
from services.preprocessing import preprocess_image
from services.prediction_service import predict_image
from services.gradcam_service import generate_gradcam


BASE_DIR = Path(__file__).resolve().parents[1]

TEST_DIR = (
    BASE_DIR / "dataset" / "chest_xray" / "test"
)

OUTPUT_DIR = (
    BASE_DIR
    / "backend"
    / "gradcam"
    / "test_outputs"
    / "multiple"
)

TEST_IMAGES = {
    "NORMAL": [
        "NORMAL2-IM-0288-0001.jpeg",
        "IM-0036-0001.jpeg",
        "IM-0010-0001.jpeg",
        "NORMAL2-IM-0326-0001.jpeg",
        "NORMAL2-IM-0012-0001.jpeg"
    ],
    "PNEUMONIA": [
        "person141_bacteria_676.jpeg",
        "person138_bacteria_658.jpeg",
        "person123_bacteria_587.jpeg",
        "person92_bacteria_451.jpeg",
        "person119_bacteria_566.jpeg"
    ]
}


def verify_png(data, width, height):

    assert isinstance(data, bytes)
    assert len(data) > 0

    with Image.open(BytesIO(data)) as image:

        assert image.format == "PNG"
        assert image.mode == "RGB"
        assert image.size == (width, height)

        image.verify()


def test_gradcam_multiple():

    print("=" * 65)
    print("MEDIVISION - MULTIPLE IMAGE GRAD-CAM TEST")
    print("=" * 65)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # 1. Load model only once
    model = load_model()

    assert not model.training

    print("\n1. Model loaded successfully")
    print("Device:", next(model.parameters()).device)

    # Preserve complete model state
    original_state = {
        name: tensor.detach().clone()
        for name, tensor in model.state_dict().items()
    }

    results = []
    execution_times = []

    correct_predictions = 0
    available_heatmaps = 0
    total_images = 0

    # 2. Test both classes
    for actual_class, filenames in TEST_IMAGES.items():

        print("\n" + "-" * 65)
        print("Testing class:", actual_class)
        print("-" * 65)

        for filename in filenames:

            total_images += 1

            image_path = (
                TEST_DIR / actual_class / filename
            )

            assert image_path.is_file(), (
                f"Image not found: {image_path}"
            )

            contents = image_path.read_bytes()

            # 3. Validate image
            validate_image(
                filename=filename,
                content_type="image/jpeg",
                contents=contents
            )

            # 4. Baseline prediction
            baseline = predict_image(
                model,
                preprocess_image(contents)
            )

            # 5. Generate Grad-CAM
            start = time.perf_counter()

            result = generate_gradcam(
                model=model,
                contents=contents
            )

            elapsed = (
                time.perf_counter() - start
            ) * 1000

            execution_times.append(elapsed)

            # 6. Verify prediction consistency
            assert (
                result["prediction"]
                == baseline["prediction"]
            )

            assert math.isclose(
                result["confidence"],
                baseline["confidence"],
                abs_tol=1e-6
            )

            for class_name in baseline["probabilities"]:

                assert math.isclose(
                    result["probabilities"][class_name],
                    baseline["probabilities"][class_name],
                    abs_tol=1e-6
                )

            assert (
                result["target_class"]
                == result["prediction"]
            )

            assert math.isclose(
                sum(result["probabilities"].values()),
                1.0,
                abs_tol=1e-6
            )

            assert 0 <= result["confidence"] <= 1

            width = result["width"]
            height = result["height"]

            assert width > 0 and height > 0
            assert max(width, height) <= 1600

            # 7. Verify overlay PNG
            verify_png(
                result["overlay_png"],
                width,
                height
            )

            # 8. Verify heatmap PNG
            if result["heatmap_available"]:

                verify_png(
                    result["heatmap_png"],
                    width,
                    height
                )

                available_heatmaps += 1

            else:

                assert result["heatmap_png"] is None

            # 9. Check prediction correctness
            is_correct = (
                result["prediction"] == actual_class
            )

            if is_correct:
                correct_predictions += 1

            # 10. Save visualizations
            image_output_dir = (
                OUTPUT_DIR
                / actual_class
                / image_path.stem
            )

            image_output_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            overlay_path = (
                image_output_dir / "overlay.png"
            )

            overlay_path.write_bytes(
                result["overlay_png"]
            )

            if result["heatmap_available"]:

                (
                    image_output_dir / "heatmap.png"
                ).write_bytes(
                    result["heatmap_png"]
                )

            # 11. Record results
            results.append({
                "filename": filename,
                "actual_class": actual_class,
                "prediction": result["prediction"],
                "confidence": result["confidence"],
                "normal_probability":
                    result["probabilities"]["NORMAL"],
                "pneumonia_probability":
                    result["probabilities"]["PNEUMONIA"],
                "target_class": result["target_class"],
                "correct": is_correct,
                "heatmap_available":
                    result["heatmap_available"],
                "width": width,
                "height": height,
                "execution_time_ms": elapsed,
                "overlay_size_kb":
                    len(result["overlay_png"]) / 1024
            })

            print(f"\nImage {total_images}: {filename}")

            print("Actual:", actual_class)
            print("Predicted:", result["prediction"])

            print(
                f"Confidence: "
                f"{result['confidence'] * 100:.2f}%"
            )

            print("Correct prediction:", is_correct)
            print("Heatmap:", result["heatmap_available"])
            print(f"Dimensions: {width} x {height}")
            print(f"Execution time: {elapsed:.2f} ms")
            print("Prediction consistency: Passed")
            print("PNG verification: Passed")

    # 12. Verify model safety
    for name, tensor in model.state_dict().items():

        assert torch.equal(
            tensor,
            original_state[name]
        ), f"Model state changed: {name}"

    assert not model.training

    assert all(
        param.grad is None
        for param in model.parameters()
    )

    # 13. Save CSV report
    report_path = OUTPUT_DIR / "test_results.csv"

    with report_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    # 14. Create visualization gallery
    fig, axes = plt.subplots(
        5, 4,
        figsize=(16, 20)
    )

    for index, result in enumerate(results):

        row = index % 5

        col = (
            0 if result["actual_class"] == "NORMAL"
            else 2
        )

        image_path = (
            TEST_DIR
            / result["actual_class"]
            / result["filename"]
        )

        overlay_path = (
            OUTPUT_DIR
            / result["actual_class"]
            / image_path.stem
            / "overlay.png"
        )

        with Image.open(image_path) as image:
            original = np.array(image.convert("RGB"))

        with Image.open(overlay_path) as image:
            overlay = np.array(image.convert("RGB"))

        axes[row, col].imshow(original)

        axes[row, col].set_title(
            f"Actual: {result['actual_class']}",
            fontsize=10
        )

        axes[row, col + 1].imshow(overlay)

        status = (
            "Correct"
            if result["correct"]
            else "Incorrect"
        )

        axes[row, col + 1].set_title(
            f"{result['prediction']} | "
            f"{result['confidence'] * 100:.2f}%\n"
            f"{status}",
            color=(
                "green"
                if result["correct"]
                else "red"
            ),
            fontsize=10
        )

        axes[row, col].axis("off")
        axes[row, col + 1].axis("off")

    fig.suptitle(
        "MediVision - Grad-CAM Multi-Image Verification",
        fontsize=18
    )

    fig.text(
        0.5,
        0.015,
        "Educational use only - not a medical diagnosis",
        ha="center",
        fontsize=11
    )

    plt.tight_layout(
        rect=[0, 0.035, 1, 0.96]
    )

    gallery_path = OUTPUT_DIR / "comparison_gallery.png"

    fig.savefig(
        gallery_path,
        dpi=120,
        bbox_inches="tight"
    )

    plt.close(fig)

    with Image.open(gallery_path) as image:
        image.verify()

    # 15. Print final summary
    assert total_images == 10

    sample_accuracy = (
        correct_predictions / total_images * 100
    )

    print("\n" + "=" * 65)
    print("FINAL TEST SUMMARY")
    print("=" * 65)

    print("Total images:", total_images)
    print("Successful service tests:", len(results))
    print("Correct predictions:", correct_predictions)

    print(
        "Incorrect predictions:",
        total_images - correct_predictions
    )

    print(f"Sample accuracy: {sample_accuracy:.2f}%")

    print("Available heatmaps:", available_heatmaps)

    print(
        f"Average execution time: "
        f"{np.mean(execution_times):.2f} ms"
    )

    print(
        f"Median execution time: "
        f"{np.median(execution_times):.2f} ms"
    )

    print(
        f"Minimum execution time: "
        f"{min(execution_times):.2f} ms"
    )

    print(
        f"Maximum execution time: "
        f"{max(execution_times):.2f} ms"
    )

    print("Prediction consistency: Passed")
    print("PNG verification: Passed")
    print("Model parameters and buffers unchanged: True")
    print("Evaluation mode preserved: True")
    print("No parameter gradients accumulated: True")

    print("\nSaved report:", report_path)
    print("Saved gallery:", gallery_path)

    print("\n" + "=" * 65)
    print("ALL MULTIPLE IMAGE SERVICE CHECKS PASSED")
    print("=" * 65)


if __name__ == "__main__":
    test_gradcam_multiple()
