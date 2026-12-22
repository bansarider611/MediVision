import base64
import math
import time

from io import BytesIO
from pathlib import Path

import httpx
from PIL import Image


BASE_DIR = Path(__file__).resolve().parents[2]

BASE_URL = "http://127.0.0.1:8000"

DATASET_DIR = BASE_DIR / "dataset" / "chest_xray" / "test"

OUTPUT_DIR = (
    BASE_DIR
    / "backend"
    / "gradcam"
    / "test_outputs"
    / "api"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def verify_png(encoded_data, width, height, output_path):

    image_bytes = base64.b64decode(
        encoded_data,
        validate=True
    )

    with Image.open(BytesIO(image_bytes)) as image:

        assert image.format == "PNG"

        assert image.size == (width, height)

        image.verify()

    output_path.write_bytes(image_bytes)

    print(
        f"PNG verified: {output_path.name} | "
        f"{len(image_bytes) / 1024:.2f} KB"
    )


def test_valid_image(client, label, filename):

    image_path = DATASET_DIR / label / filename

    assert image_path.is_file(), (
        f"Image not found: {image_path}"
    )

    start = time.perf_counter()

    with image_path.open("rb") as file:

        response = client.post(
            "/analyze",
            files={
                "file": (
                    filename,
                    file,
                    "image/jpeg"
                )
            }
        )

    elapsed = (time.perf_counter() - start) * 1000

    assert response.status_code == 200, (
        f"Unexpected status: {response.status_code}"
    )

    data = response.json()

    prediction = data["prediction"]
    confidence = data["confidence"]
    probabilities = data["probabilities"]
    gradcam = data["gradcam"]

    # Prediction verification
    assert prediction in ["NORMAL", "PNEUMONIA"]

    assert 0 <= confidence <= 1

    assert all(
        0 <= value <= 1
        for value in probabilities.values()
    )

    assert math.isclose(
        sum(probabilities.values()),
        1.0,
        abs_tol=1e-6
    )

    assert math.isclose(
        confidence,
        probabilities[prediction],
        abs_tol=1e-6
    )

    # Grad-CAM verification
    assert gradcam["target_class"] == prediction

    assert gradcam["image_format"] == "PNG"

    assert 0 < gradcam["width"] <= 1600

    assert 0 < gradcam["height"] <= 1600

    assert 0 <= gradcam["alpha"] <= 1

    assert data["processing_time_ms"] >= 0

    assert data["disclaimer"]

    print("\n" + "-" * 60)
    print("Actual class:", label)
    print("Predicted class:", prediction)
    print(f"Confidence: {confidence * 100:.2f}%")
    print("Prediction correct:", prediction == label)
    print("HTTP status:", response.status_code)
    print("Heatmap available:", gradcam["heatmap_available"])
    print(
        "Dimensions:",
        gradcam["width"],
        "x",
        gradcam["height"]
    )
    print(f"API processing: {data['processing_time_ms']:.2f} ms")
    print(f"Total response time: {elapsed:.2f} ms")
    print(
        f"Response size: "
        f"{len(response.content) / 1024:.2f} KB"
    )

    # Verify and save heatmap
    if gradcam["heatmap_available"]:

        verify_png(
            gradcam["heatmap_base64"],
            gradcam["width"],
            gradcam["height"],
            OUTPUT_DIR / f"{label.lower()}_heatmap.png"
        )

    else:

        assert gradcam["heatmap_base64"] is None

    # Verify and save overlay
    verify_png(
        gradcam["overlay_base64"],
        gradcam["width"],
        gradcam["height"],
        OUTPUT_DIR / f"{label.lower()}_overlay.png"
    )

    print("RESULT: PASS")


def test_invalid_upload(
    client,
    name,
    filename,
    contents,
    content_type,
    expected_status
):

    response = client.post(
        "/analyze",
        files={
            "file": (
                filename,
                contents,
                content_type
            )
        }
    )

    print("\n" + "-" * 60)
    print("Test:", name)
    print("Expected status:", expected_status)
    print("Actual status:", response.status_code)

    assert response.status_code == expected_status

    print("Error:", response.json()["detail"])
    print("RESULT: PASS")


def main():

    print("=" * 65)
    print("MEDIVISION - ANALYSIS API INTEGRATION TESTS")
    print("=" * 65)

    with httpx.Client(
        base_url=BASE_URL,
        timeout=60.0
    ) as client:

        health = client.get("/")

        assert health.status_code == 200

        print("API server connected successfully!")

        # TEST 1: NORMAL image
        test_valid_image(
            client,
            "NORMAL",
            "IM-0010-0001.jpeg"
        )

        # TEST 2: PNEUMONIA image
        test_valid_image(
            client,
            "PNEUMONIA",
            "person123_bacteria_587.jpeg"
        )

        # TEST 3: Unsupported extension
        test_invalid_upload(
            client,
            "Unsupported extension",
            "document.pdf",
            b"Invalid file",
            "application/pdf",
            400
        )

        # TEST 4: Unsupported MIME type
        test_invalid_upload(
            client,
            "Unsupported MIME type",
            "image.jpg",
            b"Invalid file",
            "text/plain",
            415
        )

        # TEST 5: Empty image
        test_invalid_upload(
            client,
            "Empty image",
            "empty.jpg",
            b"",
            "image/jpeg",
            400
        )

        # TEST 6: Corrupted image
        test_invalid_upload(
            client,
            "Corrupted image",
            "corrupted.jpg",
            b"This is not an image",
            "image/jpeg",
            400
        )

        # TEST 7: Oversized image
        test_invalid_upload(
            client,
            "Oversized image",
            "large.jpg",
            b"0" * (5 * 1024 * 1024 + 1),
            "image/jpeg",
            413
        )

        # TEST 8: Missing file
        response = client.post("/analyze")

        assert response.status_code == 422

        print("\nMissing file: PASS")

    print("\n" + "=" * 65)
    print("FINAL TEST SUMMARY")
    print("=" * 65)
    print("Total tests: 8")
    print("Passed: 8")
    print("Failed: 0")
    print("All analysis API tests passed!")
    print("Images saved to:", OUTPUT_DIR)
    print("=" * 65)


if __name__ == "__main__":
    main()