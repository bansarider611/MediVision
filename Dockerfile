FROM python:3.13-slim

LABEL org.opencontainers.image.source="https://github.com/bansarider611/MediVision"
LABEL org.opencontainers.image.description="MediVision FastAPI AI Analysis Backend"

# Application environment
ENV PYTHONDONTWRITEBYTECODE=1 \

# Application environment
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MEDIVISION_ENV=production \
    MEDIVISION_ENABLE_HISTORY=false \
    MEDIVISION_ENABLE_IMAGE_STORAGE=false \
    HF_HOME=/home/appuser/.cache/huggingface

# Install required Linux runtime libraries
RUN apt-get update && apt-get install -y \
    --no-install-recommends \
    libgomp1 \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Create non-root application user
RUN useradd -m -u 1000 appuser

WORKDIR /app

# Copy production dependencies
COPY backend/requirements.prod.txt /tmp/requirements.prod.txt

# Upgrade pip
RUN python -m pip install --upgrade pip

# Install CPU-only PyTorch
RUN python -m pip install \
    torch==2.16.0+cpu \
    torchvision==0.29.2+cpu \
    --index-url https://download.pytorch.org/whl/cpu

# Install production dependencies
RUN python -m pip install \
    -r /tmp/requirements.prod.txt

# Verify dependency compatibility
RUN python -m pip check

# Copy application files
COPY --chown=appuser:appuser backend/ /app/backend/

# Copy only the model architecture
COPY --chown=appuser:appuser ml/model.py /app/ml/model.py

# Create writable runtime directories
RUN mkdir -p \
    /app/ml/checkpoints \
    /home/appuser/.cache/huggingface \
    && chown -R appuser:appuser \
    /app \
    /home/appuser

# Run as non-root user
USER appuser

WORKDIR /app/backend

# Hugging Face Spaces application port
EXPOSE 7860

# Container health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=120s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:7860/', timeout=3)"

# Start FastAPI
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860", "--workers", "1"]