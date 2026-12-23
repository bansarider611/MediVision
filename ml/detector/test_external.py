
import argparse
import hashlib
from pathlib import Path

import pandas as pd
import torch

from PIL import Image

from ml.detector.config import (
    CHECKPOINT_DIR,
    MANIFEST_DIR,
    SUPPORTED_EXTENSIONS
)

from ml.detector.model import create_model
from ml.detector.transforms import eval_transform


EXPECTED_LABELS = {
    "photos": 0,
    "grayscale_photos": 0,
    "documents": 0,
    "other_xrays": 0,
    "ct_mri": 0,
    "lateral_chest": 0,
    "pediatric_frontal_chest": 1,
    "adult_frontal_chest": None
}


def evaluate_external(dataset_dir, threshold=0.5):

    dataset_dir = Path(dataset_dir)

    if not dataset_dir.is_dir():
        raise FileNotFoundError(dataset_dir)

    device = torch.device(
        "cuda" if torch.cuda.is_available()
        else "cpu"
    )

    model = create_model(
        pretrained=False,
        freeze_backbone=True
    )

    state_dict = torch.load(
        CHECKPOINT_DIR / "best_model.pth",
        map_location="cpu",
        weights_only=True
    )

    model.load_state_dict(state_dict, strict=True)
    model.to(device)
    model.eval()

    known_hashes = set()

    for split in ["train", "val", "test"]:

        manifest = pd.read_csv(
            MANIFEST_DIR / f"{split}.csv"
        )

        known_hashes.update(manifest["image_hash"])

    seen_hashes = set()
    results = []
    skipped = []

    print("=" * 60)
    print("MEDIVISION - EXTERNAL RELIABILITY TEST")
    print("=" * 60)

    print("Device:", device)
    print("Threshold:", threshold)

    for category, expected in EXPECTED_LABELS.items():

        folder = dataset_dir / category

        if not folder.is_dir():
            print("Missing category:", category)
            continue

        print(f"\nCATEGORY: {category}")
        print("-" * 60)

        for path in sorted(folder.rglob("*")):

            if not path.is_file():
                continue

            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue

            try:

                digest = hashlib.sha256(
                    path.read_bytes()
                ).hexdigest()

                if digest in known_hashes:
                    skipped.append({
                        "file": str(path),
                        "reason": "Existing dataset image"
                    })
                    continue

                if digest in seen_hashes:
                    skipped.append({
                        "file": str(path),
                        "reason": "Duplicate challenge image"
                    })
                    continue

                with Image.open(path) as image:

                    image = image.convert("RGB")

                    tensor = eval_transform(
                        image
                    ).unsqueeze(0).to(device)

                with torch.inference_mode():

                    logits = model(tensor)

                    if not torch.isfinite(logits).all():
                        raise RuntimeError("Non-finite logits")

                    probability = torch.softmax(
                        logits,
                        dim=1
                    )[0, 1].item()

                predicted = int(
                    probability >= threshold
                )

                decision = (
                    "ACCEPTED"
                    if predicted == 1
                    else "REJECTED"
                )

                correct = (
                    predicted == expected
                    if expected is not None
                    else None
                )

                results.append({
                    "category": category,
                    "filename": path.name,
                    "expected_label": expected,
                    "predicted_label": predicted,
                    "chest_probability": probability,
                    "decision": decision,
                    "correct": correct
                })

                seen_hashes.add(digest)

                print(
                    f"{path.name}: "
                    f"{decision} | "
                    f"Chest score: {probability:.6f}"
                )

            except Exception as error:

                skipped.append({
                    "file": str(path),
                    "reason": str(error)
                })

                print(f"ERROR: {path.name}: {error}")

    if not results:
        raise RuntimeError("No challenge images evaluated")

    df = pd.DataFrame(results)

    scored = df[df["expected_label"].notna()]

    invalid = scored[scored["expected_label"] == 0]
    valid = scored[scored["expected_label"] == 1]

    false_accepted = invalid[
        invalid["predicted_label"] == 1
    ]

    false_rejected = valid[
        valid["predicted_label"] == 0
    ]

    print("\n" + "=" * 60)
    print("EXTERNAL TEST SUMMARY")
    print("=" * 60)

    print("Total images evaluated:", len(df))
    print("Scored images:", len(scored))
    print("Skipped images:", len(skipped))
    print("False acceptances:", len(false_accepted))
    print("False rejections:", len(false_rejected))

    if len(invalid):

        rejection = (
            invalid["predicted_label"] == 0
        ).mean()

        print(
            f"Invalid rejection: {rejection * 100:.2f}%"
        )

    if len(valid):

        acceptance = (
            valid["predicted_label"] == 1
        ).mean()

        print(
            f"Valid acceptance: {acceptance * 100:.2f}%"
        )

    print("\nCATEGORY-WISE RESULTS")

    print(
        df.groupby("category").agg(
            total=("filename", "size"),
            accepted=("predicted_label", "sum"),
            mean_chest_score=("chest_probability", "mean")
        ).to_string()
    )

    output_dir = (
        CHECKPOINT_DIR / "evaluation" / "external"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        output_dir / "external_predictions.csv",
        index=False
    )

    pd.DataFrame(
        skipped,
        columns=["file", "reason"]
    ).to_csv(
        output_dir / "skipped_images.csv",
        index=False
    )

    scored[scored["correct"] == False].to_csv(
        output_dir / "incorrect_predictions.csv",
        index=False
    )

    print("\nResults saved to:", output_dir)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset-dir",
        required=True
    )

    parser.add_argument(
        "--threshold",
        type=float,
        default=0.5
    )

    args = parser.parse_args()

    if not 0 < args.threshold < 1:
        parser.error("Threshold must be between 0 and 1")

    evaluate_external(
        args.dataset_dir,
        args.threshold
    )
