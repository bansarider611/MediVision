
from types import SimpleNamespace

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from database import Base

from services.database_service import (
    save_analysis,
    get_analyses,
    get_analysis_by_id,
    count_analyses,
    delete_analysis,
)


# Isolated in-memory test database
test_engine = create_engine("sqlite:///:memory:")

TestSession = sessionmaker(
    bind=test_engine,
    expire_on_commit=False,
)

Base.metadata.create_all(bind=test_engine)


# Synthetic test fixture, not a real AI prediction
def create_test_result(
    prediction="PNEUMONIA",
    confidence=0.95,
):
    return SimpleNamespace(
        prediction=prediction,
        confidence=confidence,
        probabilities=SimpleNamespace(
            NORMAL=0.05,
            PNEUMONIA=0.95,
        ),
        processing_time_ms=450.0,
        gradcam=SimpleNamespace(
            heatmap_available=True,
            width=1024,
            height=768,
        ),
    )


def run_tests():

    db = TestSession()

    try:
        print("=" * 55)
        print("MEDIVISION DATABASE SERVICE TESTS")
        print("=" * 55)

        # Test 1: Empty database
        assert count_analyses(db) == 0
        assert get_analyses(db) == []

        print("[PASS] 1. Empty database")

        # Test 2: Save analysis
        result = create_test_result()
        analysis = save_analysis(db, result)

        analysis_id = analysis.id

        assert analysis_id is not None
        assert analysis.prediction == "PNEUMONIA"
        assert analysis.confidence == 0.95
        assert analysis.created_at is not None
        assert count_analyses(db) == 1

        print("[PASS] 2. Save analysis")

        # Test 3: Retrieve by ID
        saved = get_analysis_by_id(db, analysis_id)

        assert saved is not None
        assert saved.id == analysis_id
        assert saved.normal_probability == 0.05
        assert saved.pneumonia_probability == 0.95
        assert saved.processing_time_ms == 450.0
        assert saved.heatmap_available is True
        assert saved.image_width == 1024
        assert saved.image_height == 768

        print("[PASS] 3. Retrieve analysis by ID")

        # Test 4: Retrieve history
        history = get_analyses(db)

        assert len(history) == 1
        assert history[0].id == analysis_id

        print("[PASS] 4. Retrieve history")

        # Test 5: Save multiple records
        second = save_analysis(db, create_test_result())
        third = save_analysis(db, create_test_result())

        assert count_analyses(db) == 3

        assert len({
            analysis_id,
            second.id,
            third.id,
        }) == 3

        print("[PASS] 5. Multiple unique records")

        # Test 6: Pagination
        first_page = get_analyses(db, skip=0, limit=2)
        second_page = get_analyses(db, skip=2, limit=2)

        assert len(first_page) == 2
        assert len(second_page) == 1

        assert not (
            {item.id for item in first_page}
            & {item.id for item in second_page}
        )

        print("[PASS] 6. Pagination")

        # Test 7: Missing analysis
        assert get_analysis_by_id(
            db, "non-existent-id"
        ) is None

        print("[PASS] 7. Missing analysis handling")

        # Test 8: Database validation and rollback
        invalid_result = create_test_result(
            confidence=1.5
        )

        try:
            save_analysis(db, invalid_result)

        except IntegrityError:
            assert count_analyses(db) == 3

        else:
            raise AssertionError(
                "Invalid confidence was accepted"
            )

        print("[PASS] 8. Invalid data rejected and rolled back")

        # Test 9: Delete analysis
        assert delete_analysis(db, analysis_id) is True
        assert get_analysis_by_id(db, analysis_id) is None
        assert count_analyses(db) == 2

        print("[PASS] 9. Delete analysis")

        # Test 10: Delete missing analysis
        assert delete_analysis(db, analysis_id) is False
        assert count_analyses(db) == 2

        print("[PASS] 10. Delete missing analysis")

        # Test 11: Invalid pagination
        for skip, limit in [(-1, 20), (0, 0), (0, 101)]:

            try:
                get_analyses(db, skip=skip, limit=limit)

            except ValueError:
                pass

            else:
                raise AssertionError(
                    "Invalid pagination accepted"
                )

        print("[PASS] 11. Invalid pagination rejected")

        # Test 12: Persistence across database sessions
        second_id = second.id

        db.close()

        with TestSession() as new_db:

            assert count_analyses(new_db) == 2

            assert get_analysis_by_id(
                new_db, second_id
            ) is not None

        print("[PASS] 12. Data retained across sessions")

        print("=" * 55)
        print("ALL 12 DATABASE TESTS PASSED")
        print("=" * 55)

    finally:
        db.close()
        test_engine.dispose()


if __name__ == "__main__":
    run_tests()
