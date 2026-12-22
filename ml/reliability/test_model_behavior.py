
import sys
import csv
import random
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageFilter
from torchvision import transforms
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix
)

# Project paths
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ml.model import create_model

MODEL_PATH = ROOT / "ml/checkpoints/best_model.pth"
DATASET_PATH = ROOT / "dataset/chest_xray"
MANIFEST_PATH = ROOT / "dataset/manifests/test_unique.csv"

OUTPUT_DIR = ROOT / "dataset/reliability_audit"

DEVICE = torch.device("cpu")

CLASS_NAMES = ["NORMAL", "PNEUMONIA"]

SEED = 42
SAMPLES_PER_CLASS = 20
IMAGE_SIZE = 224

# Same preprocessing as training
transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


def load_model():
    model = create_model(
        pretrained=False,
        freeze_backbone=True
    )

    state_dict = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    model.load_state_dict(state_dict, strict=True)
    model.to(DEVICE)
    model.eval()

    return model


def select_images():
    with MANIFEST_PATH.open(
        "r", encoding="utf-8-sig"
    ) as file:
        rows = list(csv.DictReader(file))

    normal = [
        row for row in rows
        if row["label"] == "NORMAL"
    ]

    pneumonia = [
        row for row in rows
        if row["label"] == "PNEUMONIA"
    ]

    rng = random.Random(SEED)

    selected = (
        rng.sample(normal, SAMPLES_PER_CLASS)
        + rng.sample(pneumonia, SAMPLES_PER_CLASS)
    )

    return selected


def shuffle_patches(image, seed):
    array = np.array(image)

    patch_size = 56

    patches = []

    for y in range(0, IMAGE_SIZE, patch_size):
        for x in range(0, IMAGE_SIZE, patch_size):
            patches.append(
                array[
                    y:y + patch_size,
                    x:x + patch_size
                ].copy()
            )

    rng = random.Random(seed)
    rng.shuffle(patches)

    shuffled = np.zeros_like(array)

    index = 0

    for y in range(0, IMAGE_SIZE, patch_size):
        for x in range(0, IMAGE_SIZE, patch_size):
            shuffled[
                y:y + patch_size,
                x:x + patch_size
            ] = patches[index]

            index += 1

    return Image.fromarray(shuffled)


def blur_image(image):
    return image.filter(
        ImageFilter.GaussianBlur(radius=8)
    )


def occlude_center(image):
    array = np.array(image).copy()

    # Approximate central chest region.
    # This is not anatomical lung segmentation.
    x1 = int(IMAGE_SIZE * 0.15)
    x2 = int(IMAGE_SIZE * 0.85)

    y1 = int(IMAGE_SIZE * 0.15)
    y2 = int(IMAGE_SIZE * 0.85)

    array[y1:y2, x1:x2] = 128

    return Image.fromarray(array)


def predict(model, image):
    tensor = transform(image).unsqueeze(0)
    tensor = tensor.to(DEVICE)

    with torch.inference_mode():
        logits = model(tensor)

        if not torch.isfinite(logits).all():
            raise ValueError("Non-finite logits")

        probabilities = torch.softmax(
            logits, dim=1
        )[0]

    confidence, index = probabilities.max(dim=0)

    return {
        "prediction": CLASS_NAMES[index.item()],
        "confidence": confidence.item(),
        "normal_probability": probabilities[0].item(),
        "pneumonia_probability": probabilities[1].item()
    }


def summarize(results):
    summary = []

    original_predictions = {
        row["image_path"]: row
        for row in results
        if row["experiment"] == "original"
    }

    experiments = [
        "original",
        "shuffled",
        "blurred",
        "occluded"
    ]

    print("\n" + "=" * 75)
    print("EXPERIMENT SUMMARY")
    print("=" * 75)

    for experiment in experiments:
        rows = [
            row for row in results
            if row["experiment"] == experiment
        ]

        if not rows:
            continue

        total = len(rows)

        actual = [row["actual"] for row in rows]
        predicted = [
            row["prediction"] for row in rows
        ]

        agreement = accuracy_score(
            actual, predicted
        )

        avg_confidence = np.mean([
            row["confidence"] for row in rows
        ])

        pneumonia_count = sum(
            row["prediction"] == "PNEUMONIA"
            for row in rows
        )

        high_confidence = sum(
            row["confidence"] >= 0.90
            for row in rows
        )

        prediction_changes = sum(
            row["prediction"]
            != original_predictions[
                row["image_path"]
            ]["prediction"]
            for row in rows
        )

        probability_change = np.mean([
            abs(
                row["pneumonia_probability"]
                - original_predictions[
                    row["image_path"]
                ]["pneumonia_probability"]
            )
            for row in rows
        ])

        matrix = confusion_matrix(
            actual,
            predicted,
            labels=CLASS_NAMES
        )

        print(f"\nExperiment: {experiment.upper()}")
        print(f"Images: {total}")
        print(
            f"Original-label agreement: "
            f"{agreement:.2%}"
        )
        print(
            f"Average confidence: "
            f"{avg_confidence:.2%}"
        )
        print(
            f"Predicted pneumonia: "
            f"{pneumonia_count}/{total}"
        )
        print(
            f"Confidence >= 90%: "
            f"{high_confidence}/{total}"
        )
        print(
            f"Prediction changes: "
            f"{prediction_changes}/{total}"
        )
        print(
            f"Mean absolute pneumonia "
            f"probability change: "
            f"{probability_change:.4f}"
        )

        print("Confusion matrix:")
        print(matrix)

        summary.append({
            "experiment": experiment,
            "images": total,
            "original_label_agreement": agreement,
            "average_confidence": avg_confidence,
            "predicted_pneumonia": pneumonia_count,
            "high_confidence": high_confidence,
            "prediction_changes": prediction_changes,
            "mean_probability_change": probability_change
        })

    return summary


def save_csv(path, rows):
    if not rows:
        return

    with path.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def main():
    OUTPUT_DIR.mkdir(
        parents=True, exist_ok=True
    )

    examples_dir = OUTPUT_DIR / "examples"

    examples_dir.mkdir(
        parents=True, exist_ok=True
    )

    print("Loading DenseNet121...")
    model = load_model()

    print("Model loaded successfully.")

    selected = select_images()

    print(
        f"Selected {len(selected)} images "
        f"({SAMPLES_PER_CLASS} per class)."
    )

    results = []

    print("\n" + "=" * 75)
    print("MEDIVISION - MODEL BEHAVIOR AUDIT")
    print("=" * 75)

    for index, row in enumerate(selected):
        image_path = (
            DATASET_PATH / row["image_path"]
        )

        with Image.open(image_path) as source:
            image = source.convert("RGB").resize(
                (IMAGE_SIZE, IMAGE_SIZE),
                Image.Resampling.BILINEAR
            )

        variants = {
            "original": image,
            "shuffled": shuffle_patches(
                image, SEED + index
            ),
            "blurred": blur_image(image),
            "occluded": occlude_center(image)
        }

        print(
            f"\n[{index + 1}/{len(selected)}] "
            f"{image_path.name} "
            f"| Actual: {row['label']}"
        )

        for experiment, variant in variants.items():
            result = predict(model, variant)

            results.append({
                "image_path": row["image_path"],
                "actual": row["label"],
                "experiment": experiment,
                **result
            })

            print(
                f"  {experiment:<12} "
                f"{result['prediction']:<12} "
                f"{result['confidence']:.2%}"
            )

            # Save two example images per class
            # for visual inspection.
            if index in [
                0, 1,
                SAMPLES_PER_CLASS,
                SAMPLES_PER_CLASS + 1
            ]:
                filename = (
                    f"{index}_{row['label']}"
                    f"_{experiment}.png"
                )

                variant.save(
                    examples_dir / filename
                )

    summary = summarize(results)

    save_csv(
        OUTPUT_DIR / "behavior_results.csv",
        results
    )

    save_csv(
        OUTPUT_DIR / "behavior_summary.csv",
        summary
    )

    print("\n" + "=" * 75)
    print(f"Total predictions: {len(results)}")
    print(f"Results saved to: {OUTPUT_DIR}")
    print("=" * 75)


if __name__ == "__main__":
    main()
