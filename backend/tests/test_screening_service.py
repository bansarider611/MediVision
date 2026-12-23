
from pathlib import Path
from unittest.mock import patch

from services.detector_service import load_detector
from services.screening_service import screen_image


ROOT = Path(__file__).resolve().parents[2]

DATASET = ROOT / "dataset" / "chest_xray" / "test"

OOD_DATASET = ROOT / "dataset" / "ood_test"


def main():

    print("=" * 60)
    print("MEDIVISION COMBINED SCREENING TEST")
    print("=" * 60)

    detector = load_detector()

    print("Detector loaded successfully")

    # Test 1: Unsupported image stops pipeline

    with patch(
        "services.screening_service.detect_chest_xray",
        return_value={"accepted": False}
    ):
        with patch(
            "services.screening_service.assess_image_quality"
        ) as quality_mock:

            result = screen_image(detector, b"test")

            assert result["accepted"] is False

            assert result["status"] == "UNSUPPORTED_IMAGE"

            assert result["quality"] is None

            quality_mock.assert_not_called()

    print("Test 1: Unsupported image rejection PASSED")

    # Test 2: Quality failure stops pipeline

    with patch(
        "services.screening_service.detect_chest_xray",
        return_value={"accepted": True}
    ):
        with patch(
            "services.screening_service.assess_image_quality",
            return_value={
                "quality_passed": False,
                "rejection_reasons": ["Low sharpness"]
            }
        ):

            result = screen_image(detector, b"test")

            assert result["accepted"] is False

            assert result["status"] == "LOW_IMAGE_QUALITY"

            assert "Low sharpness" in result[
                "rejection_reasons"
            ]

    print("Test 2: Quality rejection PASSED")

    # Test 3: Both stages passed

    with patch(
        "services.screening_service.detect_chest_xray",
        return_value={"accepted": True}
    ):
        with patch(
            "services.screening_service.assess_image_quality",
            return_value={
                "quality_passed": True,
                "rejection_reasons": []
            }
        ):

            result = screen_image(detector, b"test")

            assert result["accepted"] is True

            assert result["status"] == "ACCEPTED"

    print("Test 3: Successful screening PASSED")

    # Test 4: Detector failure must not bypass screening

    with patch(
        "services.screening_service.detect_chest_xray",
        side_effect=RuntimeError("Detector failure")
    ):
        try:
            screen_image(detector, b"test")
        except RuntimeError:
            pass
        else:
            raise AssertionError(
                "Detector failure bypassed screening"
            )

    print("Test 4: Detector failure handling PASSED")

    # Test 5: Quality failure must not bypass screening

    with patch(
        "services.screening_service.detect_chest_xray",
        return_value={"accepted": True}
    ):
        with patch(
            "services.screening_service.assess_image_quality",
            side_effect=RuntimeError("Quality service failure")
        ):
            try:
                screen_image(detector, b"test")
            except RuntimeError:
                pass
            else:
                raise AssertionError(
                    "Quality failure bypassed screening"
                )

    print("Test 5: Quality failure handling PASSED")

    print("\nALL 5 AUTOMATED TESTS PASSED")

    # Real chest X-rays

    print("\nREAL CHEST X-RAY SCREENING")
    print("-" * 60)

    total_chest = 0
    accepted_chest = 0

    for label in ["NORMAL", "PNEUMONIA"]:

        paths = sorted(
            (DATASET / label).glob("*.jpeg")
        )[:10]

        assert len(paths) == 10

        for path in paths:

            result = screen_image(
                detector,
                path.read_bytes()
            )

            total_chest += 1
            accepted_chest += int(result["accepted"])

            print(
                f"{path.name} | "
                f"{result['status']} | "
                f"{result['rejection_reasons']}"
            )

    # Unsupported images

    print("\nUNSUPPORTED IMAGE SCREENING")
    print("-" * 60)

    total_invalid = 0
    rejected_invalid = 0

    for path in sorted(OOD_DATASET.rglob("*")):

        if not path.is_file():
            continue

        if path.suffix.lower() not in {
            ".jpg", ".jpeg", ".png"
        }:
            continue

        result = screen_image(
            detector,
            path.read_bytes()
        )

        total_invalid += 1

        rejected_invalid += int(
            not result["accepted"]
        )

        print(
            f"{path.parent.name}/{path.name} | "
            f"{result['status']}"
        )

    assert total_invalid >= 20

    print("\nFINAL SCREENING RESULTS")
    print("=" * 60)

    print(
        f"Chest X-rays accepted: "
        f"{accepted_chest}/{total_chest}"
    )

    print(
        f"Unsupported images rejected: "
        f"{rejected_invalid}/{total_invalid}"
    )

    assert rejected_invalid == total_invalid, (
        "An unsupported challenge image passed screening"
    )

    print("\nCOMBINED SCREENING TEST COMPLETED")


if __name__ == "__main__":
    main()
