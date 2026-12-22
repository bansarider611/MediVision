
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from models import Analysis
from schemas import AnalysisResponse


# ==============================
# Find Existing Duplicate Analysis
# ==============================

def find_duplicate_analysis(
    db: Session,
    image_hash: str,
    model_version: str,
) -> Analysis | None:

    statement = select(Analysis).where(
        Analysis.image_hash == image_hash,
        Analysis.model_version == model_version,
        Analysis.storage_key.is_not(None),
    )

    return db.scalars(statement).one_or_none()


# ==============================
# Save Completed Analysis
# ==============================

def save_analysis(
    db: Session,
    result: AnalysisResponse,
    *,
    analysis_id: str | None = None,
    image_hash: str | None = None,
    file_name: str | None = None,
    model_version: str | None = None,
    storage_key: str | None = None,
    original_format: str | None = None,
    gradcam_alpha: float | None = None,
) -> Analysis:

    analysis = Analysis(

        prediction=result.prediction,

        confidence=result.confidence,

        normal_probability=result.probabilities.NORMAL,

        pneumonia_probability=result.probabilities.PNEUMONIA,

        processing_time_ms=result.processing_time_ms,

        heatmap_available=result.gradcam.heatmap_available,

        image_width=result.gradcam.width,

        image_height=result.gradcam.height,

        image_hash=image_hash,

        file_name=file_name,

        model_version=model_version,

        storage_key=storage_key,

        original_format=original_format,

        gradcam_alpha=gradcam_alpha,
    )

    if analysis_id is not None:

        analysis.id = analysis_id

    try:

        db.add(analysis)

        db.flush()

        db.commit()

        return analysis

    except Exception:

        db.rollback()

        raise


# ==============================
# Retrieve Analysis History
# ==============================

def get_analyses(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> list[Analysis]:

    if skip < 0 or not 1 <= limit <= 100:

        raise ValueError(
            "Invalid pagination parameters"
        )

    statement = (

        select(Analysis)

        .order_by(
            Analysis.created_at.desc(),
            Analysis.id.desc(),
        )

        .offset(skip)

        .limit(limit)
    )

    return list(
        db.scalars(statement).all()
    )


# ==============================
# Retrieve Individual Analysis
# ==============================

def get_analysis_by_id(
    db: Session,
    analysis_id: str,
) -> Analysis | None:

    return db.get(
        Analysis,
        analysis_id
    )


# ==============================
# Count Saved Analyses
# ==============================

def count_analyses(db: Session) -> int:

    statement = (
        select(func.count())
        .select_from(Analysis)
    )

    return db.scalar(statement) or 0


# ==============================
# Delete Analysis Record
# ==============================

def delete_analysis(
    db: Session,
    analysis_id: str,
) -> bool:

    analysis = get_analysis_by_id(
        db,
        analysis_id
    )

    if analysis is None:

        return False

    try:

        db.delete(analysis)

        db.commit()

        return True

    except Exception:

        db.rollback()

        raise
