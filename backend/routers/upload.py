from fastapi import APIRouter, UploadFile, File

from services.image_validation import (
    validate_image,
    MAX_FILE_SIZE
)

from services.preprocessing import preprocess_image


router = APIRouter(
    tags=["Image Upload"]
)


@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):

    # Step 1: Read uploaded image
    contents = await file.read(MAX_FILE_SIZE + 1)

    # Step 2: Validate image
    metadata = validate_image(
        filename=file.filename,
        content_type=file.content_type,
        contents=contents
    )

    # Step 3: Preprocess image
    image_tensor = preprocess_image(contents)

    # Step 4: Return response
    return {
        "status": "success",
        **metadata,

        "preprocessing": {
            "status": "success",
            "image_size": list(image_tensor.shape[-2:]),
            "tensor_shape": list(image_tensor.shape),
            "data_type": str(image_tensor.dtype),
            "min_value": round(image_tensor.min().item(), 4),
            "max_value": round(image_tensor.max().item(), 4)
        },

        "message": "Image validated and preprocessed successfully"
    }