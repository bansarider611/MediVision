import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import (
    APP_ENV,
    IS_PRODUCTION,
    ALLOWED_ORIGINS,
    HISTORY_ENABLED,
    IMAGE_STORAGE_ENABLED,
    SAFETY_ENABLED,
    MAX_REQUEST_BODY_SIZE,
    RATE_LIMIT_REQUESTS,
    RATE_LIMIT_WINDOW_SECONDS,
    MAX_CONCURRENT_REQUESTS,
)

from middleware.safety import SafetyMiddleware

from database import initialize_database, engine

from routers import (
    upload,
    prediction,
    analysis,
    history,
)

from services.model_loader import load_model
from services.model_version import get_model_version


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting MediVision API")

    logger.info(
        "Application environment: %s",
        APP_ENV
    )

    app.state.history_enabled = HISTORY_ENABLED

    app.state.image_storage_enabled = (
        IMAGE_STORAGE_ENABLED
    )

    try:

        if app.state.history_enabled:

            initialize_database()

            logger.info(
                "Persistent history enabled"
            )

        else:

            logger.info(
                "Persistent history disabled"
            )

        app.state.model = load_model()

        app.state.model_version = get_model_version()

        logger.info("Prediction model is ready")

        logger.info(
            "Model version: %s",
            app.state.model_version
        )

        logger.info(
            "Persistent image storage: %s",
            app.state.image_storage_enabled
        )

        logger.info(
            "API safety middleware: %s",
            SAFETY_ENABLED
        )

        yield

    finally:

        app.state.model = None

        engine.dispose()

        logger.info(
            "MediVision API shutting down"
        )


app = FastAPI(
    title="MediVision API",
    description=(
        "AI-powered Chest X-ray Analysis System"
    ),
    version="1.1.0",
    lifespan=lifespan,
    docs_url=None if IS_PRODUCTION else "/docs",
    redoc_url=None if IS_PRODUCTION else "/redoc",
    openapi_url=None if IS_PRODUCTION else "/openapi.json",
)


# Public API protection

if SAFETY_ENABLED:

    app.add_middleware(
        SafetyMiddleware,
        max_body_size=MAX_REQUEST_BODY_SIZE,
        rate_limit=RATE_LIMIT_REQUESTS,
        window_seconds=RATE_LIMIT_WINDOW_SECONDS,
        max_concurrent=MAX_CONCURRENT_REQUESTS,
    )


# CORS must wrap the safety middleware.

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=[
        "Content-Type",
        "Authorization"
    ],
)


# Register routers

app.include_router(upload.router)
app.include_router(prediction.router)
app.include_router(analysis.router)
app.include_router(history.router)


@app.get("/", tags=["Health Check"])
def home():

    return {
        "message": "MediVision API is running",
        "status": "active"
    }