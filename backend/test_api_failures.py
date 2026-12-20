from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app

from services.prediction_service import PredictionError


BASE_DIR = Path(__file__).resolve().parents[1]

IMAGE_PATH = (
    BASE_DIR
    / "dataset"
    / "chest_xray"
    / "test"
    / "NORMAL"
    / "IM-0010-0001.jpeg"
)


def run_failure_tests():

    print("=" * 65)
    print("MEDIVISION INTERNAL FAILURE TESTS")
    print("=" * 65)

    assert IMAGE_PATH.is_file(), "Test image missing"

    image_bytes = IMAGE_PATH.read_bytes()

    passed = 0

    def send_request(client):

        return client.post(
            "/predict",
            files={
                "file": (
                    IMAGE_PATH.name,
                    image_bytes,
                    "image/jpeg"
                )
            }
        )

    def verify_error(response, status, message):

        assert response.status_code == status, (
            f"Expected {status}, "
            f"received {response.status_code}"
        )

        assert response.json() == {
            "detail": message
        }

        print("Expected status:", status)
        print("Actual status:", response.status_code)
        print("Response:", response.json())
        print("RESULT: PASS")

    with TestClient(app) as client:

        # Test 1: Model unavailable

        print("\nTest 1: Model unavailable")

        original_model = app.state.model

        try:

            app.state.model = None

            response = send_request(client)

            verify_error(
                response,
                503,
                "Prediction model is unavailable"
            )

            passed += 1

        finally:

            app.state.model = original_model

        # Test 2: Custom PredictionError

        print("\nTest 2: Custom prediction failure")

        with patch(
            "routers.prediction.predict_image",
            side_effect=PredictionError(
                "Simulated model failure"
            )
        ):

            response = send_request(client)

            verify_error(
                response,
                500,
                "Unable to generate prediction"
            )

            passed += 1

        # Test 3: Invalid prediction response

        print("\nTest 3: Invalid prediction response")

        invalid_result = {
            "prediction": "NORMAL",
            "confidence": 0.95,
            "probabilities": {
                "NORMAL": 0.20,
                "PNEUMONIA": 0.80
            }
        }

        with patch(
            "routers.prediction.predict_image",
            return_value=invalid_result
        ):

            response = send_request(client)

            verify_error(
                response,
                500,
                "Invalid prediction response"
            )

            passed += 1

        # Test 4: Unexpected runtime exception

        print("\nTest 4: Unexpected runtime exception")

        with patch(
            "routers.prediction.predict_image",
            side_effect=RuntimeError(
                "Simulated internal runtime error"
            )
        ):

            response = send_request(client)

            verify_error(
                response,
                500,
                "Unable to process prediction request"
            )

            passed += 1

        # Recovery verification

        print("\nRecovery test: Normal prediction")

        response = send_request(client)

        assert response.status_code == 200

        print("Actual status:", response.status_code)
        print("Prediction:", response.json()["prediction"])
        print("RESULT: PASS")

    # Verify lifespan shutdown

    assert app.state.model is None

    print("\n" + "=" * 65)
    print("FINAL FAILURE TEST SUMMARY")
    print("=" * 65)

    print(f"Failure scenarios passed: {passed}/4")
    print("Recovery test: PASSED")
    print("Lifespan cleanup: PASSED")

    assert passed == 4

    print("ALL INTERNAL FAILURE TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":

    run_failure_tests()