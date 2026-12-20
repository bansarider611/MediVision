import logging

import torch
import torch.nn as nn

from .model_loader import DEVICE
from ml.model import CLASS_NAMES


logger = logging.getLogger(__name__)


class PredictionError(Exception):
    """Exception raised when model prediction fails."""
    pass


def predict_image(
    model: nn.Module,
    image_tensor: torch.Tensor
) -> dict:
    """
    Generate a prediction for a single
    preprocessed chest X-ray image.
    """

    # Step 1: Validate input tensor
    if not isinstance(image_tensor, torch.Tensor):
        raise PredictionError(
            "Input must be a PyTorch tensor"
        )

    if image_tensor.shape != (1, 3, 224, 224):
        raise PredictionError(
            "Unexpected input tensor shape"
        )

    if image_tensor.dtype != torch.float32:
        raise PredictionError(
            "Input tensor must have float32 dtype"
        )

    if not torch.isfinite(image_tensor).all():
        raise PredictionError(
            "Input tensor contains non-finite values"
        )

    # Step 2: Verify evaluation mode
    if model.training:
        raise PredictionError(
            "Model must be in evaluation mode"
        )

    # Step 3: Move input to CPU
    image_tensor = image_tensor.to(DEVICE)

    # Step 4: Perform model inference
    with torch.inference_mode():

        logits = model(image_tensor)

        # Step 5: Validate model output
        if logits.shape != (1, len(CLASS_NAMES)):
            raise PredictionError(
                "Unexpected model output shape"
            )

        if not torch.isfinite(logits).all():
            raise PredictionError(
                "Model produced non-finite logits"
            )

        # Step 6: Calculate probabilities
        probabilities = torch.softmax(
            logits,
            dim=1
        )

        if not torch.isfinite(probabilities).all():
            raise PredictionError(
                "Invalid model probabilities"
            )

        if not torch.allclose(
            probabilities.sum(dim=1),
            torch.ones(1, device=DEVICE),
            atol=1e-6,
            rtol=0
        ):
            raise PredictionError(
                "Probabilities must sum to 1"
            )

        # Step 7: Find predicted class
        confidence, predicted_index = torch.max(
            probabilities,
            dim=1
        )

    # Step 8: Convert tensors into Python values
    predicted_class = CLASS_NAMES[
        predicted_index.item()
    ]

    confidence_score = confidence.item()

    class_probabilities = {
        class_name: probabilities[0, index].item()
        for index, class_name in enumerate(CLASS_NAMES)
    }

    # Step 9: Build prediction result
    result = {
        "prediction": predicted_class,
        "confidence": confidence_score,
        "probabilities": class_probabilities
    }

    logger.debug("Model inference completed")

    return result