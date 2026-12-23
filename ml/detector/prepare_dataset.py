
import hashlib
import random
from collections import defaultdict

import pandas as pd
from PIL import Image

from ml.detector.config import (
    ROOT,
    RAW_DIR,
    MANIFEST_DIR,
    CHEST_XRAY_DIR,
    CHEST_MANIFEST_DIR,
    SEED,
    SUPPORTED_EXTENSIONS
)

rng = random.Random(SEED)

rows = {
    "train": [],
    "val": [],
    "test": []
}

seen_hashes = set()


def calculate_hash(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            digest.update(chunk)

    return digest.hexdigest()


def valid_image(path):
    try:
        with Image.open(path) as image:
            image.verify()

        with Image.open(path) as image:
            image.load()

        return True

    except Exception:
        return False


def create_record(
    path, label, source, split, image_hash
):
    return {
        "image_path": path.relative_to(ROOT).as_posix(),
        "label": label,
        "class_name": (
            "CHEST_XRAY"
            if label == 1
            else "INVALID_IMAGE"
        ),
        "source": source,
        "split": split,
        "image_hash": image_hash
    }


def add_chest_images():

    print("\nLoading original chest X-ray manifests...")

    # Reserve test and validation images first.
    split_mapping = {
        "test_unique": "test",
        "val": "val",
        "train": "train"
    }

    for original_split, detector_split in split_mapping.items():

        manifest = (
            CHEST_MANIFEST_DIR /
            f"{original_split}.csv"
        )

        df = pd.read_csv(manifest)

        count = 0

        for _, record in df.iterrows():

            path = (
                CHEST_XRAY_DIR /
                record["image_path"]
            )

            if not path.is_file():
                raise FileNotFoundError(path)

            if not valid_image(path):
                raise ValueError(
                    f"Invalid chest image: {path}"
                )

            image_hash = calculate_hash(path)

            if image_hash in seen_hashes:
                raise ValueError(
                    f"Duplicate chest image: {path}"
                )

            seen_hashes.add(image_hash)

            rows[detector_split].append(
                create_record(
                    path,
                    1,
                    "chest_xray",
                    detector_split,
                    image_hash
                )
            )

            count += 1

        print(f"{detector_split}: {count} chest X-rays")


def collect_negative_images():

    print("\nCollecting negative images...")

    groups = defaultdict(list)

    duplicates = 0
    invalid = 0

    for path in sorted(RAW_DIR.rglob("*")):

        if not path.is_file():
            continue

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        if not valid_image(path):
            invalid += 1
            continue

        image_hash = calculate_hash(path)

        if image_hash in seen_hashes:
            duplicates += 1
            continue

        seen_hashes.add(image_hash)

        relative = path.relative_to(RAW_DIR)

        source = "/".join(relative.parts[:-1])

        groups[source].append(
            (path, image_hash)
        )

    print(f"Exact duplicates removed: {duplicates}")
    print(f"Invalid images removed: {invalid}")

    return groups


def split_negative_images(groups):

    print("\nSplitting negative images...")

    for source, images in sorted(groups.items()):

        rng.shuffle(images)

        total = len(images)

        train_end = int(total * 0.70)
        val_end = train_end + int(total * 0.15)

        partitions = {
            "train": images[:train_end],
            "val": images[train_end:val_end],
            "test": images[val_end:]
        }

        for split, samples in partitions.items():

            for path, image_hash in samples:

                rows[split].append(
                    create_record(
                        path,
                        0,
                        source,
                        split,
                        image_hash
                    )
                )

        print(
            f"{source}: "
            f"train={len(partitions['train'])}, "
            f"val={len(partitions['val'])}, "
            f"test={len(partitions['test'])}"
        )


def verify_no_overlap():

    hashes = {
        split: {
            row["image_hash"]
            for row in records
        }
        for split, records in rows.items()
    }

    pairs = [
        ("train", "val"),
        ("train", "test"),
        ("val", "test")
    ]

    print("\nChecking split overlap...")

    for first, second in pairs:

        overlap = hashes[first] & hashes[second]

        print(
            f"{first} - {second}: "
            f"{len(overlap)} duplicates"
        )

        assert not overlap, (
            "Cross-split duplicate detected"
        )


def save_manifests():

    MANIFEST_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\nFinal dataset summary")
    print("=" * 60)

    total = 0

    for split, records in rows.items():

        rng.shuffle(records)

        df = pd.DataFrame(records)

        df.to_csv(
            MANIFEST_DIR / f"{split}.csv",
            index=False
        )

        chest = int((df["label"] == 1).sum())
        invalid = int((df["label"] == 0).sum())

        total += len(df)

        print(f"\n{split.upper()}")
        print(f"Chest X-rays : {chest}")
        print(f"Invalid      : {invalid}")
        print(f"Total        : {len(df)}")

    print("\n" + "=" * 60)
    print(f"Total detector images: {total}")
    print("Dataset preparation completed!")


def main():

    add_chest_images()

    groups = collect_negative_images()

    split_negative_images(groups)

    verify_no_overlap()

    save_manifests()


if __name__ == "__main__":
    main()
