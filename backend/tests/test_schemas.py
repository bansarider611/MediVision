from copy import deepcopy

from pydantic import ValidationError

from schemas import PredictionResponse


def test_schemas():

    valid_data = {
        "prediction": "PNEUMONIA",
        "confidence": 0.85,
        "probabilities": {
            "NORMAL": 0.15,
            "PNEUMONIA": 0.85
        }
    }

    print("=" * 60)
    print("MEDIVISION RESPONSE SCHEMA TEST")
    print("=" * 60)

    # Test valid response
    response = PredictionResponse(**valid_data)

    print("\nValid response:")
    print(response.model_dump_json(indent=4))
    print("PASS: Valid response accepted")

    passed = 1

    # Test invalid responses
    test_cases = [
        (
            "Invalid class name",
            {"prediction": "UNKNOWN"}
        ),
        (
            "Confidence greater than 1",
            {"confidence": 1.5}
        ),
        (
            "Negative confidence",
            {"confidence": -0.2}
        ),
        (
            "Invalid probability range",
            {
                "probabilities": {
                    "NORMAL": -0.2,
                    "PNEUMONIA": 1.2
                }
            }
        ),
        (
            "Incorrect probability sum",
            {
                "probabilities": {
                    "NORMAL": 0.3,
                    "PNEUMONIA": 0.9
                }
            }
        ),
        (
            "Incorrect predicted class",
            {"prediction": "NORMAL"}
        ),
        (
            "Incorrect confidence",
            {"confidence": 0.60}
        ),
        (
            "Unexpected field",
            {"diagnosis": "PNEUMONIA"}
        ),
        (
            "Non-finite confidence",
            {"confidence": float("nan")}
        )
    ]

    for name, changes in test_cases:

        data = deepcopy(valid_data)
        data.update(changes)

        try:
            PredictionResponse(**data)

        except ValidationError as error:

            print(f"\nPASS: {name}")

            print(
                "Reason:",
                error.errors()[0]["msg"]
            )

            passed += 1

        else:
            raise AssertionError(
                f"FAIL: {name} was accepted"
            )

    # Test missing required field
    missing_data = deepcopy(valid_data)
    del missing_data["confidence"]

    try:
        PredictionResponse(**missing_data)

    except ValidationError:
        print("\nPASS: Missing confidence rejected")
        passed += 1

    else:
        raise AssertionError(
            "Missing confidence was accepted"
        )

    # Test equal probabilities
    tie_response = PredictionResponse(
        prediction="NORMAL",
        confidence=0.5,
        probabilities={
            "NORMAL": 0.5,
            "PNEUMONIA": 0.5
        }
    )

    assert tie_response.prediction == "NORMAL"

    print("\nPASS: Equal probabilities handled")
    passed += 1

    print("\n" + "=" * 60)
    print(f"TOTAL TESTS PASSED: {passed}/12")
    print("ALL SCHEMA TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    test_schemas()