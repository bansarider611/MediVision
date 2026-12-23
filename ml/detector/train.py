
import argparse
import random
import time

import pandas as pd
import torch
from torch import nn
from torch.optim import Adam

from ml.detector.config import (
    BATCH_SIZE,
    EPOCHS,
    LEARNING_RATE,
    PATIENCE,
    SEED,
    CHECKPOINT_DIR,
    CLASS_NAMES
)
from ml.detector.dataloader import create_dataloaders
from ml.detector.model import create_model


def set_seed():
    random.seed(SEED)
    torch.manual_seed(SEED)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(SEED)


def run_epoch(model, loader, criterion, device, optimizer=None,
              max_batches=None):
    training = optimizer is not None

    if training:
        model.train()
        # Keep frozen BatchNorm running statistics unchanged.
        model.features.eval()
    else:
        model.eval()

    total_loss = 0.0
    total_correct = 0
    total_samples = 0

    for batch_index, (images, labels) in enumerate(loader):
        if max_batches is not None and batch_index >= max_batches:
            break

        images = images.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)

        if training:
            optimizer.zero_grad(set_to_none=True)

        with torch.set_grad_enabled(training):
            logits = model(images)

            if not torch.isfinite(logits).all():
                raise RuntimeError("Non-finite model logits")

            loss = criterion(logits, labels)

            if not torch.isfinite(loss):
                raise RuntimeError("Non-finite training loss")

            if training:
                loss.backward()
                optimizer.step()

        batch_size = labels.size(0)
        total_loss += loss.item() * batch_size
        total_correct += (logits.argmax(1) == labels).sum().item()
        total_samples += batch_size

        if training and (batch_index + 1) % 25 == 0:
            print(
                f"Batch {batch_index + 1}/{len(loader)} "
                f"| Loss: {loss.item():.4f}",
                flush=True
            )

    if total_samples == 0:
        raise RuntimeError("No images processed")

    return (
        total_loss / total_samples,
        100.0 * total_correct / total_samples
    )


def train(smoke_test=False):
    set_seed()

    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )

    output_dir = (
        CHECKPOINT_DIR / "smoke_test"
        if smoke_test
        else CHECKPOINT_DIR
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    batch_size = 4 if smoke_test else BATCH_SIZE
    epochs = 1 if smoke_test else EPOCHS
    max_batches = 2 if smoke_test else None

    train_loader, val_loader, _ = create_dataloaders(
        batch_size=batch_size,
        num_workers=0
    )

    model = create_model(
        pretrained=True,
        freeze_backbone=True
    ).to(device)

    criterion = nn.CrossEntropyLoss()

    optimizer = Adam(
        (p for p in model.parameters() if p.requires_grad),
        lr=LEARNING_RATE
    )

    initial_classifier = {
        name: parameter.detach().clone()
        for name, parameter in model.classifier.named_parameters()
    }

    best_val_loss = float("inf")
    best_epoch = 0
    patience_counter = 0
    history = []

    print("=" * 60)
    print("MEDIVISION - MOBILENETV3 DETECTOR TRAINING")
    print("=" * 60)
    print("Device:", device)
    print("Smoke test:", smoke_test)
    print("Training images:", len(train_loader.dataset))
    print("Validation images:", len(val_loader.dataset))
    print("Batch size:", batch_size)
    print("Epochs:", epochs)
    print("Learning rate:", LEARNING_RATE)

    for epoch in range(1, epochs + 1):
        start = time.time()

        print(f"\nEpoch {epoch}/{epochs}", flush=True)

        train_loss, train_acc = run_epoch(
            model,
            train_loader,
            criterion,
            device,
            optimizer=optimizer,
            max_batches=max_batches
        )

        val_loss, val_acc = run_epoch(
            model,
            val_loader,
            criterion,
            device,
            max_batches=max_batches
        )

        elapsed = time.time() - start

        print(f"Train loss: {train_loss:.4f}")
        print(f"Train accuracy: {train_acc:.2f}%")
        print(f"Val loss: {val_loss:.4f}")
        print(f"Val accuracy: {val_acc:.2f}%")
        print(f"Epoch time: {elapsed:.2f}s")

        history.append({
            "epoch": epoch,
            "train_loss": train_loss,
            "train_accuracy": train_acc,
            "val_loss": val_loss,
            "val_accuracy": val_acc,
            "epoch_time_seconds": elapsed
        })

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_epoch = epoch
            patience_counter = 0

            torch.save(
                model.state_dict(),
                output_dir / "best_model.pth"
            )
            print("Best model saved!")
        else:
            patience_counter += 1
            print(
                f"Early stopping: "
                f"{patience_counter}/{PATIENCE}"
            )

        torch.save({
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "best_val_loss": best_val_loss,
            "best_epoch": best_epoch,
            "patience_counter": patience_counter,
            "class_names": CLASS_NAMES
        }, output_dir / "last_checkpoint.pth")

        pd.DataFrame(history).to_csv(
            output_dir / "training_history.csv",
            index=False
        )

        if patience_counter >= PATIENCE:
            print("Early stopping triggered.")
            break

    if smoke_test:
        changed = any(
            not torch.equal(
                parameter.detach(),
                initial_classifier[name]
            )
            for name, parameter in model.classifier.named_parameters()
        )

        assert changed, "Classifier weights did not update"
        assert all(
            parameter.grad is None
            for parameter in model.features.parameters()
        ), "Frozen backbone received gradients"

        print("Classifier update: PASSED")
        print("Frozen backbone gradients: PASSED")

    print("\nTRAINING SUMMARY")
    print("Best epoch:", best_epoch)
    print(f"Best validation loss: {best_val_loss:.4f}")
    print("Checkpoint directory:", output_dir)
    print("Training completed successfully!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--smoke-test",
        action="store_true"
    )
    args = parser.parse_args()
    train(smoke_test=args.smoke_test)
