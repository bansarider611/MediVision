import base64
import logging
import time

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Request,
    HTTPException
)

from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from schemas import AnalysisResponse

from services.image_validation import (
    validate_image,
    MAX_FILE_SIZE
)

from services.gradcam_service import (
    generate_gradcam,
    GradCAMError
)


logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["AI Analysis"]
)


def encode_base64(image_bytes: bytes | None) -> str | None:

    if image_bytes is None:
        return None

    return base64.b64encode(
        image_bytes
    ).decode("ascii")


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    summary="Generate prediction and Grad-CAM explanation",
    responses={
        400: {"description": "Invalid image"},
        413: {"description": "File too large"},
        415: {"description": "Unsupported media type"},
        500: {"description": "Internal server error"},
        503: {"description": "Model unavailable"}
    }
)
async def analyze(
    request: Request,
    file: UploadFile = File(...)
):

    start_time = time.perf_counter()

    logger.info("Analysis request received")

    try:

        # 1. Read uploaded image
        contents = await file.read(
            MAX_FILE_SIZE + 1
        )

        # 2. Validate image
        await run_in_threadpool(
            validate_image,
            filename=file.filename,
            content_type=file.content_type,
            contents=contents
        )

        # 3. Retrieve loaded model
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

        # 4. Generate prediction and Grad-CAM
        result = await run_in_threadpool(
            generate_gradcam,
            model,
            contents
        )

        # 5. Convert PNG bytes into Base64 strings
        heatmap_base64 = await run_in_threadpool(
            encode_base64,
            result["heatmap_png"]
        )

        overlay_base64 = await run_in_threadpool(
            encode_base64,
            result["overlay_png"]
        )

        # 6. Calculate processing time
        processing_time = (
            time.perf_counter() - start_time
        ) * 1000

        # 7. Build validated response
        response = AnalysisResponse(
            prediction=result["prediction"],
            confidence=result["confidence"],
            probabilities=result["probabilities"],

            gradcam={
                "target_class": result["target_class"],
                "heatmap_available": result["heatmap_available"],
                "heatmap_base64": heatmap_base64,
                "overlay_base64": overlay_base64,
                "width": result["width"],
                "height": result["height"],
                "alpha": result["alpha"],
                "image_format": "PNG"
            },

            processing_time_ms=round(
                processing_time,
                2
            )
        )

        logger.info(
            "Analysis completed successfully in %.2f ms",
            processing_time
        )

        return response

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