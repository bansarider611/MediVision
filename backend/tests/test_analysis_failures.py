
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from main import app
from services.gradcam_service import GradCAMError


BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = (
    BASE_DIR
    / "dataset"
    / "chest_xray"
    / "test"
    / "NORMAL"
    / "IM-0010-0001.jpeg"
)


def run_tests():

    print("=" * 65)
    print("MEDIVISION - ANALYSIS API FAILURE TESTS")
    print("=" * 65)

    if not IMAGE_PATH.exists():
        raise FileNotFoundError(IMAGE_PATH)

    image_bytes = IMAGE_PATH.read_bytes()

    results = []

    def send_request(client):

        return client.post(
            "/analyze",
            files={
                "file": (
                    IMAGE_PATH.name,
                    image_bytes,
                    "image/jpeg"
                )
            }
        )

    def check_result(
        name,
        response,
        expected_status,
        expected_detail=None
    ):

        passed = response.status_code == expected_status

        if expected_detail is not None:
            passed = (
                passed
                and response.json().get("detail")
                == expected_detail
            )

        results.append(passed)

        print("\n" + "-" * 60)
        print(f"Test: {name}")
        print(f"Expected status: {expected_status}")
        print(f"Actual status: {response.status_code}")

        if response.status_code != 200:
            print(f"Response: {response.json()}")

        print(f"RESULT: {'PASS' if passed else 'FAIL'}")

    with TestClient(
        app,
        raise_server_exceptions=False
    ) as client:

        original_model = app.state.model

        # TEST 1: Model unavailable

        try:
            app.state.model = None

            response = send_request(client)

            check_result(
                "Model unavailable",
                response,
                503,
                "Prediction model is unavailable"
            )

        finally:
            app.state.model = original_model

        # TEST 2: Grad-CAM failure

        with patch(
            "routers.analysis.generate_gradcam",
            side_effect=GradCAMError(
                "Simulated Grad-CAM failure"
            )
        ):

            response = send_request(client)

            check_result(
                "Grad-CAM failure",
                response,
                500,
                "Unable to generate image explanation"
            )

        # TEST 3: Invalid analysis response

        buffer = BytesIO()

        Image.new(
            "RGB",
            (224, 224)
        ).save(buffer, format="PNG")

        png_bytes = buffer.getvalue()

        invalid_result = {
            "prediction": "INVALID_CLASS",
            "confidence": 0.95,
            "probabilities": {
                "NORMAL": 0.95,
                "PNEUMONIA": 0.05
            },
            "target_class": "NORMAL",
            "heatmap_available": True,
            "heatmap_png": png_bytes,
            "overlay_png": png_bytes,
            "width": 224,
            "height": 224,
            "alpha": 0.4
        }

        with patch(
            "routers.analysis.generate_gradcam",
            return_value=invalid_result
        ):

            response = send_request(client)

            check_result(
                "Invalid analysis response",
                response,
                500,
                "Invalid analysis response"
            )

        # TEST 4: Unexpected internal error

        with patch(
            "routers.analysis.generate_gradcam",
            side_effect=RuntimeError(
                "Simulated internal error"
            )
        ):

            response = send_request(client)

            check_result(
                "Unexpected internal error",
                response,
                500,
                "Unable to process analysis request"
            )

        # TEST 5: Recovery after failure

        response = send_request(client)

        check_result(
            "Recovery after failure",
            response,
            200
        )

        if response.status_code == 200:

            data = response.json()

            print(f"Prediction: {data['prediction']}")
            print(
                f"Confidence: "
                f"{data['confidence'] * 100:.2f}%"
            )
            print(
                "Heatmap available:",
                data["gradcam"]["heatmap_available"]
            )

    # FINAL SUMMARY

    total = len(results)
    passed = sum(results)
    failed = total - passed

    print("\n" + "=" * 65)
    print("FINAL FAILURE TEST SUMMARY")
    print("=" * 65)

    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed == 0:
        print("All analysis failure tests passed!")
    else:
        print("Some tests failed.")
        raise SystemExit(1)

    print("=" * 65)


if __name__ == "__main__":
    run_tests()
