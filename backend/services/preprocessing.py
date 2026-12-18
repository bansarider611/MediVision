from io import BytesIO

import torch
from PIL import Image
from torchvision import transforms


# Preprocessing configuration
IMAGE_SIZE = (224, 224)
MEAN = [0.485, 0.456, 0.406]
STD = [0.229, 0.224, 0.225]


# Image transformation pipeline
transform = transforms.Compose([
    transforms.Resize(IMAGE_SIZE),
    transforms.ToTensor(),
    transforms.Normalize(mean=MEAN, std=STD)
])


def preprocess_image(contents: bytes) -> torch.Tensor:
    """Convert a validated image into a model-ready tensor."""

    # Convert image to RGB
    with Image.open(BytesIO(contents)) as image:
        image = image.convert("RGB")

        # Apply image transformations
        image_tensor = transform(image)

    # Add batch dimension
    image_tensor = image_tensor.unsqueeze(0)

    return image_tensor