
import logging
import math
from io import BytesIO

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from PIL import Image

from .model_loader import DEVICE
from .preprocessing import preprocess_image
from ml.model import CLASS_NAMES


logger = logging.getLogger(__name__)

DEFAULT_ALPHA = 0.4
EPSILON = 1e-8
MAX_VISUALIZATION_SIZE = 1600


class GradCAMError(Exception):
    """Raised when Grad-CAM generation fails."""
    pass


def normalize_cam(cam: torch.Tensor) -> torch.Tensor:

    if not torch.isfinite(cam).all():
        raise GradCAMError(
            "CAM contains non-finite values"
        )

    cam_min = cam.amin(
        dim=(-2, -1),
        keepdim=True
    )

    cam_max = cam.amax(
        dim=(-2, -1),
        keepdim=True
    )

    cam_range = cam_max - cam_min

    normalized = (
        (cam - cam_min)
        / cam_range.clamp_min(EPSILON)
    )

    return torch.where(
        cam_range > EPSILON,
        normalized,
        torch.zeros_like(cam)
    )


def create_colored_heatmap(
    heatmap: np.ndarray
) -> np.ndarray:

    if heatmap.ndim != 2 or heatmap.size == 0:
        raise GradCAMError("Invalid heatmap dimensions")

    if not np.isfinite(heatmap).all():
        raise GradCAMError("Invalid heatmap values")

    if heatmap.min() < 0 or heatmap.max() > 1:
        raise GradCAMError("Heatmap must be within 0-1")

    heatmap_uint8 = np.rint(
        heatmap * 255
    ).astype(np.uint8)

    colored_heatmap = cv2.applyColorMap(
        heatmap_uint8,
        cv2.COLORMAP_JET
    )

    return cv2.cvtColor(
        colored_heatmap,
        cv2.COLOR_BGR2RGB
    )


def create_overlay(
    original_image: np.ndarray,
    colored_heatmap: np.ndarray,
    heatmap: np.ndarray,
    alpha: float = DEFAULT_ALPHA
) -> np.ndarray:

    if not math.isfinite(alpha) or not 0 <= alpha <= 1:
        raise GradCAMError("Invalid opacity")

    if original_image.shape != colored_heatmap.shape:
        raise GradCAMError("Image dimensions do not match")

    if heatmap.shape != original_image.shape[:2]:
        raise GradCAMError("Heatmap dimensions do not match")

    if original_image.dtype != np.uint8:
        raise GradCAMError("Invalid original image dtype")

    if colored_heatmap.dtype != np.uint8:
        raise GradCAMError("Invalid colored heatmap dtype")

    if not np.isfinite(heatmap).all():
        raise GradCAMError("Invalid heatmap values")

    if np.max(heatmap) <= EPSILON:
        return original_image.copy()

    return cv2.addWeighted(
        original_image,
        1 - alpha,
        colored_heatmap,
        alpha,
        0
    )


def encode_png(image: np.ndarray) -> bytes:

    buffer = BytesIO()

    Image.fromarray(image).save(
        buffer,
        format="PNG"
    )

    return buffer.getvalue()


def generate_gradcam(
    model: nn.Module,
    contents: bytes,
    alpha: float = DEFAULT_ALPHA,
    target_class: str | None = None
) -> dict:

    """
    Generate prediction and Grad-CAM visualization.

    Image bytes must be validated before calling
    this service.

    Returns prediction information and PNG bytes.
    """

    if model.training:
        raise GradCAMError(
            "Model must be in evaluation mode"
        )

    if torch.is_inference_mode_enabled():
        raise GradCAMError(
            "Grad-CAM cannot run inside inference mode"
        )

    if not isinstance(contents, bytes) or not contents:
        raise GradCAMError("Image contents are empty or invalid")

    if not math.isfinite(alpha) or not 0 <= alpha <= 1:
        raise GradCAMError("Alpha must be between 0 and 1")

    if (
        target_class is not None
        and target_class not in CLASS_NAMES
    ):
        raise GradCAMError("Invalid target class")

    # 1. Prepare original image
    with Image.open(BytesIO(contents)) as image:

        image = image.convert("RGB")

        image.thumbnail(
            (
                MAX_VISUALIZATION_SIZE,
                MAX_VISUALIZATION_SIZE
            ),
            Image.Resampling.LANCZOS
        )

        original_image = np.array(image)

    height, width = original_image.shape[:2]

    # 2. Preprocess image
    image_tensor = preprocess_image(contents)
    image_tensor = image_tensor.to(DEVICE)

    if image_tensor.shape != (1, 3, 224, 224):
        raise GradCAMError("Invalid input tensor shape")

    if not torch.isfinite(image_tensor).all():
        raise GradCAMError("Invalid input tensor values")

    # 3. Extract final feature activations
    # No backbone gradient graph is needed
    with torch.no_grad():

        features = model.features(image_tensor)

        activations = F.relu(
            features,
            inplace=False
        )

    if activations.shape != (1, 1024, 7, 7):
        raise GradCAMError("Unexpected activation shape")

    if not torch.isfinite(activations).all():
        raise GradCAMError("Invalid activation values")

    # 4. Enable gradients on final activations
    with torch.enable_grad():

        activations = (
            activations.detach()
            .requires_grad_(True)
        )

        pooled = F.adaptive_avg_pool2d(
            activations,
            (1, 1)
        )

        logits = model.classifier(
            torch.flatten(pooled, 1)
        )

        if logits.shape != (1, len(CLASS_NAMES)):
            raise GradCAMError("Unexpected logit shape")

        if not torch.isfinite(logits).all():
            raise GradCAMError("Invalid model logits")

        probabilities = torch.softmax(
            logits.detach(),
            dim=1
        )

        predicted_index = logits.argmax(
            dim=1
        ).item()

        predicted_class = CLASS_NAMES[
            predicted_index
        ]

        confidence = probabilities[
            0, predicted_index
        ].item()

        # 5. Select explanation target
        if target_class is None:

            target_index = predicted_index

        else:

            target_index = CLASS_NAMES.index(
                target_class
            )

        explained_class = CLASS_NAMES[
            target_index
        ]

        target_score = logits[0, target_index]

        # 6. Calculate target-class gradients
        gradients = torch.autograd.grad(
            outputs=target_score,
            inputs=activations
        )[0]

    if not torch.isfinite(gradients).all():
        raise GradCAMError("Invalid gradients")

    # 7. Calculate Grad-CAM
    activations = activations.detach()
    gradients = gradients.detach()

    weights = gradients.mean(
        dim=(2, 3),
        keepdim=True
    )

    raw_cam = torch.relu(
        (weights * activations).sum(dim=1)
    )

    # 8. Normalize and resize
    normalized_cam = normalize_cam(raw_cam)

    resized_cam = F.interpolate(
        normalized_cam.unsqueeze(1),
        size=(height, width),
        mode="bilinear",
        align_corners=False
    )

    heatmap = (
        resized_cam[0, 0]
        .clamp(0, 1)
        .cpu()
        .numpy()
    )

    heatmap_available = bool(
        np.max(heatmap) > EPSILON
    )

    # 9. Generate visualizations
    colored_heatmap = create_colored_heatmap(
        heatmap
    )

    overlay = create_overlay(
        original_image,
        colored_heatmap,
        heatmap,
        alpha
    )

    # 10. Encode images in memory
    heatmap_png = (
        encode_png(colored_heatmap)
        if heatmap_available
        else None
    )

    overlay_png = encode_png(overlay)

    # 11. Prepare class probabilities
    class_probabilities = {
        class_name: probabilities[0, index].item()
        for index, class_name in enumerate(CLASS_NAMES)
    }

    logger.debug("Grad-CAM generation completed")

    # 12. Return structured result
    return {
        "prediction": predicted_class,
        "confidence": confidence,
        "probabilities": class_probabilities,
        "target_class": explained_class,
        "heatmap_available": heatmap_available,
        "heatmap_png": heatmap_png,
        "overlay_png": overlay_png,
        "width": width,
        "height": height,
        "alpha": alpha
    }
