import torch

from torch.utils.data import DataLoader

from dataset import ChestXrayDataset, MANIFEST_PATH

from transforms import train_transform, eval_transform


BATCH_SIZE = 32
NUM_WORKERS = 0
RANDOM_SEED = 42


def create_dataloaders(
    batch_size=BATCH_SIZE,
    num_workers=NUM_WORKERS
):

    # Create datasets
    train_dataset = ChestXrayDataset(
        MANIFEST_PATH / "train.csv",
        transform=train_transform
    )

    val_dataset = ChestXrayDataset(
        MANIFEST_PATH / "val.csv",
        transform=eval_transform
    )

    test_dataset = ChestXrayDataset(
        MANIFEST_PATH / "test_unique.csv",
        transform=eval_transform
    )

    generator = torch.Generator()
    generator.manual_seed(RANDOM_SEED)

    # Training DataLoader
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        generator=generator
    )

    # Validation DataLoader
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers
    )

    # Testing DataLoader
    test_loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers
    )

    return train_loader, val_loader, test_loader


# Test DataLoader
if __name__ == "__main__":

    train_loader, val_loader, test_loader = (
        create_dataloaders()
    )

    print("Training batches:", len(train_loader))

    print("Validation batches:", len(val_loader))

    print("Testing batches:", len(test_loader))

    images, labels = next(iter(train_loader))

    print("\n========== BATCH INFORMATION ==========")

    print("Images shape:", images.shape)

    print("Labels shape:", labels.shape)

    print("Images dtype:", images.dtype)

    print("Labels dtype:", labels.dtype)

    print("Batch labels:", labels)

    print("NORMAL images:", (labels == 0).sum().item())

    print("PNEUMONIA images:", (labels == 1).sum().item())