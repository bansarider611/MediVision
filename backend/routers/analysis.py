
import logging
import time

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Request,
    Response,
    HTTPException,
)

from pydantic import ValidationError

from starlette.concurrency import run_in_threadpool

from schemas import AnalysisResponse

from database import SessionLocal

from services.database_service import save_analysis

from services.image_validation import (
    validate_image,
    MAX_FILE_SIZE,
)

from services.gradcam_service import (
    generate_gradcam,
    GradCAMError,
)

from services.storage_service import StorageError

from services.persistent_analysis_service import (
    analyze_and_store,
    build_analysis_response,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["AI Analysis"]
)


# ==============================
# Metadata-only Persistence
# ==============================

def persist_analysis(
    response: AnalysisResponse
) -> str:

    with SessionLocal() as db:

        record = save_analysis(
            db,
            response
        )

        return record.id


# ==============================
# Unified AI Analysis Endpoint
# ==============================

@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    summary="Generate prediction and Grad-CAM explanation",
    responses={
        400: {"description": "Invalid image"},
        413: {"description": "File too large"},
        415: {"description": "Unsupported media type"},
        500: {"description": "Internal server error"},
        503: {"description": "Service unavailable"},
    }
)
async def analyze(

    request: Request,

    response: Response,

    file: UploadFile = File(...),
):

    start_time = time.perf_counter()

    response.headers["Cache-Control"] = "no-store"

    logger.info("Analysis request received")

    try:

        # 1. Read uploaded image.

        contents = await file.read(
            MAX_FILE_SIZE + 1
        )

        # 2. Validate uploaded image.

        await run_in_threadpool(

            validate_image,

            filename=file.filename,

            content_type=file.content_type,

            contents=contents,
        )

        # 3. Retrieve loaded model.

        model = getattr(
            request.app.state,
            "model",
            None
        )

        if model is None:

            raise HTTPException(

                status_code=503,

                detail="Prediction model is unavailable"
            )

        # 4. Retrieve persistence settings.

        history_enabled = getattr(
            request.app.state,
            "history_enabled",
            False
        )

        image_storage_enabled = (
            history_enabled
            and getattr(
                request.app.state,
                "image_storage_enabled",
                False
            )
        )

        # 5. Complete persistent analysis.

        if image_storage_enabled:

            model_version = getattr(
                request.app.state,
                "model_version",
                None
            )

            if not model_version:

                raise HTTPException(

                    status_code=503,

                    detail="Model version is unavailable"
                )

            result = await run_in_threadpool(

                analyze_and_store,

                model,

                contents,

                file.filename,

                model_version,
            )

        else:

            # 6. Standard non-cached analysis.

            prediction_result = await run_in_threadpool(

                generate_gradcam,

                model,

                contents,
            )

            processing_time = (
                time.perf_counter() - start_time
            ) * 1000

            result = await run_in_threadpool(

                build_analysis_response,

                prediction_result,

                processing_time,
            )

            # Save metadata only if enabled.

            if history_enabled:

                result.analysis_id = (
                    await run_in_threadpool(
                        persist_analysis,
                        result
                    )
                )

        # 7. Return analysis.

        elapsed_time = (
            time.perf_counter() - start_time
        ) * 1000

        logger.info(
            "Analysis request completed in %.2f ms",
            elapsed_time
        )

        return result

    except HTTPException as error:

        logger.warning(
            "Analysis failed with HTTP %s",
            error.status_code
        )

        raise

    except GradCAMError:

        logger.exception(
            "Grad-CAM generation failed"
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to generate image explanation"

        ) from None

    except (StorageError, FileNotFoundError):

        logger.exception(
            "Analysis storage operation failed"
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to access stored analysis images"

        ) from None

    except ValidationError:

        logger.error(
            "Analysis response validation failed"
        )

        raise HTTPException(

            status_code=500,

            detail="Invalid analysis response"

        ) from None

    except Exception:

        logger.exception(
            "Unexpected analysis error"
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to process analysis request"

        ) from None

    finally:

        try:

            await file.close()

        except Exception:

            logger.exception(
                "Failed to close uploaded file"
            )
