import json
import math
import time
import random
import logging
from pathlib import Path

from services.model_loader import load_model
from services.preprocessing import preprocess_image
from services.prediction_service import predict_image


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


# Configuration
BASE_DIR = Path(__file__).resolve().parents[1]

TEST_DIR = BASE_DIR / "dataset" / "chest_xray" / "test"

CLASS_NAMES = ["NORMAL", "PNEUMONIA"]

SAMPLES_PER_CLASS = 5

RANDOM_SEED = 42


def verify_prediction(result):

    # Verify response structure
    assert set(result.keys()) == {
        "prediction",
        "confidence",
        "probabilities"
    }

    prediction = result["prediction"]
    confidence = result["confidence"]
    probabilities = result["probabilities"]

    # Verify class names
    assert prediction in CLASS_NAMES
    assert set(probabilities.keys()) == set(CLASS_NAMES)

    # Verify confidence
    assert math.isfinite(confidence)
    assert 0 <= confidence <= 1

    # Verify probabilities
    for probability in probabilities.values():

        assert math.isfinite(probability)
        assert 0 <= probability <= 1

    # Verify probability sum
    assert math.isclose(
        sum(probabilities.values()),
        1.0,
        abs_tol=1e-6
    )

    # Verify predicted class
    expected_class = max(
        CLASS_NAMES,
        key=lambda name: probabilities[name]
    )

    assert prediction == expected_class

    # Verify confidence matches prediction
    assert math.isclose(
        confidence,
        probabilities[prediction],
        abs_tol=1e-6
    )

    # Verify JSON serialization
    json.dumps(result, allow_nan=False)


def test_prediction_service():

    print("=" * 65)
    print("MEDIVISION REAL IMAGE PREDICTION TEST")
    print("=" * 65)

    rng = random.Random(RANDOM_SEED)

    # Step 1: Load model once
    start_time = time.perf_counter()

    model = load_model()

    loading_time = time.perf_counter() - start_time

    print(f"\nModel loading time: {loading_time:.3f} seconds")

    total_images = 0
    correct_predictions = 0

    preprocessing_times = []
    inference_times = []

    # Step 2: Process images from each class
    for actual_class in CLASS_NAMES:

        class_dir = TEST_DIR / actual_class

        image_paths = sorted([
            path
            for path in class_dir.iterdir()
            if path.is_file()
            and path.suffix.lower() in {
                ".jpg", ".jpeg", ".png"
            }
        ])

        assert len(image_paths) >= SAMPLES_PER_CLASS

        selected_images = rng.sample(
            image_paths,
            SAMPLES_PER_CLASS
        )

        print("\n" + "=" * 65)
        print(f"TESTING {actual_class} IMAGES")
        print("=" * 65)

        class_correct = 0

        for index, image_path in enumerate(
            selected_images,
            start=1
        ):

            # Step 3: Read image bytes
            image_bytes = image_path.read_bytes()

            # Step 4: Preprocess image
            start_time = time.perf_counter()

            image_tensor = preprocess_image(image_bytes)

            preprocessing_time = (
                time.perf_counter() - start_time
            )

            # Step 5: Generate prediction
            start_time = time.perf_counter()

            result = predict_image(
                model,
                image_tensor
            )

            inference_time = (
                time.perf_counter() - start_time
            )

            # Step 6: Verify prediction structure
            verify_prediction(result)

            # Step 7: Compare with actual label
            predicted_class = result["prediction"]

            is_correct = predicted_class == actual_class

            total_images += 1

            if is_correct:
                correct_predictions += 1
                class_correct += 1

            preprocessing_times.append(
                preprocessing_time
            )

            inference_times.append(
                inference_time
            )

            # Step 8: Display results
            print(f"\nImage {index}: {image_path.name}")
            print("-" * 65)

            print("Actual class:", actual_class)
            print("Predicted class:", predicted_class)

            print(
                f"Confidence: "
                f"{result['confidence'] * 100:.2f}%"
            )

            print(
                f"NORMAL probability: "
                f"{result['probabilities']['NORMAL'] * 100:.2f}%"
            )

            print(
                f"PNEUMONIA probability: "
                f"{result['probabilities']['PNEUMONIA'] * 100:.2f}%"
            )

            print("Tensor shape:", image_tensor.shape)

            print(
                f"Preprocessing time: "
                f"{preprocessing_time * 1000:.2f} ms"
            )

            print(
                f"Inference time: "
                f"{inference_time * 1000:.2f} ms"
            )

            print(
                "Result:",
                "CORRECT" if is_correct else "INCORRECT"
            )

            print("Output validation: PASSED")

        print(
            f"\n{actual_class} correct predictions: "
            f"{class_correct}/{SAMPLES_PER_CLASS}"
        )

    # Step 9: Calculate summary
    sample_accuracy = (
        correct_predictions / total_images
    ) * 100

    avg_preprocessing = (
        sum(preprocessing_times)
        / len(preprocessing_times)
    )

    avg_inference = (
        sum(inference_times)
        / len(inference_times)
    )

    assert total_images == (
        len(CLASS_NAMES) * SAMPLES_PER_CLASS
    )

    print("\n" + "=" * 65)
    print("FINAL TEST SUMMARY")
    print("=" * 65)

    print("Total images tested:", total_images)
    print("Correct predictions:", correct_predictions)

    print(
        "Incorrect predictions:",
        total_images - correct_predictions
    )

    print(f"Sample accuracy: {sample_accuracy:.2f}%")

    print(
        f"Average preprocessing time: "
        f"{avg_preprocessing * 1000:.2f} ms"
    )

    print(
        f"Average inference time: "
        f"{avg_inference * 1000:.2f} ms"
    )

    print(
        f"Average preprocessing + inference time: "
        f"{(avg_preprocessing + avg_inference) * 1000:.2f} ms"
    )

    print("\n" + "=" * 65)
    print("ALL PREDICTION PIPELINE TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    test_prediction_service()