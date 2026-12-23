
import sys
import hashlib

from pathlib import Path
from io import BytesIO

import torch
from PIL import Image


ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.detector.model import create_model
from ml.detector.transforms import eval_transform


DETECTOR_PATH = (
    ROOT / "ml" / "detector" /
    "checkpoints" / "best_model.pth"
)

DETECTOR_SHA256 = (
    "2e0481bb77c5e2d25edcdae9f61d2a4b"
    "328f3265cc38e65502a754fcd679f442"
)

DETECTOR_VERSION = "1.0.0"
DETECTOR_THRESHOLD = 0.5

DEVICE = torch.device("cpu")


class DetectorError(Exception):
    """Raised when detector inference fails."""


def load_detector():

    if not DETECTOR_PATH.is_file():
        raise FileNotFoundError(
            f"Detector checkpoint missing: {DETECTOR_PATH}"
        )

    checkpoint_hash = hashlib.sha256(
        DETECTOR_PATH.read_bytes()
    ).hexdigest()

    if checkpoint_hash != DETECTOR_SHA256:
        raise DetectorError(
            "Detector checkpoint integrity check failed"
        )

    model = create_model(
        pretrained=False,
        freeze_backbone=True
    )

    state_dict = torch.load(
        DETECTOR_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    model.load_state_dict(
        state_dict,
        strict=True
    )

    model.to(DEVICE)
    model.eval()

    return model


def detect_chest_xray(
    model,
    contents: bytes
) -> dict:

    if not isinstance(contents, bytes) or not contents:
        raise DetectorError("Invalid image contents")

    if model.training:
        raise DetectorError(
            "Detector must be in evaluation mode"
        )

    try:

        with Image.open(BytesIO(contents)) as image:

            tensor = eval_transform(
                image.convert("RGB")
            ).unsqueeze(0).to(DEVICE)

        if tensor.shape != (1, 3, 224, 224):
            raise DetectorError(
                "Invalid detector input shape"
            )

        if not torch.isfinite(tensor).all():
            raise DetectorError(
                "Invalid detector input values"
            )

        with torch.inference_mode():

            logits = model(tensor)

            if logits.shape != (1, 2):
                raise DetectorError(
                    "Invalid detector output shape"
                )

            if not torch.isfinite(logits).all():
                raise DetectorError(
                    "Non-finite detector output"
                )

            probabilities = torch.softmax(
                logits, dim=1
            )

        invalid_probability = probabilities[0, 0].item()
        chest_probability = probabilities[0, 1].item()

        accepted = (
            chest_probability >= DETECTOR_THRESHOLD
        )

        return {
            "detector_version": DETECTOR_VERSION,
            "accepted": accepted,

            "prediction": (
                "CHEST_XRAY"
                if accepted
                else "UNSUPPORTED_IMAGE"
            ),

            "chest_probability": chest_probability,
            "invalid_probability": invalid_probability,
            "threshold": DETECTOR_THRESHOLD
        }

    except DetectorError:
        raise

    except Exception as exc:
        raise DetectorError(
            "Chest X-ray detection failed"
        ) from exc
