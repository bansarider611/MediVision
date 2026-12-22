
import time
import math

from pathlib import Path
from io import BytesIO

import numpy as np
from PIL import Image

from services.model_loader import load_model
from services.image_validation import validate_image
from services.preprocessing import preprocess_image
from services.prediction_service import predict_image
from services.gradcam_service import generate_gradcam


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


def test_gradcam_service():

    print("=" * 60)
    print("MEDIVISION - GRAD-CAM SERVICE TEST")
    print("=" * 60)

    model = load_model()

    contents = IMAGE_PATH.read_bytes()

    validate_image(
        filename=IMAGE_PATH.name,
        content_type="image/jpeg",
        contents=contents
    )

    print("\n1. Image validation passed")

    # Baseline prediction
    baseline = predict_image(
        model,
        preprocess_image(contents)
    )

    # Generate Grad-CAM
    start = time.perf_counter()

    result = generate_gradcam(
        model=model,
        contents=contents
    )

    elapsed = time.perf_counter() - start

    print("\n2. Grad-CAM service result")

    print("Prediction:", result["prediction"])
    print(f"Confidence: {result['confidence'] * 100:.2f}%")
    print("Probabilities:", result["probabilities"])
    print("Target class:", result["target_class"])
    print("Heatmap available:", result["heatmap_available"])
    print("Width:", result["width"])
    print("Height:", result["height"])
    print("Alpha:", result["alpha"])

    # Prediction consistency
    assert result["prediction"] == baseline["prediction"]

    assert math.isclose(
        result["confidence"],
        baseline["confidence"],
        abs_tol=1e-6
    )

    for name, probability in baseline["probabilities"].items():

        assert math.isclose(
            result["probabilities"][name],
            probability,
            abs_tol=1e-6
        )

    print("\n3. Prediction consistency")
    print("Matches prediction service: True")

    # Verify PNG outputs
    assert result["heatmap_available"]

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    for key in ["heatmap_png", "overlay_png"]:

        data = result[key]

        assert isinstance(data, bytes)
        assert len(data) > 0

        with Image.open(BytesIO(data)) as image:

            assert image.format == "PNG"

            assert image.size == (
                result["width"],
                result["height"]
            )

            image.verify()

        output_path = OUTPUT_DIR / f"service_{key}.png"

        output_path.write_bytes(data)

        print(
            key,
            f"- {len(data) / 1024:.2f} KB"
        )

    # Compare with Step 7 visualization
    previous_path = OUTPUT_DIR / "overlay.png"

    if previous_path.is_file():

        with Image.open(previous_path) as image:
            previous = np.array(image.convert("RGB"))

        with Image.open(BytesIO(result["overlay_png"])) as image:
            current = np.array(image.convert("RGB"))

        assert previous.shape == current.shape

        difference = np.abs(
            previous.astype(np.int16)
            - current.astype(np.int16)
        )

        print("\n4. Previous implementation comparison")
        print("Maximum pixel difference:", difference.max())
        print("Mean pixel difference:", difference.mean())

        assert difference.max() <= 2

        print("Visualization equivalence: True")

    else:

        print("\n4. Previous overlay unavailable")
        print("Equivalence comparison skipped")

    # Verify model remains usable
    assert not model.training

    assert all(
        param.grad is None
        for param in model.parameters()
    )

    print("\n5. Model safety")
    print("Evaluation mode preserved: True")
    print("No parameter gradients accumulated: True")

    print("\n6. Performance")
    print(f"Service execution time: {elapsed:.3f}s")

    print("\n" + "=" * 60)
    print("ALL GRAD-CAM SERVICE CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    test_gradcam_service()
