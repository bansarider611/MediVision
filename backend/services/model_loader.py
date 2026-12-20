import sys
import logging
from pathlib import Path

import torch
import torch.nn as nn


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Make the ML module accessible
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from ml.model import create_model


# Configuration
MODEL_PATH = (
    BASE_DIR / "ml" / "checkpoints" / "best_model.pth"
)

DEVICE = torch.device("cpu")

logger = logging.getLogger(__name__)


def load_model() -> nn.Module:
    """
    Load the trained DenseNet121 model
    for CPU inference.
    """

    # Step 1: Verify checkpoint
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Model checkpoint not found: {MODEL_PATH}"
        )

    logger.info("Loading DenseNet121 model")

    # Step 2: Recreate model architecture
    model = create_model(
        pretrained=False,
        freeze_backbone=True
    )

    # Step 3: Deserialize checkpoint
    state_dict = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    # Step 4: Load trained weights
    model.load_state_dict(
        state_dict,
        strict=True
    )

    # Step 5: Move model to CPU
    model = model.to(DEVICE)

    # Step 6: Enable evaluation mode
    model.eval()

    logger.info(
        "DenseNet121 loaded successfully on %s",
        DEVICE
    )

    return model