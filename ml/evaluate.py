
import torch
import numpy as np


def evaluate_model(model, test_loader, device):

    model.eval()

    y_true = []
    y_pred = []
    y_prob = []

    print("Starting model evaluation...\n")

    with torch.no_grad():

        for batch_index, (images, labels) in enumerate(test_loader):

            # Move images to device
            images = images.to(device)

            # Forward pass
            logits = model(images)

            # Check model outputs
            if not torch.isfinite(logits).all():
                raise ValueError("Non-finite logits detected!")

            # Convert logits into probabilities
            probabilities = torch.softmax(logits, dim=1)

            # Get predicted class
            predictions = torch.argmax(probabilities, dim=1)

            # Get pneumonia probabilities
            pneumonia_probs = probabilities[:, 1]

            # Store actual labels
            y_true.extend(labels.cpu().tolist())

            # Store predicted labels
            y_pred.extend(predictions.cpu().tolist())

            # Store pneumonia probabilities
            y_prob.extend(pneumonia_probs.cpu().tolist())

            print(
                f"Batch {batch_index + 1}/{len(test_loader)} "
                f"completed"
            )

    print("\nModel evaluation completed!")

    return (
        np.array(y_true),
        np.array(y_pred),
        np.array(y_prob)
    )


from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score
)


def calculate_metrics(y_true, y_pred, y_prob):

    # Confusion matrix
    cm = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1]
    )

    tn, fp, fn, tp = cm.ravel()

    # Accuracy
    accuracy = accuracy_score(y_true, y_pred)

    # Precision
    precision = precision_score(
        y_true,
        y_pred,
        pos_label=1,
        zero_division=0
    )

    # Recall / Sensitivity
    recall = recall_score(
        y_true,
        y_pred,
        pos_label=1,
        zero_division=0
    )

    # Specificity
    specificity = (
        tn / (tn + fp)
        if (tn + fp) > 0
        else 0.0
    )

    # Binary F1-score
    f1 = f1_score(
        y_true,
        y_pred,
        pos_label=1,
        zero_division=0
    )

    # Macro F1-score
    macro_f1 = f1_score(
        y_true,
        y_pred,
        average="macro",
        zero_division=0
    )

    # Weighted F1-score
    weighted_f1 = f1_score(
        y_true,
        y_pred,
        average="weighted",
        zero_division=0
    )

    # ROC-AUC
    auc = roc_auc_score(y_true, y_prob)

    metrics = {
        "total_images": int(len(y_true)),
        "correct_predictions": int(tp + tn),
        "incorrect_predictions": int(fp + fn),

        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "specificity": float(specificity),
        "f1_score": float(f1),
        "macro_f1": float(macro_f1),
        "weighted_f1": float(weighted_f1),
        "roc_auc": float(auc),

        "true_positives": int(tp),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn)
    }

    return metrics, cm


from pathlib import Path
import matplotlib.pyplot as plt

from sklearn.metrics import (
    ConfusionMatrixDisplay,
    roc_curve
)


def plot_confusion_matrix(cm, output_dir):

    output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    fig, ax = plt.subplots(figsize=(7, 6))

    display = ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["NORMAL", "PNEUMONIA"]
    )

    display.plot(
        cmap="Blues",
        values_format="d",
        ax=ax,
        colorbar=False
    )

    ax.set_title(
        "MediVision - Confusion Matrix",
        fontsize=15
    )

    fig.tight_layout()

    save_path = output_dir / "confusion_matrix.png"

    fig.savefig(
        save_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()
    plt.close(fig)

    print("Confusion matrix saved:", save_path)


def plot_roc_curve(y_true, y_prob, output_dir):

    output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    fpr, tpr, thresholds = roc_curve(
        y_true,
        y_prob
    )

    auc = roc_auc_score(y_true, y_prob)

    fig, ax = plt.subplots(figsize=(8, 6))

    ax.plot(
        fpr,
        tpr,
        linewidth=2,
        label=f"DenseNet121 (AUC = {auc:.4f})"
    )

    ax.plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        label="Random Classifier"
    )

    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")

    ax.set_title("MediVision - ROC Curve")

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.05)

    ax.legend(loc="lower right")

    ax.grid(alpha=0.3)

    fig.tight_layout()

    save_path = output_dir / "roc_curve.png"

    fig.savefig(
        save_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()
    plt.close(fig)

    print("ROC curve saved:", save_path)


import json
import pandas as pd

from sklearn.metrics import classification_report


def save_evaluation_results(
    metrics,
    y_true,
    y_pred,
    y_prob,
    manifest_path,
    output_dir
):

    output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # 1. Save overall metrics
    with open(
        output_dir / "metrics.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(metrics, file, indent=4)

    # 2. Generate classification report
    report = classification_report(
        y_true,
        y_pred,
        labels=[0, 1],
        target_names=["NORMAL", "PNEUMONIA"],
        output_dict=True,
        zero_division=0
    )

    report_df = pd.DataFrame(report).transpose()

    # Correct the accuracy summary row
    report_df.loc[
        "accuracy",
        ["precision", "recall"]
    ] = np.nan

    report_df.loc[
        "accuracy", "support"
    ] = len(y_true)

    report_df.to_csv(
        output_dir / "classification_report.csv"
    )

    # 3. Save readable classification report
    report_text = classification_report(
        y_true,
        y_pred,
        labels=[0, 1],
        target_names=["NORMAL", "PNEUMONIA"],
        digits=4,
        zero_division=0
    )

    with open(
        output_dir / "classification_report.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(report_text)

    # 4. Load original test manifest
    manifest = pd.read_csv(manifest_path)

    assert len(manifest) == len(y_true)

    class_to_idx = {
        "NORMAL": 0,
        "PNEUMONIA": 1
    }

    expected_labels = (
        manifest["label"]
        .map(class_to_idx)
        .to_numpy()
    )

    assert np.array_equal(
        expected_labels,
        y_true
    ), "Manifest and prediction order mismatch!"

    # 5. Store individual predictions
    class_names = np.array([
        "NORMAL",
        "PNEUMONIA"
    ])

    predictions_df = pd.DataFrame({

        "image_path": manifest["image_path"],

        "actual_label": class_names[y_true],

        "predicted_label": class_names[y_pred],

        "normal_probability": 1 - y_prob,

        "pneumonia_probability": y_prob,

        "confidence": np.where(
            y_pred == 1,
            y_prob,
            1 - y_prob
        ),

        "correct": y_true == y_pred,

        "error_type": np.select(
            [
                (y_true == 0) & (y_pred == 1),
                (y_true == 1) & (y_pred == 0)
            ],
            [
                "False Positive",
                "False Negative"
            ],
            default="Correct"
        )
    })

    predictions_df.to_csv(
        output_dir / "predictions.csv",
        index=False
    )

    print("All evaluation results saved!")

    return report_text, predictions_df


import argparse

from model import create_model
from dataloader import create_dataloaders
from dataset import MANIFEST_PATH


def main():

    parser = argparse.ArgumentParser(
        description="MediVision Model Evaluation"
    )

    parser.add_argument(
        "--checkpoint",
        type=str,
        required=True
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default="ml/evaluation"
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=32
    )

    args = parser.parse_args()

    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )

    print("=" * 60)
    print("MEDIVISION EVALUATION PIPELINE")
    print("=" * 60)

    print("Device:", device)
    print("Checkpoint:", args.checkpoint)

    # Load trained model
    model = create_model(
        pretrained=False,
        freeze_backbone=True
    )

    state_dict = torch.load(
        args.checkpoint,
        map_location="cpu",
        weights_only=True
    )

    model.load_state_dict(state_dict)

    model = model.to(device)
    model.eval()

    # Load test dataset
    _, _, test_loader = create_dataloaders(
        batch_size=args.batch_size,
        num_workers=0
    )

    # Perform inference
    y_true, y_pred, y_prob = evaluate_model(
        model,
        test_loader,
        device
    )

    # Calculate metrics
    metrics, cm = calculate_metrics(
        y_true,
        y_pred,
        y_prob
    )

    # Generate evaluation graphs
    plot_confusion_matrix(
        cm,
        args.output_dir
    )

    plot_roc_curve(
        y_true,
        y_prob,
        args.output_dir
    )

    # Save evaluation results
    report_text, _ = save_evaluation_results(
        metrics,
        y_true,
        y_pred,
        y_prob,
        MANIFEST_PATH / "test_unique.csv",
        args.output_dir
    )

    print("\nCLASSIFICATION REPORT")
    print(report_text)

    print("\nFINAL METRICS")
    print(json.dumps(metrics, indent=4))

    print("\nEvaluation completed successfully!")


if __name__ == "__main__":
    main()
