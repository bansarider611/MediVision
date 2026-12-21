import logging
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from routers import upload, prediction, analysis
from services.model_loader import load_model


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)


# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):

    # Startup
    logger.info("Starting MediVision API")

    app.state.model = load_model()

    logger.info("Prediction model is ready")

    try:

        # Application runs here
        yield

    finally:

        # Shutdown
        app.state.model = None

        logger.info("MediVision API shutting down")


# Create FastAPI application
app = FastAPI(
    title="MediVision API",
    description="AI-powered Chest X-ray Analysis System",
    version="1.0.0",
    lifespan=lifespan
)

# ==============================
# CORS Configuration
# ==============================

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"]
)

# Register routers
app.include_router(upload.router)
app.include_router(prediction.router)
app.include_router(analysis.router)


# Health check
@app.get("/", tags=["Health Check"])
def home():

    return {
        "message": "MediVision API is running",
        "status": "active"
    }