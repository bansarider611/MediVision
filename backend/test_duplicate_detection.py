
from types import SimpleNamespace
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from database import Base

from services.database_service import (
    save_analysis,
    find_duplicate_analysis,
    count_analyses,
)

from services.storage_service import (
    calculate_image_hash,
)

from services.model_version import (
    get_model_version,
)


passed = 0


def check(condition, name):

    global passed

    assert condition, name

    passed += 1

    print(f"PASSED: {name}")


# ==============================
# Isolated Test Database
# ==============================

engine = create_engine(
    "sqlite:///:memory:"
)

TestSession = sessionmaker(
    bind=engine,
    expire_on_commit=False
)

Base.metadata.create_all(bind=engine)


# ==============================
# Synthetic Prediction Result
# ==============================

result = SimpleNamespace(

    prediction="PNEUMONIA",

    confidence=0.95,

    probabilities=SimpleNamespace(
        NORMAL=0.05,
        PNEUMONIA=0.95,
    ),

    processing_time_ms=500.0,

    gradcam=SimpleNamespace(
        heatmap_available=True,
        width=1024,
        height=768,
    ),
)


# ==============================
# Test Image Hashes
# ==============================

image_hash = calculate_image_hash(
    b"synthetic-image-one"
)

different_hash = calculate_image_hash(
    b"synthetic-image-two"
)

model_version = get_model_version()


check(
    model_version.startswith("densenet121-v1-"),
    "Model version generated"
)

check(
    model_version == get_model_version(),
    "Model version is deterministic"
)


def save_record(db, hash_value, version):

    record_id = str(uuid4())

    return save_analysis(

        db,

        result,

        analysis_id=record_id,

        image_hash=hash_value,

        file_name="test.jpeg",

        model_version=version,

        storage_key=record_id,

        original_format="JPEG",

        gradcam_alpha=0.4,
    )


with TestSession() as db:

    # Test 3: No duplicate initially.

    check(
        find_duplicate_analysis(
            db,
            image_hash,
            model_version
        ) is None,
        "New image has no duplicate"
    )

    # Test 4: Save first analysis.

    first = save_record(
        db,
        image_hash,
        model_version
    )

    check(
        count_analyses(db) == 1,
        "First analysis saved"
    )

    # Test 5: Find duplicate.

    duplicate = find_duplicate_analysis(
        db,
        image_hash,
        model_version
    )

    check(
        duplicate is not None
        and duplicate.id == first.id,
        "Identical image and model detected"
    )

    # Test 6: Different image.

    check(
        find_duplicate_analysis(
            db,
            different_hash,
            model_version
        ) is None,
        "Different image is not a duplicate"
    )

    # Test 7: Different model version.

    check(
        find_duplicate_analysis(
            db,
            image_hash,
            "densenet121-v2-test"
        ) is None,
        "Different model version is not a duplicate"
    )

    # Test 8: Unique database index.

    try:

        save_record(
            db,
            image_hash,
            model_version
        )

    except IntegrityError:

        check(
            True,
            "Database rejects duplicate insertion"
        )

    else:

        raise AssertionError(
            "Duplicate insertion was accepted"
        )

    # Test 9: Rollback.

    check(
        count_analyses(db) == 1,
        "Rollback preserves original record"
    )

    # Test 10: Different image can be saved.

    save_record(
        db,
        different_hash,
        model_version
    )

    check(
        count_analyses(db) == 2,
        "Different image saved successfully"
    )

    # Test 11: New model version can be saved.

    save_record(
        db,
        image_hash,
        "densenet121-v2-test"
    )

    check(
        count_analyses(db) == 3,
        "New model version saved successfully"
    )

    # Test 12: Legacy records remain supported.

    legacy = save_analysis(
        db,
        result
    )

    check(
        legacy.image_hash is None
        and legacy.storage_key is None
        and count_analyses(db) == 4,
        "Legacy metadata-only record supported"
    )


engine.dispose()


print("\n" + "=" * 50)

print(f"Duplicate detection tests passed: {passed}/12")

print("=" * 50)
