
import logging

from uuid import UUID
from typing import Literal

from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    Response,
    Query,
)

from sqlalchemy.exc import SQLAlchemyError

from database import SessionLocal
from models import Analysis

from schemas import (
    AnalysisResponse,
    HistoryResponse,
    HistoryListResponse,
    DeleteAnalysisResponse,
)

from services.database_service import (
    get_analyses,
    get_analysis_by_id,
    count_analyses,
    delete_analysis,
)

from services.storage_service import (
    get_image_path,
    read_image,
    delete_analysis_images,
    StorageError,
)

from services.persistent_analysis_service import (
    restore_saved_analysis,
    analysis_lock,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/history",
    tags=["Analysis History"]
)


# ==============================
# Availability Checks
# ==============================

def ensure_history_enabled(request: Request):

    if not getattr(
        request.app.state,
        "history_enabled",
        False
    ):

        raise HTTPException(
            status_code=503,
            detail="Persistent history is disabled"
        )


def ensure_image_storage_enabled(request: Request):

    ensure_history_enabled(request)

    if not getattr(
        request.app.state,
        "image_storage_enabled",
        False
    ):

        raise HTTPException(
            status_code=503,
            detail="Persistent image storage is disabled"
        )


# ==============================
# Check Stored Images
# ==============================

def images_exist(record: Analysis) -> bool:

    if not record.storage_key:
        return False

    try:

        get_image_path(
            record.storage_key,
            "original",
            record.original_format
        )

        get_image_path(
            record.storage_key,
            "thumbnail"
        )

        get_image_path(
            record.storage_key,
            "overlay"
        )

        if record.heatmap_available:

            get_image_path(
                record.storage_key,
                "heatmap"
            )

        return True

    except (StorageError, OSError):

        return False


# ==============================
# Serialize Database Record
# ==============================

def serialize_analysis(
    record: Analysis,
    storage_enabled: bool = False,
) -> HistoryResponse:

    available = (
        storage_enabled
        and images_exist(record)
    )

    return HistoryResponse(

        id=record.id,

        prediction=record.prediction,

        confidence=record.confidence,

        probabilities={
            "NORMAL": record.normal_probability,
            "PNEUMONIA": record.pneumonia_probability,
        },

        processing_time_ms=record.processing_time_ms,

        heatmap_available=record.heatmap_available,

        image_width=record.image_width,

        image_height=record.image_height,

        created_at=record.created_at,

        file_name=(
            record.file_name
            if storage_enabled
            else None
        ),

        images_available=available,

        thumbnail_url=(
            f"/history/{record.id}/images/thumbnail"
            if available
            else None
        ),
    )


# ==============================
# GET Analysis History
# ==============================

@router.get(
    "",
    response_model=HistoryListResponse,
    summary="Retrieve saved analysis history"
)
def list_history(

    request: Request,

    response: Response,

    skip: int = Query(default=0, ge=0),

    limit: int = Query(default=20, ge=1, le=100),
):

    ensure_history_enabled(request)

    response.headers["Cache-Control"] = "no-store"

    storage_enabled = getattr(
        request.app.state,
        "image_storage_enabled",
        False
    )

    try:

        with SessionLocal() as db:

            records = get_analyses(
                db,
                skip=skip,
                limit=limit
            )

            return HistoryListResponse(

                total=count_analyses(db),

                skip=skip,

                limit=limit,

                items=[
                    serialize_analysis(
                        record,
                        storage_enabled
                    )
                    for record in records
                ],
            )

    except SQLAlchemyError:

        logger.exception(
            "Failed to retrieve history"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve analysis history"
        ) from None


# ==============================
# GET Individual Analysis
# ==============================

@router.get(
    "/{analysis_id}",
    response_model=HistoryResponse,
    summary="Retrieve saved analysis metadata"
)
def retrieve_analysis(

    analysis_id: UUID,

    request: Request,

    response: Response,
):

    ensure_history_enabled(request)

    response.headers["Cache-Control"] = "no-store"

    try:

        with SessionLocal() as db:

            record = get_analysis_by_id(
                db,
                str(analysis_id)
            )

            if record is None:

                raise HTTPException(
                    status_code=404,
                    detail="Analysis not found"
                )

            return serialize_analysis(

                record,

                getattr(
                    request.app.state,
                    "image_storage_enabled",
                    False
                )
            )

    except SQLAlchemyError:

        logger.exception(
            "Failed to retrieve analysis"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve analysis"
        ) from None


# ==============================
# GET Complete Saved Result
# ==============================

@router.get(
    "/{analysis_id}/result",
    response_model=AnalysisResponse,
    summary="Restore complete saved AI result"
)
def retrieve_saved_result(

    analysis_id: UUID,

    request: Request,

    response: Response,
):

    ensure_image_storage_enabled(request)

    response.headers["Cache-Control"] = "no-store"

    try:

        with analysis_lock:

            with SessionLocal() as db:

                record = get_analysis_by_id(
                    db,
                    str(analysis_id)
                )

                if record is None:

                    raise HTTPException(
                        status_code=404,
                        detail="Analysis not found"
                    )

                if not images_exist(record):

                    raise HTTPException(
                        status_code=404,
                        detail="Saved analysis images are unavailable"
                    )

                return restore_saved_analysis(
                    record
                )

    except (StorageError, OSError):

        raise HTTPException(
            status_code=404,
            detail="Saved analysis images are unavailable"
        ) from None

    except SQLAlchemyError:

        logger.exception(
            "Failed to restore saved analysis"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to restore saved analysis"
        ) from None


# ==============================
# GET Stored Image
# ==============================

@router.get(
    "/{analysis_id}/images/{image_type}",
    summary="Retrieve stored analysis image"
)
def retrieve_image(

    analysis_id: UUID,

    image_type: Literal[
        "original",
        "thumbnail",
        "heatmap",
        "overlay"
    ],

    request: Request,
):

    ensure_image_storage_enabled(request)

    try:

        with analysis_lock:

            with SessionLocal() as db:

                record = get_analysis_by_id(
                    db,
                    str(analysis_id)
                )

                if record is None:

                    raise HTTPException(
                        status_code=404,
                        detail="Analysis not found"
                    )

                if not record.storage_key:

                    raise HTTPException(
                        status_code=404,
                        detail="Stored images are unavailable"
                    )

                contents = read_image(

                    record.storage_key,

                    image_type,

                    record.original_format,
                )

                media_type = "image/png"

                if (
                    image_type == "original"
                    and record.original_format == "JPEG"
                ):

                    media_type = "image/jpeg"

                return Response(

                    content=contents,

                    media_type=media_type,

                    headers={
                        "Cache-Control": "no-store",
                        "X-Content-Type-Options": "nosniff",
                    },
                )

    except (StorageError, FileNotFoundError):

        raise HTTPException(
            status_code=404,
            detail="Stored image not found"
        ) from None

    except (SQLAlchemyError, OSError):

        logger.exception(
            "Failed to retrieve stored image"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve stored image"
        ) from None


# ==============================
# DELETE Analysis and Images
# ==============================

@router.delete(
    "/{analysis_id}",
    response_model=DeleteAnalysisResponse,
    summary="Delete saved analysis and associated images"
)
def remove_analysis(

    analysis_id: UUID,

    request: Request,
):

    ensure_history_enabled(request)

    try:

        with analysis_lock:

            with SessionLocal() as db:

                record = get_analysis_by_id(
                    db,
                    str(analysis_id)
                )

                if record is None:

                    raise HTTPException(
                        status_code=404,
                        detail="Analysis not found"
                    )

                storage_key = record.storage_key

                # Remove associated files first.
                # If cleanup fails, retain the DB record.

                if storage_key:

                    delete_analysis_images(
                        storage_key
                    )

                deleted = delete_analysis(
                    db,
                    str(analysis_id)
                )

                if not deleted:

                    raise HTTPException(
                        status_code=404,
                        detail="Analysis not found"
                    )

                logger.info(
                    "Analysis deleted successfully"
                )

                return DeleteAnalysisResponse(

                    id=str(analysis_id),

                    message="Analysis deleted successfully",
                )

    except (SQLAlchemyError, StorageError, OSError):

        logger.exception(
            "Failed to delete analysis"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to delete analysis"
        ) from None
