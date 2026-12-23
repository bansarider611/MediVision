
import torch

from torch.utils.data import DataLoader

from ml.detector.config import (
    BATCH_SIZE,
    SEED
)

from ml.detector.dataset import (
    DetectorDataset
)


def create_dataloaders(
    batch_size=BATCH_SIZE,
    num_workers=0
):

    train_dataset = DetectorDataset("train")
    val_dataset = DetectorDataset("val")
    test_dataset = DetectorDataset("test")

    generator = torch.Generator()
    generator.manual_seed(SEED)

    pin_memory = torch.cuda.is_available()

    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=pin_memory,
        generator=generator
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=pin_memory
    )

    test_loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=pin_memory
    )

    return (
        train_loader,
        val_loader,
        test_loader
    )


def main():

    train_loader, val_loader, test_loader = (
        create_dataloaders()
    )

    print("=" * 60)
    print("MEDIVISION - DETECTOR DATALOADER")
    print("=" * 60)

    for name, loader in [
        ("TRAIN", train_loader),
        ("VAL", val_loader),
        ("TEST", test_loader)
    ]:

        print(f"\n{name}")
        print(f"Images: {len(loader.dataset)}")
        print(f"Batches: {len(loader)}")

        images, labels = next(iter(loader))

        print(f"Image shape: {images.shape}")
        print(f"Label shape: {labels.shape}")
        print(f"Image dtype: {images.dtype}")
        print(f"Label dtype: {labels.dtype}")

        assert images.shape[1:] == (3, 224, 224)
        assert images.dtype == torch.float32
        assert labels.dtype == torch.long
        assert torch.isfinite(images).all()
        assert ((labels == 0) | (labels == 1)).all()

        print("Batch verification: PASSED")

    print("\nALL DATALOADER CHECKS PASSED")


if __name__ == "__main__":
    main()
