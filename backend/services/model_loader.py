import sys
import logging

import torch
import torch.nn as nn

from config import BASE_DIR, MODEL_PATH

from services.model_downloader import (
    ensure_model_checkpoint
)


# Make the ML module accessible

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from ml.model import create_model


# Device configuration

DEVICE = torch.device("cpu")

logger = logging.getLogger(__name__)


def load_model() -> nn.Module:
    """
    Verify and load the trained DenseNet121
    model for CPU inference.
    """

    checkpoint_path = ensure_model_checkpoint()

    logger.info("Loading DenseNet121 model")

    model = create_model(
        pretrained=False,
        freeze_backbone=True
    )

    state_dict = torch.load(
        checkpoint_path,
        map_location=DEVICE,
        weights_only=True
    )

    model.load_state_dict(
        state_dict,
        strict=True
    )

    model = model.to(DEVICE)

    model.eval()

    logger.info(
        "DenseNet121 loaded successfully on %s",
        DEVICE
    )

    return model