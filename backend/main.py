
from fastapi import FastAPI, UploadFile, File, HTTPException
from PIL import Image
from io import BytesIO
from pathlib import Path

app = FastAPI(
    title="MediVision API",
    description="AI-powered Chest X-ray Analysis System",
    version="1.0.0"
)

# -------------------- Configuration --------------------

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}

MAX_FILE_SIZE = 5 * 1024 * 1024

MAX_IMAGE_PIXELS = 20_000_000

EXPECTED_FORMATS = {
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "png": "PNG"
}

EXPECTED_CONTENT_TYPES = {
    "JPEG": "image/jpeg",
    "PNG": "image/png"
}


# -------------------- Health Check --------------------

@app.get("/")
def home():
    return {
        "message": "MediVision API is running",
        "status": "active"
    }


# -------------------- Image Upload --------------------

@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):

    # 1. Validate file extension
    extension = Path(file.filename or "").suffix.lower().lstrip(".")

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG and PNG images are allowed"
        )

    # 2. Validate content type
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Unsupported content type"
        )

    # 3. Read uploaded file
    contents = await file.read(MAX_FILE_SIZE + 1)

    # 4. Check empty file
    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    # 5. Validate file size
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5 MB"
        )

    # 6. Validate actual image using Pillow
    try:
        with Image.open(BytesIO(contents)) as image:

            # Check actual image format
            if image.format not in ["JPEG", "PNG"]:
                raise HTTPException(
                    status_code=415,
                    detail="Unsupported image format"
                )

            # Match extension with actual format
            if image.format != EXPECTED_FORMATS[extension]:
                raise HTTPException(
                    status_code=400,
                    detail="File extension does not match image format"
                )

            # Match MIME type with actual format
            if file.content_type != EXPECTED_CONTENT_TYPES[image.format]:
                raise HTTPException(
                    status_code=415,
                    detail="Content type does not match image format"
                )

            # Check image dimensions
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=400,
                    detail="Image dimensions are too large"
                )

            # Reject animated images
            if getattr(image, "n_frames", 1) > 1:
                raise HTTPException(
                    status_code=400,
                    detail="Animated images are not supported"
                )

            # Verify image integrity
            image.verify()

        # Reopen and decode the verified image
        with Image.open(BytesIO(contents)) as image:
            image.load()

            width, height = image.size
            image_format = image.format
            image_mode = image.mode

    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted image"
        )

    # 7. Return validated image information
    return {
        "status": "success",
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents),
        "size_mb": round(len(contents) / (1024 * 1024), 2),
        "format": image_format,
        "width": width,
        "height": height,
        "mode": image_mode,
        "message": "Image validated successfully"
    }
