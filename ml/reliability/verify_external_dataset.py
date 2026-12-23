import hashlib
from pathlib import Path


DATASET_DIR = Path(
    r"D:\MediVision-Private\VinDr-PCXR\vindr-pcxr-1.0.0"
)

EXPECTED_IMAGES = 1397

REQUIRED_FILES = [
    "image_labels_test.csv",
    "annotations_test.csv",
    "SHA256SUMS.txt",
    "LICENSE.txt"
]


def calculate_sha256(path):

    digest = hashlib.sha256()

    with open(path, "rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            digest.update(chunk)

    return digest.hexdigest()


def main():

    print("=" * 60)
    print("MEDIVISION - EXTERNAL DATASET VERIFICATION")
    print("=" * 60)

    print("Dataset:", DATASET_DIR)

    assert DATASET_DIR.is_dir(), (
        "Dataset directory not found"
    )

    # Verify required metadata files.
    missing_metadata = []

    for filename in REQUIRED_FILES:

        if (DATASET_DIR / filename).is_file():
            print(f"{filename}: AVAILABLE")

        else:
            print(f"{filename}: MISSING")
            missing_metadata.append(filename)

    if missing_metadata:
        raise RuntimeError("Required metadata is missing")

    test_dir = DATASET_DIR / "test"

    images = sorted(
        test_dir.glob("*.dicom")
    )

    print("\nIMAGE COUNT")
    print("-" * 60)

    print("Expected images:", EXPECTED_IMAGES)
    print("Downloaded images:", len(images))

    if len(images) != EXPECTED_IMAGES:
        raise RuntimeError(
            "Incomplete or unexpected dataset image count"
        )

    train_dir = DATASET_DIR / "train"

    if train_dir.exists() and any(
        train_dir.rglob("*.dicom")
    ):
        raise RuntimeError(
            "Unexpected training images found"
        )

    # Read official checksums.
    checksums = {}

    checksum_file = DATASET_DIR / "SHA256SUMS.txt"

    with open(checksum_file, encoding="utf-8-sig") as file:

        for line in file:

            parts = line.strip().split(maxsplit=1)

            if len(parts) != 2:
                continue

            digest, filename = parts

            filename = filename.lstrip("*")

            filename = filename.replace("\\", "/")

            if filename.startswith("./"):
                filename = filename[2:]

            checksums[filename] = digest.lower()

    expected_tests = {
        name for name in checksums
        if name.startswith("test/")
        and name.endswith(".dicom")
    }

    downloaded_tests = {
        image.relative_to(DATASET_DIR).as_posix()
        for image in images
    }

    assert len(expected_tests) == EXPECTED_IMAGES, (
        "Unexpected official checksum count"
    )

    assert downloaded_tests == expected_tests, (
        "Downloaded image list differs from official manifest"
    )

    # Verify images and annotation CSV files.
    files_to_verify = images + [
        DATASET_DIR / "image_labels_test.csv",
        DATASET_DIR / "annotations_test.csv"
    ]

    verified = 0
    mismatches = 0
    missing_checksums = 0

    print("\nCHECKSUM VERIFICATION")
    print("-" * 60)

    for index, path in enumerate(
        files_to_verify,
        start=1
    ):

        relative_path = path.relative_to(
            DATASET_DIR
        ).as_posix()

        expected_hash = checksums.get(
            relative_path
        )

        if expected_hash is None:

            missing_checksums += 1

        elif calculate_sha256(path) == expected_hash:

            verified += 1

        else:

            mismatches += 1

        if index % 100 == 0:
            print(
                f"Processed {index}/{len(files_to_verify)}"
            )

    # Final report.
    print("\nFINAL VERIFICATION RESULTS")
    print("=" * 60)

    print("DICOM images:", len(images))
    print("Annotation files:", 2)
    print("Verified files:", verified)
    print("Checksum mismatches:", mismatches)
    print("Missing checksums:", missing_checksums)

    total_size = sum(
        path.stat().st_size
        for path in images
    )

    print(
        f"Total image size: "
        f"{total_size / (1024 ** 3):.2f} GiB"
    )

    assert mismatches == 0, (
        "Corrupted files detected"
    )

    assert missing_checksums == 0, (
        "Files without official checksums"
    )

    print("\nEXTERNAL DATASET VERIFICATION PASSED")


if __name__ == "__main__":
    main()