from fastapi import FastAPI
from routers import upload

app = FastAPI(
    title="MediVision API",
    description="AI-powered Chest X-ray Analysis System",
    version="1.0.0"
)

# Register routers
app.include_router(upload.router)


@app.get("/", tags=["Health Check"])
def home():
    return {
        "message": "MediVision API is running",
        "status": "active"
    }