
import os
import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import initialize_database, engine

from routers import upload, prediction, analysis, history

from services.model_loader import load_model
from services.model_version import get_model_version


# Configure logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)


# Application lifespan

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting MediVision API")

    app.state.history_enabled = (
        os.getenv(
            "MEDIVISION_ENABLE_HISTORY",
            "false"
        ).strip().lower() == "true"
    )

    app.state.image_storage_enabled = (
        app.state.history_enabled
        and os.getenv(
            "MEDIVISION_ENABLE_IMAGE_STORAGE",
            "false"
        ).strip().lower() == "true"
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

        yield

    finally:

        app.state.model = None

        engine.dispose()

        logger.info("MediVision API shutting down")


# Create FastAPI application

app = FastAPI(
    title="MediVision API",
    description="AI-powered Chest X-ray Analysis System",
    version="1.1.0",
    lifespan=lifespan
)


# CORS configuration

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization"]
)


# Register routers

app.include_router(upload.router)
app.include_router(prediction.router)
app.include_router(analysis.router)
app.include_router(history.router)


# Health check

@app.get("/", tags=["Health Check"])
def home():

    return {
        "message": "MediVision API is running",
        "status": "active"
    }
