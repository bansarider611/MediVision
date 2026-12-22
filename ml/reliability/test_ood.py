
import sys
import csv
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torchvision import transforms

# Project paths
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ml.model import create_model

MODEL_PATH = ROOT / "ml/checkpoints/best_model.pth"
DATASET_PATH = ROOT / "dataset/ood_test"
OUTPUT_PATH = DATASET_PATH / "ood_results.csv"

DEVICE = torch.device("cpu")
CLASS_NAMES = ["NORMAL", "PNEUMONIA"]

# Same preprocessing as the original model
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


def generate_synthetic_images():
    folder = DATASET_PATH / "synthetic"
    folder.mkdir(parents=True, exist_ok=True)

    Image.new("RGB", (224, 224), "black").save(
        folder / "black.png"
    )

    Image.new("RGB", (224, 224), "white").save(
        folder / "white.png"
    )

    Image.new("RGB", (224, 224), "gray").save(
        folder / "gray.png"
    )

    rng = np.random.default_rng(42)

    noise = rng.integers(
        0, 256,
        size=(224, 224, 3),
        dtype=np.uint8
    )

    Image.fromarray(noise).save(
        folder / "random_noise.png"
    )

    gradient = np.tile(
        np.linspace(0, 255, 224, dtype=np.uint8),
        (224, 1)
    )

    Image.fromarray(gradient).convert("RGB").save(
        folder / "gradient.png"
    )

    print("Synthetic images generated.")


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


def predict_image(model, image_path):
    with Image.open(image_path) as image:
        image = image.convert("RGB")
        tensor = transform(image).unsqueeze(0).to(DEVICE)

    with torch.inference_mode():
        logits = model(tensor)
        probabilities = torch.softmax(logits, dim=1)[0]

    confidence, predicted_index = torch.max(
        probabilities, dim=0
    )

    return {
        "category": image_path.parent.name,
        "filename": image_path.name,
        "prediction": CLASS_NAMES[predicted_index.item()],
        "confidence": confidence.item(),
        "normal_probability": probabilities[0].item(),
        "pneumonia_probability": probabilities[1].item()
    }


def main():
    generate_synthetic_images()

    print("\nLoading DenseNet121...")
    model = load_model()
    print("Model loaded successfully.\n")

    extensions = {".jpg", ".jpeg", ".png"}

    image_paths = sorted([
        path for path in DATASET_PATH.rglob("*")
        if path.is_file()
        and path.suffix.lower() in extensions
    ])

    results = []
    failed = 0

    print("=" * 75)
    print("MEDIVISION - OUT-OF-DISTRIBUTION TEST")
    print("=" * 75)

    for image_path in image_paths:
        try:
            result = predict_image(model, image_path)
            results.append(result)

            print(
                f"{result['filename']:<30} "
                f"{result['prediction']:<12} "
                f"{result['confidence'] * 100:>7.2f}%"
            )

        except Exception as error:
            failed += 1
            print(f"Failed: {image_path.name}: {error}")

    total = len(results)

    if total == 0:
        print("No images successfully tested.")
        return

    pneumonia = sum(
        r["prediction"] == "PNEUMONIA"
        for r in results
    )

    normal = total - pneumonia

    high_90 = sum(
        r["confidence"] >= 0.90 for r in results
    )

    high_95 = sum(
        r["confidence"] >= 0.95 for r in results
    )

    high_99 = sum(
        r["confidence"] >= 0.99 for r in results
    )

    average_confidence = sum(
        r["confidence"] for r in results
    ) / total

    print("\n" + "=" * 75)
    print("TEST SUMMARY")
    print("=" * 75)

    print(f"Total invalid images tested: {total}")
    print(f"Failed image tests: {failed}")
    print(f"Predicted NORMAL: {normal}")
    print(f"Predicted PNEUMONIA: {pneumonia}")
    print(f"Confidence >= 90%: {high_90}")
    print(f"Confidence >= 95%: {high_95}")
    print(f"Confidence >= 99%: {high_99}")
    print(f"Average confidence: {average_confidence:.2%}")
    print("Model rejection mechanism: Not implemented")

    with OUTPUT_PATH.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
