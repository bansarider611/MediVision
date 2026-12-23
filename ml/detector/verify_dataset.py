
import hashlib
import pandas as pd
from PIL import Image

from ml.detector.config import (
    ROOT,
    MANIFEST_DIR,
    CLASS_TO_IDX
)


def verify_manifest(split):

    manifest = MANIFEST_DIR / f"{split}.csv"

    if not manifest.is_file():
        raise FileNotFoundError(manifest)

    df = pd.read_csv(manifest)

    required_columns = {
        "image_path",
        "label",
        "class_name",
        "source",
        "split",
        "image_hash"
    }

    assert required_columns.issubset(df.columns)
    assert not df.isnull().any().any()
    assert not df["image_path"].duplicated().any()
    assert not df["image_hash"].duplicated().any()
    assert set(df["label"]) == {0, 1}
    assert (df["split"] == split).all()

    errors = []

    for row in df.itertuples(index=False):

        path = ROOT / row.image_path

        try:

            assert path.is_file(), "File missing"

            assert (
                CLASS_TO_IDX[row.class_name] == row.label
            ), "Incorrect class mapping"

            digest = hashlib.sha256()

            with open(path, "rb") as image_file:

                for chunk in iter(
                    lambda: image_file.read(1024 * 1024),
                    b""
                ):
                    digest.update(chunk)

            assert (
                digest.hexdigest() == row.image_hash
            ), "Image hash mismatch"

            with Image.open(path) as image:

                image.load()

                assert image.width > 0
                assert image.height > 0

                rgb = image.convert("RGB")

                assert rgb.mode == "RGB"

        except Exception as error:

            errors.append(
                (row.image_path, str(error))
            )

    print(f"\n{split.upper()}")
    print(f"Images checked : {len(df)}")
    print(f"Chest X-rays   : {(df.label == 1).sum()}")
    print(f"Invalid images : {(df.label == 0).sum()}")
    print(f"Errors         : {len(errors)}")

    for path, error in errors[:10]:
        print(f"ERROR: {path} - {error}")

    if errors:
        raise RuntimeError(
            f"{split} verification failed"
        )

    print("Verification: PASSED")

    return df


def main():

    print("=" * 60)
    print("MEDIVISION - DETECTOR DATASET VERIFICATION")
    print("=" * 60)

    datasets = {}

    for split in ["train", "val", "test"]:

        datasets[split] = verify_manifest(split)

    pairs = [
        ("train", "val"),
        ("train", "test"),
        ("val", "test")
    ]

    print("\nCross-split verification:")

    for first, second in pairs:

        hashes_first = set(
            datasets[first]["image_hash"]
        )

        hashes_second = set(
            datasets[second]["image_hash"]
        )

        overlap = hashes_first & hashes_second

        assert not overlap, "Duplicate leakage detected"

        print(f"{first} - {second}: PASSED")

    total = sum(
        len(df) for df in datasets.values()
    )

    print("\n" + "=" * 60)
    print(f"Total verified images: {total}")
    print("ALL DATASET CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
