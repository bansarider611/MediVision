
import math
import time
import json
from pathlib import Path
from io import BytesIO

import numpy as np
import torch
import matplotlib.pyplot as plt

from PIL import Image

from services.model_loader import load_model
from services.image_validation import validate_image
from services.gradcam_service import generate_gradcam


BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = (
    BASE_DIR
    / "dataset"
    / "chest_xray"
    / "test"
    / "NORMAL"
    / "NORMAL2-IM-0288-0001.jpeg"
)

OUTPUT_DIR = (
    BASE_DIR
    / "backend"
    / "gradcam"
    / "test_outputs"
    / "error_analysis"
)


def decode_png(data):

    with Image.open(BytesIO(data)) as image:

        return np.array(image.convert("RGB"))


def test_gradcam_errors():

    print("=" * 65)
    print("MEDIVISION - GRAD-CAM ERROR ANALYSIS")
    print("=" * 65)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # 1. Load model and preserve state
    model = load_model()

    original_state = {
        name: tensor.detach().clone()
        for name, tensor in model.state_dict().items()
    }

    contents = IMAGE_PATH.read_bytes()

    validate_image(
        filename=IMAGE_PATH.name,
        content_type="image/jpeg",
        contents=contents
    )

    print("\n1. Image verification")
    print("Filename:", IMAGE_PATH.name)
    print("Actual dataset label: NORMAL")

    # 2. Explain predicted class
    start = time.perf_counter()

    predicted_result = generate_gradcam(
        model=model,
        contents=contents
    )

    predicted_time = (
        time.perf_counter() - start
    ) * 1000

    print("\n2. Predicted class explanation")
    print("Prediction:", predicted_result["prediction"])

    print(
        f"Confidence: "
        f"{predicted_result['confidence'] * 100:.2f}%"
    )

    print(
        "Target class:",
        predicted_result["target_class"]
    )

    assert predicted_result["prediction"] == "PNEUMONIA"

    # 3. Explain NORMAL class
    start = time.perf_counter()

    normal_result = generate_gradcam(
        model=model,
        contents=contents,
        target_class="NORMAL"
    )

    normal_time = (
        time.perf_counter() - start
    ) * 1000

    print("\n3. NORMAL class explanation")
    print("Prediction:", normal_result["prediction"])
    print("Target class:", normal_result["target_class"])

    print(
        f"NORMAL probability: "
        f"{normal_result['probabilities']['NORMAL'] * 100:.2f}%"
    )

    # 4. Explain PNEUMONIA class
    start = time.perf_counter()

    pneumonia_result = generate_gradcam(
        model=model,
        contents=contents,
        target_class="PNEUMONIA"
    )

    pneumonia_time = (
        time.perf_counter() - start
    ) * 1000

    print("\n4. PNEUMONIA class explanation")
    print("Prediction:", pneumonia_result["prediction"])
    print("Target class:", pneumonia_result["target_class"])

    print(
        f"PNEUMONIA probability: "
        f"{pneumonia_result['probabilities']['PNEUMONIA'] * 100:.2f}%"
    )

    # 5. Verify prediction consistency
    for result in [normal_result, pneumonia_result]:

        assert (
            result["prediction"]
            == predicted_result["prediction"]
        )

        assert math.isclose(
            result["confidence"],
            predicted_result["confidence"],
            abs_tol=1e-6
        )

        for class_name in ["NORMAL", "PNEUMONIA"]:

            assert math.isclose(
                result["probabilities"][class_name],
                predicted_result["probabilities"][class_name],
                abs_tol=1e-6
            )

    assert normal_result["target_class"] == "NORMAL"

    assert (
        pneumonia_result["target_class"]
        == "PNEUMONIA"
    )

    print("\n5. Prediction consistency")
    print("Prediction unchanged: True")
    print("Confidence unchanged: True")
    print("Probabilities unchanged: True")

    # 6. Decode overlays
    normal_overlay = decode_png(
        normal_result["overlay_png"]
    )

    pneumonia_overlay = decode_png(
        pneumonia_result["overlay_png"]
    )

    default_overlay = decode_png(
        predicted_result["overlay_png"]
    )

    assert np.array_equal(
        default_overlay,
        pneumonia_overlay
    )

    print("\n6. Default target verification")
    print("Default matches predicted class: True")

    # 7. Compare class-specific overlays
    difference = np.abs(
        normal_overlay.astype(np.float32)
        - pneumonia_overlay.astype(np.float32)
    )

    mean_difference = float(difference.mean())
    max_difference = float(difference.max())

    overlays_different = bool(
        not np.array_equal(
            normal_overlay,
            pneumonia_overlay
        )
    )

    print("\n7. Class-specific comparison")

    print(
        "NORMAL heatmap available:",
        normal_result["heatmap_available"]
    )

    print(
        "PNEUMONIA heatmap available:",
        pneumonia_result["heatmap_available"]
    )

    print(
        "Class overlays different:",
        overlays_different
    )

    print(
        f"Mean pixel difference: "
        f"{mean_difference:.4f}"
    )

    print(
        f"Maximum pixel difference: "
        f"{max_difference:.2f}"
    )

    # 8. Load original image
    with Image.open(BytesIO(contents)) as image:

        original = np.array(
            image.convert("RGB")
        )

    # 9. Save class-specific images
    for name, result in [
        ("normal", normal_result),
        ("pneumonia", pneumonia_result)
    ]:

        (
            OUTPUT_DIR / f"{name}_overlay.png"
        ).write_bytes(
            result["overlay_png"]
        )

        if result["heatmap_available"]:

            (
                OUTPUT_DIR / f"{name}_heatmap.png"
            ).write_bytes(
                result["heatmap_png"]
            )

    # 10. Create comparison figure
    fig, axes = plt.subplots(
        2, 3,
        figsize=(16, 10)
    )

    for row, (class_name, result, overlay) in enumerate([
        ("NORMAL", normal_result, normal_overlay),
        ("PNEUMONIA", pneumonia_result, pneumonia_overlay)
    ]):

        axes[row, 0].imshow(original)

        axes[row, 0].set_title(
            "Original X-ray\nActual label: NORMAL"
        )

        if result["heatmap_available"]:

            heatmap = decode_png(
                result["heatmap_png"]
            )

            axes[row, 1].imshow(heatmap)

            axes[row, 1].set_title(
                f"{class_name} heatmap"
            )

        else:

            axes[row, 1].text(
                0.5, 0.5,
                "No spatial heatmap available",
                ha="center",
                va="center"
            )

        axes[row, 2].imshow(overlay)

        probability = (
            result["probabilities"][class_name]
            * 100
        )

        axes[row, 2].set_title(
            f"{class_name} explanation\n"
            f"Class score: {probability:.2f}%"
        )

        for ax in axes[row]:
            ax.axis("off")

    fig.suptitle(
        "MediVision - False Positive Error Analysis\n"
        "Actual: NORMAL | Predicted: PNEUMONIA",
        fontsize=17,
        color="darkred"
    )

    fig.text(
        0.5, 0.02,
        "Independently normalized class explanations. "
        "Educational use only - not a medical diagnosis.",
        ha="center",
        fontsize=10
    )

    plt.tight_layout(
        rect=[0, 0.05, 1, 0.92]
    )

    comparison_path = (
        OUTPUT_DIR / "class_comparison.png"
    )

    fig.savefig(
        comparison_path,
        dpi=130,
        bbox_inches="tight"
    )

    plt.close(fig)

    # 11. Calculate probability margin
    probabilities = predicted_result["probabilities"]

    probability_margin = abs(
        probabilities["PNEUMONIA"]
        - probabilities["NORMAL"]
    )

    print("\n8. Probability analysis")

    print(
        f"NORMAL: "
        f"{probabilities['NORMAL'] * 100:.2f}%"
    )

    print(
        f"PNEUMONIA: "
        f"{probabilities['PNEUMONIA'] * 100:.2f}%"
    )

    print(
        f"Probability margin: "
        f"{probability_margin * 100:.2f} percentage points"
    )

    # 12. Verify model safety
    for name, tensor in model.state_dict().items():

        assert torch.equal(
            tensor,
            original_state[name]
        )

    assert not model.training

    assert all(
        param.grad is None
        for param in model.parameters()
    )

    print("\n9. Model safety")
    print("Model state unchanged: True")
    print("No parameter gradients accumulated: True")

    # 13. Save error analysis report
    report = {
        "filename": IMAGE_PATH.name,
        "actual_class": "NORMAL",
        "predicted_class": predicted_result["prediction"],
        "error_type": "FALSE_POSITIVE",
        "confidence": predicted_result["confidence"],
        "probabilities": probabilities,
        "probability_margin": probability_margin,
        "normal_heatmap_available":
            normal_result["heatmap_available"],
        "pneumonia_heatmap_available":
            pneumonia_result["heatmap_available"],
        "class_overlays_different": overlays_different,
        "mean_pixel_difference": mean_difference,
        "maximum_pixel_difference": max_difference,
        "prediction_consistency": True,
        "model_state_unchanged": True,
        "execution_times_ms": {
            "default": predicted_time,
            "normal": normal_time,
            "pneumonia": pneumonia_time
        }
    }

    report_path = OUTPUT_DIR / "error_report.json"

    report_path.write_text(
        json.dumps(
            report,
            indent=4,
            allow_nan=False
        ),
        encoding="utf-8"
    )

    # 14. Verify saved images
    for path in OUTPUT_DIR.glob("*.png"):

        with Image.open(path) as image:
            image.verify()

    print("\n10. Performance")

    print(f"Default target: {predicted_time:.2f} ms")
    print(f"NORMAL target: {normal_time:.2f} ms")
    print(f"PNEUMONIA target: {pneumonia_time:.2f} ms")

    print("\n11. Saved outputs")

    for path in sorted(OUTPUT_DIR.iterdir()):

        print(
            path.name,
            f"- {path.stat().st_size / 1024:.2f} KB"
        )

    print("\n" + "=" * 65)
    print("ALL ERROR ANALYSIS CHECKS PASSED")
    print("=" * 65)


if __name__ == "__main__":
    test_gradcam_errors()
