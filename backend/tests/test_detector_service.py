
from pathlib import Path
from io import BytesIO

import torch
from PIL import Image

from services.detector_service import (
    load_detector,
    detect_chest_xray,
    DetectorError
)


ROOT = Path(__file__).resolve().parents[2]

DATASET = ROOT / "dataset" / "chest_xray" / "test"

OOD_DATASET = ROOT / "dataset" / "ood_test"


def main():

    print("=" * 60)
    print("MEDIVISION DETECTOR SERVICE TEST")
    print("=" * 60)

    model = load_detector()

    assert not model.training
    print("Test 1: Detector loading PASSED")

    # Test output shape

    with torch.inference_mode():
        output = model(torch.zeros(1, 3, 224, 224))

    assert output.shape == (1, 2)

    print("Test 2: Output shape PASSED")

    # Test invalid bytes

    try:
        detect_chest_xray(model, b"invalid image")
    except DetectorError:
        print("Test 3: Invalid bytes PASSED")
    else:
        raise AssertionError("Invalid bytes accepted")

    # Test empty bytes

    try:
        detect_chest_xray(model, b"")
    except DetectorError:
        print("Test 4: Empty bytes PASSED")
    else:
        raise AssertionError("Empty bytes accepted")

    # Test blank image

    buffer = BytesIO()

    Image.new(
        "RGB", (224, 224), (128, 128, 128)
    ).save(buffer, format="PNG")

    result = detect_chest_xray(
        model,
        buffer.getvalue()
    )

    assert result["accepted"] is False

    print("Test 5: Blank image rejection PASSED")

    assert abs(
        result["chest_probability"] +
        result["invalid_probability"] - 1
    ) < 1e-6

    print("Test 6: Probability validation PASSED")

    print("\nALL 6 AUTOMATED TESTS PASSED")

    # Real chest X-rays

    print("\nREAL CHEST X-RAY TEST")
    print("-" * 60)

    total_chest = 0
    accepted_chest = 0

    for label in ["NORMAL", "PNEUMONIA"]:

        paths = sorted(
            (DATASET / label).glob("*.jpeg")
        )[:5]

        if len(paths) != 5:
            raise RuntimeError(
                f"Expected 5 images for {label}"
            )

        for path in paths:

            result = detect_chest_xray(
                model,
                path.read_bytes()
            )

            total_chest += 1
            accepted_chest += int(result["accepted"])

            print(
                f"{path.name} | "
                f"{result['prediction']} | "
                f"Chest score: "
                f"{result['chest_probability']:.6f}"
            )

    # Unsupported images

    print("\nUNSUPPORTED IMAGE TEST")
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

        result = detect_chest_xray(
            model,
            path.read_bytes()
        )

        total_invalid += 1
        rejected_invalid += int(
            not result["accepted"]
        )

        print(
            f"{path.name} | "
            f"{result['prediction']} | "
            f"Chest score: "
            f"{result['chest_probability']:.6f}"
        )

    print("\nFINAL RESULTS")
    print("=" * 60)

    print(
        f"Chest images accepted: "
        f"{accepted_chest}/{total_chest}"
    )

    print(
        f"Unsupported images rejected: "
        f"{rejected_invalid}/{total_invalid}"
    )

    if total_invalid == 0:
        print("WARNING: No unsupported images found")

    print("\nDETECTOR SERVICE TEST COMPLETED")


if __name__ == "__main__":
    main()
