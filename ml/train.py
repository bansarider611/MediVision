import argparse
import random
import time
from pathlib import Path

import pandas as pd
import torch
import torch.optim as optim

from model import create_model, CLASS_NAMES
from dataloader import create_dataloaders
from loss import create_loss_function


# Training configuration
BATCH_SIZE = 32
LEARNING_RATE = 0.001
MAX_EPOCHS = 10
PATIENCE = 3
RANDOM_SEED = 42

BASE_DIR = Path(__file__).resolve().parent.parent

CHECKPOINT_DIR = BASE_DIR / "ml" / "checkpoints"


def set_seed():

    random.seed(RANDOM_SEED)
    torch.manual_seed(RANDOM_SEED)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(RANDOM_SEED)


def train_one_epoch(
    model, loader, criterion,
    optimizer, device, max_batches=None
):

    model.train()

    # Preserve frozen backbone statistics
    model.features.eval()

    total_loss = 0.0
    total_weight = 0.0
    correct = 0
    total_samples = 0

    for batch_index, (images, labels) in enumerate(loader):

        if max_batches is not None:
            if batch_index >= max_batches:
                break

        images = images.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()

        # Forward pass
        logits = model(images)

        # Calculate loss
        loss = criterion(logits, labels)

        # Backward pass
        loss.backward()

        # Update classifier weights
        optimizer.step()

        # Calculate weighted epoch loss
        batch_weight = criterion.weight[labels].sum().item()

        total_loss += loss.item() * batch_weight
        total_weight += batch_weight

        # Calculate accuracy
        predictions = logits.argmax(dim=1)

        correct += (predictions == labels).sum().item()
        total_samples += labels.size(0)

        if (batch_index + 1) % 20 == 0:

            print(
                f"Batch {batch_index + 1}/{len(loader)} "
                f"| Loss: {loss.item():.4f}",
                flush=True
            )

    epoch_loss = total_loss / total_weight

    epoch_accuracy = correct / total_samples * 100

    return epoch_loss, epoch_accuracy


def validate_one_epoch(
    model, loader, criterion,
    device, max_batches=None
):

    model.eval()

    total_loss = 0.0
    total_weight = 0.0
    correct = 0
    total_samples = 0

    with torch.no_grad():

        for batch_index, (images, labels) in enumerate(loader):

            if max_batches is not None:
                if batch_index >= max_batches:
                    break

            images = images.to(device)
            labels = labels.to(device)

            logits = model(images)

            loss = criterion(logits, labels)

            batch_weight = criterion.weight[labels].sum().item()

            total_loss += loss.item() * batch_weight
            total_weight += batch_weight

            predictions = logits.argmax(dim=1)

            correct += (predictions == labels).sum().item()
            total_samples += labels.size(0)

    epoch_loss = total_loss / total_weight

    epoch_accuracy = correct / total_samples * 100

    return epoch_loss, epoch_accuracy


def train_model(smoke_test=False):

    set_seed()

    device = torch.device(
        "cuda" if torch.cuda.is_available()
        else "cpu"
    )

    # Separate smoke-test files from real model files
    output_dir = (
        CHECKPOINT_DIR / "smoke_test"
        if smoke_test else CHECKPOINT_DIR
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    batch_size = 4 if smoke_test else BATCH_SIZE

    epochs = 1 if smoke_test else MAX_EPOCHS

    max_batches = 2 if smoke_test else None

    print("MEDIVISION MODEL TRAINING")
    print("-" * 50)

    print("Device:", device)
    print("Smoke test:", smoke_test)
    print("Batch size:", batch_size)
    print("Maximum epochs:", epochs)
    print("Learning rate:", LEARNING_RATE)

    train_loader, val_loader, _ = create_dataloaders(
        batch_size=batch_size
    )

    model = create_model(
        pretrained=True,
        freeze_backbone=True
    ).to(device)

    criterion = create_loss_function(device)

    optimizer = optim.Adam(
        model.classifier.parameters(),
        lr=LEARNING_RATE
    )

    best_val_loss = float("inf")
    best_epoch = 0
    patience_counter = 0

    history = []

    # Save initial classifier for smoke-test verification
    initial_classifier = {
        name: param.detach().clone()
        for name, param in model.classifier.named_parameters()
    }

    training_start = time.time()

    for epoch in range(1, epochs + 1):

        epoch_start = time.time()

        print(f"\nEpoch {epoch}/{epochs}")
        print("-" * 50)

        train_loss, train_acc = train_one_epoch(
            model,
            train_loader,
            criterion,
            optimizer,
            device,
            max_batches
        )

        val_loss, val_acc = validate_one_epoch(
            model,
            val_loader,
            criterion,
            device,
            max_batches
        )

        epoch_time = time.time() - epoch_start

        print(f"Training Loss: {train_loss:.4f}")
        print(f"Training Accuracy: {train_acc:.2f}%")
        print(f"Validation Loss: {val_loss:.4f}")
        print(f"Validation Accuracy: {val_acc:.2f}%")
        print(f"Epoch Time: {epoch_time:.2f} seconds")

        history.append({
            "epoch": epoch,
            "train_loss": train_loss,
            "train_accuracy": train_acc,
            "val_loss": val_loss,
            "val_accuracy": val_acc,
            "epoch_time": epoch_time
        })

        # Save best model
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
                f"Early stopping counter: "
                f"{patience_counter}/{PATIENCE}"
            )

        # Save latest training checkpoint
        torch.save({
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "val_loss": val_loss,
            "best_val_loss": best_val_loss,
            "best_epoch": best_epoch,
            "patience_counter": patience_counter,
            "class_names": CLASS_NAMES
        }, output_dir / "last_checkpoint.pth")

        # Save training history after every epoch
        pd.DataFrame(history).to_csv(
            output_dir / "training_history.csv",
            index=False
        )

        if patience_counter >= PATIENCE:

            print("\nEarly stopping triggered!")
            break

    total_time = time.time() - training_start

    if smoke_test:

        classifier_changed = any(
            not torch.equal(
                param.detach(),
                initial_classifier[name]
            )
            for name, param in model.classifier.named_parameters()
        )

        assert classifier_changed, "Classifier did not update!"

        assert all(
            param.grad is None
            for param in model.features.parameters()
        ), "Unexpected backbone gradients!"

        print("\nClassifier weight update: PASSED")
        print("Frozen backbone gradient check: PASSED")

    print("\nTRAINING SUMMARY")
    print("-" * 50)

    print("Best epoch:", best_epoch)
    print(f"Best validation loss: {best_val_loss:.4f}")
    print(f"Total training time: {total_time:.2f} seconds")
    print("Output directory:", output_dir)

    if smoke_test:
        print("\nSmoke test completed successfully!")
    else:
        print("\nTraining completed successfully!")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Run a small local training test"
    )

    args = parser.parse_args()

    train_model(smoke_test=args.smoke_test)