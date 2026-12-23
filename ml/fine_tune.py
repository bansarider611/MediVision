
import argparse
import copy
import csv
import hashlib
import random
import time

from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score
)

from model import create_model
from dataloader import create_dataloaders
from loss import create_loss_function


SEED = 42
BATCH_SIZE = 32
EPOCHS = 15
PATIENCE = 4

BACKBONE_LR = 0.00001
CLASSIFIER_LR = 0.0001
WEIGHT_DECAY = 0.0001

V1_SHA256 = (
    "e5c2220b58178cb4f17c86b271d4b890fa"
    "6251074c388713d5712c5eeba81565"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


def set_seed():

    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(SEED)


def prepare_model(checkpoint):

    checkpoint = Path(checkpoint)

    assert checkpoint.is_file(), (
        "V1 checkpoint missing"
    )

    digest = hashlib.sha256(
        checkpoint.read_bytes()
    ).hexdigest()

    assert digest == V1_SHA256, (
        "V1 checkpoint hash mismatch"
    )

    model = create_model(
        pretrained=False,
        freeze_backbone=True
    )

    state_dict = torch.load(
        checkpoint,
        map_location="cpu",
        weights_only=True
    )

    model.load_state_dict(
        state_dict,
        strict=True
    )

    # Unfreeze the final dense block
    for param in model.features.denseblock4.parameters():
        param.requires_grad = True

    # Unfreeze final normalization
    for param in model.features.norm5.parameters():
        param.requires_grad = True

    # Keep classifier trainable
    for param in model.classifier.parameters():
        param.requires_grad = True

    return model.to(DEVICE)


def create_optimizer(model):

    backbone_parameters = [
        p for p in model.features.parameters()
        if p.requires_grad
    ]

    return torch.optim.AdamW(
        [
            {
                "params": backbone_parameters,
                "lr": BACKBONE_LR
            },
            {
                "params": model.classifier.parameters(),
                "lr": CLASSIFIER_LR
            }
        ],
        weight_decay=WEIGHT_DECAY
    )


def run_epoch(
    model,
    loader,
    criterion,
    optimizer=None,
    max_batches=None
):

    training = optimizer is not None

    if training:

        model.train()

        # Keep frozen feature layers in eval mode
        model.features.eval()

        # Enable training in unfrozen layers
        model.features.denseblock4.train()
        model.features.norm5.train()

    else:
        model.eval()

    total_loss = 0.0
    total_weight = 0.0

    all_labels = []
    all_predictions = []

    for batch_idx, (images, labels) in enumerate(loader):

        if (
            max_batches is not None
            and batch_idx >= max_batches
        ):
            break

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        if training:
            optimizer.zero_grad(set_to_none=True)

        with torch.set_grad_enabled(training):

            logits = model(images)

            loss = criterion(logits, labels)

            if not torch.isfinite(loss):
                raise RuntimeError(
                    "Non-finite training loss"
                )

            if training:

                loss.backward()

                torch.nn.utils.clip_grad_norm_(
                    [
                        p for p in model.parameters()
                        if p.requires_grad
                    ],
                    max_norm=1.0
                )

                optimizer.step()

        # Correct weighted-loss aggregation
        if criterion.weight is not None:

            batch_weight = (
                criterion.weight[labels]
                .sum()
                .item()
            )

        else:
            batch_weight = labels.size(0)

        total_loss += loss.item() * batch_weight
        total_weight += batch_weight

        predictions = logits.argmax(dim=1)

        all_labels.extend(
            labels.detach().cpu().tolist()
        )

        all_predictions.extend(
            predictions.detach().cpu().tolist()
        )

        if training and (batch_idx + 1) % 25 == 0:

            print(
                f"Batch {batch_idx + 1}/{len(loader)}"
                f" | Loss: {loss.item():.4f}",
                flush=True
            )

    tn, fp, fn, tp = confusion_matrix(
        all_labels,
        all_predictions,
        labels=[0, 1]
    ).ravel()

    return {
        "loss": total_loss / total_weight,

        "accuracy": accuracy_score(
            all_labels,
            all_predictions
        ),

        "balanced_accuracy": balanced_accuracy_score(
            all_labels,
            all_predictions
        ),

        "f1": f1_score(
            all_labels,
            all_predictions,
            zero_division=0
        ),

        "sensitivity": tp / max(tp + fn, 1),

        "specificity": tn / max(tn + fp, 1),

        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp)
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--checkpoint",
        required=True
    )

    parser.add_argument(
        "--output-dir",
        required=True
    )

    parser.add_argument(
        "--smoke-test",
        action="store_true"
    )

    args = parser.parse_args()

    set_seed()

    output_dir = Path(args.output_dir)

    if args.smoke_test:
        output_dir = output_dir / "smoke_test"

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    if (
        output_dir / "best_model.pth"
    ).exists():

        raise FileExistsError(
            "Output already contains a trained model. "
            "Use a new output directory."
        )

    batch_size = 4 if args.smoke_test else BATCH_SIZE

    epochs = 1 if args.smoke_test else EPOCHS

    max_batches = 2 if args.smoke_test else None

    train_loader, val_loader, _ = create_dataloaders(
        batch_size=batch_size,
        num_workers=0
    )

    model = prepare_model(args.checkpoint)

    criterion = create_loss_function(DEVICE)

    optimizer = create_optimizer(model)

    total_params = sum(
        p.numel() for p in model.parameters()
    )

    trainable_params = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    print("=" * 60)
    print("MEDIVISION DENSENET121 V2 FINE-TUNING")
    print("=" * 60)

    print("Device:", DEVICE)
    print("Smoke test:", args.smoke_test)
    print("Training images:", len(train_loader.dataset))
    print("Validation images:", len(val_loader.dataset))
    print("Total parameters:", total_params)
    print("Trainable parameters:", trainable_params)
    print("Batch size:", batch_size)
    print("Epochs:", epochs)
    print("Backbone LR:", BACKBONE_LR)
    print("Classifier LR:", CLASSIFIER_LR)
    print("Output directory:", output_dir)

    # Save initial parameters for smoke verification
    if args.smoke_test:

        initial_classifier = (
            model.classifier.weight.detach().clone()
        )

        initial_backbone = (
            model.features.denseblock4
            .denselayer1.conv1.weight.detach().clone()
        )

    best_val_loss = float("inf")
    best_epoch = 0
    patience_counter = 0

    history = []

    training_start = time.time()

    for epoch in range(1, epochs + 1):

        epoch_start = time.time()

        print(f"\nEpoch {epoch}/{epochs}")

        train_metrics = run_epoch(
            model,
            train_loader,
            criterion,
            optimizer=optimizer,
            max_batches=max_batches
        )

        val_metrics = run_epoch(
            model,
            val_loader,
            criterion,
            max_batches=max_batches
        )

        elapsed = time.time() - epoch_start

        row = {
            "epoch": epoch,
            "epoch_time_seconds": elapsed,

            **{
                f"train_{key}": value
                for key, value in train_metrics.items()
            },

            **{
                f"val_{key}": value
                for key, value in val_metrics.items()
            }
        }

        history.append(row)

        print(
            f"Train loss: {train_metrics['loss']:.4f}"
            f" | Accuracy: {train_metrics['accuracy']:.2%}"
        )

        print(
            f"Val loss: {val_metrics['loss']:.4f}"
            f" | Accuracy: {val_metrics['accuracy']:.2%}"
        )

        print(
            f"Val sensitivity: "
            f"{val_metrics['sensitivity']:.2%}"
        )

        print(
            f"Val specificity: "
            f"{val_metrics['specificity']:.2%}"
        )

        print(
            f"Val balanced accuracy: "
            f"{val_metrics['balanced_accuracy']:.2%}"
        )

        print(f"Epoch time: {elapsed:.2f}s")

        if val_metrics["loss"] < best_val_loss:

            best_val_loss = val_metrics["loss"]
            best_epoch = epoch
            patience_counter = 0

            torch.save(
                model.state_dict(),
                output_dir / "best_model.pth"
            )

            print("Best model saved")

        else:

            patience_counter += 1

            print(
                f"Early stopping counter: "
                f"{patience_counter}/{PATIENCE}"
            )

        torch.save(
            {
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "optimizer_state_dict": optimizer.state_dict(),
                "best_val_loss": best_val_loss,
                "best_epoch": best_epoch,
                "patience_counter": patience_counter
            },
            output_dir / "last_checkpoint.pth"
        )

        with open(
            output_dir / "training_history.csv",
            "w",
            newline=""
        ) as f:

            writer = csv.DictWriter(
                f,
                fieldnames=list(history[0].keys())
            )

            writer.writeheader()
            writer.writerows(history)

        if patience_counter >= PATIENCE:
            print("Early stopping triggered")
            break

    if args.smoke_test:

        assert not torch.equal(
            initial_classifier,
            model.classifier.weight.detach()
        )

        assert not torch.equal(
            initial_backbone,
            model.features.denseblock4
            .denselayer1.conv1.weight.detach()
        )

        assert all(
            p.grad is None
            for p in model.parameters()
            if not p.requires_grad
        )

        print("\nClassifier weight update: PASSED")
        print("Backbone weight update: PASSED")
        print("Frozen gradient check: PASSED")

    print("\n" + "=" * 60)
    print("FINE-TUNING COMPLETED")
    print("=" * 60)

    print("Best epoch:", best_epoch)
    print("Best validation loss:", best_val_loss)

    print(
        "Total training time:",
        round((time.time() - training_start) / 60, 2),
        "minutes"
    )


if __name__ == "__main__":
    main()
