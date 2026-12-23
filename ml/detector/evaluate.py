
import argparse
import json
import time

import numpy as np
import pandas as pd
import torch
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
    roc_curve,
    ConfusionMatrixDisplay
)

from ml.detector.config import (
    CHECKPOINT_DIR,
    CLASS_NAMES
)

from ml.detector.dataloader import create_dataloaders
from ml.detector.model import create_model


def evaluate(split="val", threshold=0.5):

    device = torch.device(
        "cuda" if torch.cuda.is_available()
        else "cpu"
    )

    checkpoint_path = CHECKPOINT_DIR / "best_model.pth"

    if not checkpoint_path.is_file():
        raise FileNotFoundError(checkpoint_path)

    output_dir = CHECKPOINT_DIR / "evaluation" / split
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("MEDIVISION - DETECTOR EVALUATION")
    print("=" * 60)

    print("Device:", device)
    print("Split:", split)
    print("Threshold:", threshold)

    _, val_loader, test_loader = create_dataloaders()

    loader = val_loader if split == "val" else test_loader

    model = create_model(
        pretrained=False,
        freeze_backbone=True
    )

    state_dict = torch.load(
        checkpoint_path,
        map_location="cpu",
        weights_only=True
    )

    model.load_state_dict(state_dict, strict=True)
    model.to(device)
    model.eval()

    print("Model loaded successfully!")
    print("Images:", len(loader.dataset))

    all_labels = []
    all_probabilities = []

    start = time.time()

    with torch.inference_mode():

        for batch_index, (images, labels) in enumerate(loader):

            images = images.to(device)

            logits = model(images)

            assert torch.isfinite(logits).all()

            probabilities = torch.softmax(
                logits,
                dim=1
            )

            all_labels.extend(labels.tolist())

            all_probabilities.extend(
                probabilities[:, 1].cpu().tolist()
            )

            if (batch_index + 1) % 10 == 0:
                print(
                    f"Batch {batch_index + 1}/{len(loader)}"
                )

    y_true = np.array(all_labels)
    y_prob = np.array(all_probabilities)

    y_pred = (y_prob >= threshold).astype(int)

    assert len(y_true) == len(loader.dataset)

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1]
    ).ravel()

    accuracy = accuracy_score(y_true, y_pred)

    precision = precision_score(
        y_true, y_pred, zero_division=0
    )

    recall = recall_score(
        y_true, y_pred, zero_division=0
    )

    f1 = f1_score(
        y_true, y_pred, zero_division=0
    )

    specificity = tn / (tn + fp)
    false_acceptance_rate = fp / (fp + tn)
    false_rejection_rate = fn / (fn + tp)

    auc = roc_auc_score(y_true, y_prob)

    metrics = {
        "split": split,
        "threshold": threshold,
        "total_images": len(y_true),
        "accuracy": float(accuracy),
        "precision": float(precision),
        "chest_xray_acceptance_rate": float(recall),
        "invalid_image_rejection_rate": float(specificity),
        "false_acceptance_rate": float(false_acceptance_rate),
        "false_rejection_rate": float(false_rejection_rate),
        "f1_score": float(f1),
        "roc_auc": float(auc),
        "true_negative": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
        "true_positive": int(tp),
        "evaluation_time_seconds": time.time() - start
    }

    print("\nEVALUATION RESULTS")
    print("-" * 60)

    print(f"Accuracy: {accuracy * 100:.2f}%")
    print(f"Precision: {precision * 100:.2f}%")
    print(f"Chest X-ray acceptance: {recall * 100:.2f}%")
    print(f"Invalid image rejection: {specificity * 100:.2f}%")
    print(f"False acceptance: {false_acceptance_rate * 100:.2f}%")
    print(f"False rejection: {false_rejection_rate * 100:.2f}%")
    print(f"F1 score: {f1 * 100:.2f}%")
    print(f"ROC-AUC: {auc:.6f}")

    print("\nCONFUSION MATRIX")
    print("Correctly rejected invalid images:", tn)
    print("Incorrectly accepted invalid images:", fp)
    print("Incorrectly rejected chest X-rays:", fn)
    print("Correctly accepted chest X-rays:", tp)

    report = classification_report(
        y_true,
        y_pred,
        labels=[0, 1],
        target_names=CLASS_NAMES,
        zero_division=0
    )

    print("\nCLASSIFICATION REPORT")
    print(report)

    with open(output_dir / "metrics.json", "w") as file:
        json.dump(metrics, file, indent=4)

    (output_dir / "classification_report.txt").write_text(
        report,
        encoding="utf-8"
    )

    # Preserve source information for error analysis.
    results = loader.dataset.data.copy()

    results["chest_xray_probability"] = y_prob
    results["predicted_label"] = y_pred
    results["correct"] = y_true == y_pred

    results.to_csv(
        output_dir / "predictions.csv",
        index=False
    )

    errors = results[~results["correct"]]

    errors.to_csv(
        output_dir / "incorrect_predictions.csv",
        index=False
    )

    # Evaluate each dataset source separately.
    if "source" in results.columns:

        source_metrics = results.groupby("source").agg(
            total=("correct", "size"),
            correct=("correct", "sum"),
            accuracy=("correct", "mean")
        )

        source_metrics.to_csv(
            output_dir / "source_metrics.csv"
        )

        print("\nSOURCE-WISE RESULTS")
        print(source_metrics.to_string())

    # Confusion matrix plot.
    fig, ax = plt.subplots(figsize=(7, 6))

    ConfusionMatrixDisplay(
        confusion_matrix=np.array([[tn, fp], [fn, tp]]),
        display_labels=CLASS_NAMES
    ).plot(
        ax=ax,
        cmap="Blues",
        colorbar=False
    )

    ax.set_title("MobileNetV3 Detector - Confusion Matrix")

    fig.tight_layout()

    fig.savefig(
        output_dir / "confusion_matrix.png",
        dpi=200
    )

    plt.close(fig)

    # ROC curve.
    fpr, tpr, _ = roc_curve(y_true, y_prob)

    plt.figure(figsize=(7, 6))

    plt.plot(
        fpr,
        tpr,
        label=f"AUC = {auc:.6f}"
    )

    plt.plot([0, 1], [0, 1], "--")

    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("Chest X-ray Detector - ROC Curve")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        output_dir / "roc_curve.png",
        dpi=200
    )

    plt.close()

    print("\nIncorrect predictions:", len(errors))
    print("Results saved to:", output_dir)
    print("EVALUATION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--split",
        choices=["val", "test"],
        default="val"
    )

    parser.add_argument(
        "--threshold",
        type=float,
        default=0.5
    )

    args = parser.parse_args()

    if not 0 < args.threshold < 1:
        parser.error("Threshold must be between 0 and 1")

    evaluate(
        split=args.split,
        threshold=args.threshold
    )
