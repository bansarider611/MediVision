
from pathlib import Path
from io import BytesIO

from PIL import Image

from services.image_quality import (
    assess_image_quality,
    check_quality,
    ImageQualityError
)


ROOT = Path(__file__).resolve().parents[2]

DATASET = ROOT / "dataset" / "chest_xray" / "test"


def main():

    print("=" * 60)
    print("MEDIVISION IMAGE QUALITY TEST")
    print("=" * 60)

    # Test 1: Valid quality metrics
    metrics = {
        "blur_score": 500,
        "contrast": 60,
        "flat_region_ratio": 0.10,
        "edge_density": 0.10
    }

    assert check_quality(metrics) == []
    print("Test 1: Valid metrics PASSED")

    # Test 2: Low sharpness
    assert "Low sharpness" in check_quality({
        **metrics, "blur_score": 20
    })
    print("Test 2: Low sharpness PASSED")

    # Test 3: Excessive high-frequency detail
    assert "Excessive high-frequency detail" in check_quality({
        **metrics, "blur_score": 15000
    })
    print("Test 3: Excessive noise indicator PASSED")

    # Test 4: Large flat region
    assert "Large flat central region" in check_quality({
        **metrics, "flat_region_ratio": 0.80
    })
    print("Test 4: Flat region PASSED")

    # Test 5: Low edge density
    assert "Insufficient structural detail" in check_quality({
        **metrics, "edge_density": 0.001
    })
    print("Test 5: Low edge density PASSED")

    # Test 6: High edge density
    assert "Excessive edge density" in check_quality({
        **metrics, "edge_density": 0.40
    })
    print("Test 6: High edge density PASSED")

    # Test 7: Completely blank image
    buffer = BytesIO()

    Image.new(
        "L", (224, 224), 128
    ).save(buffer, format="PNG")

    result = assess_image_quality(buffer.getvalue())

    assert result["quality_passed"] is False
    print("Test 7: Blank image PASSED")

    # Test 8: Invalid image bytes
    try:
        assess_image_quality(b"not an image")
    except ImageQualityError:
        print("Test 8: Invalid image bytes PASSED")
    else:
        raise AssertionError("Invalid bytes were accepted")

    # Test 9: Empty image bytes
    try:
        assess_image_quality(b"")
    except ImageQualityError:
        print("Test 9: Empty image bytes PASSED")
    else:
        raise AssertionError("Empty bytes were accepted")

    print("\nALL 9 AUTOMATED TESTS PASSED")

    # Real image smoke testing
    print("\nREAL CHEST X-RAY TEST")
    print("-" * 60)

    for label in ["NORMAL", "PNEUMONIA"]:

        paths = sorted(
            (DATASET / label).glob("*.jpeg")
        )[:5]

        if not paths:
            raise FileNotFoundError(
                f"No test images found for {label}"
            )

        for path in paths:

            result = assess_image_quality(
                path.read_bytes()
            )

            print(f"\nImage: {path.name}")
            print(f"Label: {label}")
            print(f"Passed: {result['quality_passed']}")
            print(f"Metrics: {result['metrics']}")
            print(f"Reasons: {result['rejection_reasons']}")

    print("\nREAL IMAGE SMOKE TEST COMPLETED")


if __name__ == "__main__":
    main()
