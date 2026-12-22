
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Dataset paths
DATASET_DIR = ROOT / "dataset" / "detector"
RAW_DIR = DATASET_DIR / "raw"
MANIFEST_DIR = DATASET_DIR / "manifests"

PHOTOS_DIR = RAW_DIR / "photos"
MEDICAL_DIR = RAW_DIR / "medical"
DOCUMENTS_DIR = RAW_DIR / "documents"
SYNTHETIC_DIR = RAW_DIR / "synthetic"

CHEST_XRAY_DIR = ROOT / "dataset" / "chest_xray"
CHEST_MANIFEST_DIR = ROOT / "dataset" / "manifests"

CHECKPOINT_DIR = ROOT / "ml" / "detector" / "checkpoints"

# Model configuration
IMAGE_SIZE = 224
NUM_CLASSES = 2

CLASS_TO_IDX = {
    "INVALID_IMAGE": 0,
    "CHEST_XRAY": 1
}

CLASS_NAMES = ["INVALID_IMAGE", "CHEST_XRAY"]

MEAN = [0.485, 0.456, 0.406]
STD = [0.229, 0.224, 0.225]

# Training configuration
SEED = 42
BATCH_SIZE = 32
EPOCHS = 10
LEARNING_RATE = 0.001
PATIENCE = 3

# Dataset collection
CIFAR_SAMPLES = 2000
SYNTHETIC_SAMPLES = 500

SUPPORTED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png"
}
