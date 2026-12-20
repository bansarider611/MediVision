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

from schemas import PredictionResponse

from services.image_validation import (
    validate_image,
    MAX_FILE_SIZE
)

from services.preprocessing import preprocess_image

from services.prediction_service import (
    predict_image,
    PredictionError
)


logger = logging.getLogger(__name__)


router = APIRouter(
    tags=["AI Prediction"]
)


@router.post(
    "/predict",
    response_model=PredictionResponse,
    summary="Analyze a chest X-ray image",
    responses={
        400: {"description": "Invalid image"},
        413: {"description": "File too large"},
        415: {"description": "Unsupported media type"},
        500: {"description": "Internal server error"},
        503: {"description": "Model unavailable"}
    }
)
async def predict(
    request: Request,
    file: UploadFile = File(...)
):

    start_time = time.perf_counter()

    logger.info("Prediction request received")

    try:

        # Step 1: Read uploaded image
        contents = await file.read(
            MAX_FILE_SIZE + 1
        )

        # Step 2: Validate uploaded image
        await run_in_threadpool(
            validate_image,
            filename=file.filename,
            content_type=file.content_type,
            contents=contents
        )

        logger.debug("Image validation successful")

        # Step 3: Retrieve loaded model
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

        # Step 4: Preprocess image
        image_tensor = await run_in_threadpool(
            preprocess_image,
            contents
        )

        logger.debug("Image preprocessing successful")

        # Step 5: Generate prediction
        result = await run_in_threadpool(
            predict_image,
            model,
            image_tensor
        )

        # Step 6: Validate response
        response = PredictionResponse(**result)

        # Step 7: Record processing time
        processing_time = (
            time.perf_counter() - start_time
        ) * 1000

        logger.info(
            "Prediction completed successfully in %.2f ms",
            processing_time
        )

        return response

    except HTTPException as error:

        logger.warning(
            "Prediction request failed with HTTP %s",
            error.status_code
        )

        raise

    except PredictionError:

        logger.exception("Model prediction failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate prediction"
        ) from None

    except ValidationError:

        logger.error("Prediction response validation failed")

        raise HTTPException(
            status_code=500,
            detail="Invalid prediction response"
        ) from None

    except Exception:

        logger.exception(
            "Unexpected error during prediction"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process prediction request"
        ) from None

    finally:

        try:
            await file.close()

        except Exception:
            logger.exception(
                "Failed to close uploaded file"
            )