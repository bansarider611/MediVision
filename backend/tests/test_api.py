import math
from pathlib import Path

import httpx


BASE_URL = "http://127.0.0.1:8000"

BASE_DIR = Path(__file__).resolve().parents[2]

TEST_DIR = BASE_DIR / "dataset" / "chest_xray" / "test"

NORMAL_IMAGE = (
    TEST_DIR / "NORMAL" / "IM-0010-0001.jpeg"
)

PNEUMONIA_IMAGE = (
    TEST_DIR / "PNEUMONIA" / "person138_bacteria_658.jpeg"
)

MAX_FILE_SIZE = 5 * 1024 * 1024


def verify_prediction(data):

    assert data["prediction"] in [
        "NORMAL",
        "PNEUMONIA"
    ]

    confidence = data["confidence"]

    normal = data["probabilities"]["NORMAL"]

    pneumonia = data["probabilities"]["PNEUMONIA"]

    assert 0 <= confidence <= 1
    assert 0 <= normal <= 1
    assert 0 <= pneumonia <= 1

    assert math.isclose(
        normal + pneumonia,
        1.0,
        abs_tol=1e-6
    )

    expected_class = (
        "NORMAL"
        if normal >= pneumonia
        else "PNEUMONIA"
    )

    assert data["prediction"] == expected_class

    assert math.isclose(
        confidence,
        max(normal, pneumonia),
        abs_tol=1e-6
    )


def run_tests():

    print("=" * 65)
    print("MEDIVISION API INTEGRATION TESTS")
    print("=" * 65)

    assert NORMAL_IMAGE.is_file(), "Normal image missing"

    assert PNEUMONIA_IMAGE.is_file(), "Pneumonia image missing"

    normal_bytes = NORMAL_IMAGE.read_bytes()

    pneumonia_bytes = PNEUMONIA_IMAGE.read_bytes()

    passed = 0
    failed = 0

    test_cases = [
        (
            "Valid NORMAL image",
            NORMAL_IMAGE.name,
            normal_bytes,
            "image/jpeg",
            200
        ),
        (
            "Valid PNEUMONIA image",
            PNEUMONIA_IMAGE.name,
            pneumonia_bytes,
            "image/jpeg",
            200
        ),
        (
            "Unsupported file extension",
            "image.txt",
            normal_bytes,
            "image/jpeg",
            400
        ),
        (
            "Unsupported MIME type",
            "image.jpeg",
            normal_bytes,
            "text/plain",
            415
        ),
        (
            "Empty image",
            "empty.jpeg",
            b"",
            "image/jpeg",
            400
        ),
        (
            "Corrupted image",
            "corrupted.jpeg",
            b"This is not a valid image",
            "image/jpeg",
            400
        ),
        (
            "Oversized image",
            "large.jpeg",
            b"x" * (MAX_FILE_SIZE + 1),
            "image/jpeg",
            413
        ),
        (
            "Extension and format mismatch",
            "image.png",
            normal_bytes,
            "image/jpeg",
            400
        ),
        (
            "MIME and format mismatch",
            "image.jpeg",
            normal_bytes,
            "image/png",
            415
        )
    ]

    with httpx.Client(
        base_url=BASE_URL,
        timeout=30.0
    ) as client:

        # Tests 1-9: Prediction requests

        for index, test in enumerate(test_cases, start=1):

            name, filename, contents, mime, expected = test

            print(f"\nTest {index}: {name}")

            try:

                response = client.post(
                    "/predict",
                    files={
                        "file": (
                            filename,
                            contents,
                            mime
                        )
                    }
                )

                print("Expected status:", expected)
                print("Actual status:", response.status_code)

                assert response.status_code == expected

                data = response.json()

                if expected == 200:

                    verify_prediction(data)

                    print("Prediction:", data["prediction"])

                    print(
                        "Confidence:",
                        f"{data['confidence'] * 100:.2f}%"
                    )

                    print(
                        "Response time:",
                        f"{response.elapsed.total_seconds() * 1000:.2f} ms"
                    )

                else:

                    assert isinstance(data["detail"], str)

                    print("Error:", data["detail"])

                print("RESULT: PASS")

                passed += 1

            except Exception as error:

                print("RESULT: FAIL")
                print("Reason:", repr(error))

                failed += 1

        # Test 10: Missing uploaded file

        print("\nTest 10: Missing uploaded file")

        try:

            response = client.post("/predict")

            assert response.status_code == 422

            print("Actual status:", response.status_code)
            print("RESULT: PASS")

            passed += 1

        except Exception as error:

            print("RESULT: FAIL")
            print("Reason:", repr(error))

            failed += 1

        # Test 11: Health endpoint

        print("\nTest 11: Health endpoint")

        try:

            response = client.get("/")

            assert response.status_code == 200

            assert response.json()["status"] == "active"

            print("Response:", response.json())
            print("RESULT: PASS")

            passed += 1

        except Exception as error:

            print("RESULT: FAIL")
            print("Reason:", repr(error))

            failed += 1

        # Test 12: Existing upload endpoint

        print("\nTest 12: Existing upload endpoint")

        try:

            response = client.post(
                "/upload",
                files={
                    "file": (
                        NORMAL_IMAGE.name,
                        normal_bytes,
                        "image/jpeg"
                    )
                }
            )

            assert response.status_code == 200

            data = response.json()

            assert data["status"] == "success"

            assert data["preprocessing"]["tensor_shape"] == [
                1, 3, 224, 224
            ]

            assert data["preprocessing"]["data_type"] == (
                "torch.float32"
            )

            print("Upload status:", data["status"])

            print(
                "Tensor shape:",
                data["preprocessing"]["tensor_shape"]
            )

            print("RESULT: PASS")

            passed += 1

        except Exception as error:

            print("RESULT: FAIL")
            print("Reason:", repr(error))

            failed += 1

    # Final summary

    total = passed + failed

    print("\n" + "=" * 65)
    print("FINAL API TEST SUMMARY")
    print("=" * 65)

    print("Total tests:", total)
    print("Passed:", passed)
    print("Failed:", failed)

    print(
        f"Success rate: {passed / total * 100:.2f}%"
    )

    if failed == 0:

        print("ALL API INTEGRATION TESTS PASSED!")

    else:

        raise AssertionError(
            f"{failed} API tests failed"
        )

    print("=" * 65)


if __name__ == "__main__":

    run_tests()