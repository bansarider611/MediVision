
from io import BytesIO
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from PIL import Image

from services import storage_service as storage


passed = 0


def check(condition, name):

    global passed

    assert condition, name

    passed += 1

    print(f"PASSED: {name}")


# Create synthetic test images.

def create_image(
    color,
    size=(1024, 768),
    image_format="PNG"
):

    image = Image.new(
        "RGB",
        size,
        color=color
    )

    output = BytesIO()

    image.save(
        output,
        format=image_format
    )

    return output.getvalue()


original = create_image(
    "gray",
    image_format="JPEG"
)

heatmap = create_image("red")

overlay = create_image("orange")


# Use isolated temporary storage.
# Do not modify actual saved analyses.

with TemporaryDirectory() as temp_dir:

    with patch.object(
        storage,
        "STORAGE_DIR",
        Path(temp_dir)
    ):

        storage_key = str(uuid4())

        # Test 1: Hash length.

        image_hash = storage.calculate_image_hash(original)

        check(
            len(image_hash) == 64,
            "SHA-256 hash length"
        )

        # Test 2: Identical image hash.

        check(
            image_hash == storage.calculate_image_hash(original),
            "Identical images produce identical hashes"
        )

        # Test 3: Different image hash.

        check(
            image_hash != storage.calculate_image_hash(heatmap),
            "Different images produce different hashes"
        )

        # Test 4: Filename sanitization.

        check(
            storage.sanitize_filename("../../test.jpeg")
            == "test.jpeg",
            "Filename sanitization"
        )

        # Test 5: Thumbnail dimensions.

        thumbnail = storage.create_thumbnail(original)

        with Image.open(BytesIO(thumbnail)) as image:

            check(
                max(image.size) <= 320,
                "Thumbnail dimensions"
            )

        # Test 6: Save complete analysis.

        result = storage.save_analysis_images(
            storage_key,
            original,
            heatmap,
            overlay
        )

        check(
            result["original_format"] == "JPEG",
            "Save complete analysis"
        )

        # Test 7: All four files exist.

        directory = storage.get_analysis_directory(
            storage_key
        )

        check(
            len(list(directory.iterdir())) == 4,
            "All four image files exist"
        )

        # Test 8: Original image remains unchanged.

        check(
            storage.read_image(
                storage_key,
                "original",
                "JPEG"
            ) == original,
            "Original image preserved"
        )

        # Test 9: Heatmap retrieval.

        check(
            storage.read_image(
                storage_key,
                "heatmap"
            ) == heatmap,
            "Heatmap retrieval"
        )

        # Test 10: Overlay retrieval.

        check(
            storage.read_image(
                storage_key,
                "overlay"
            ) == overlay,
            "Overlay retrieval"
        )

        # Test 11: Reject invalid storage key.

        try:

            storage.get_analysis_directory("../../invalid")

        except storage.StorageError:

            check(True, "Invalid storage key rejected")

        else:

            raise AssertionError("Unsafe storage key accepted")

        # Test 12: Reject unsupported image type.

        try:

            storage.get_image_path(
                storage_key,
                "../../database"
            )

        except storage.StorageError:

            check(True, "Invalid image type rejected")

        else:

            raise AssertionError("Unsafe image type accepted")

        # Test 13: Prevent overwriting existing storage.

        try:

            storage.save_analysis_images(
                storage_key,
                original,
                heatmap,
                overlay
            )

        except storage.StorageError:

            check(True, "Existing storage protected")

        else:

            raise AssertionError("Existing storage overwritten")

        # Test 14: Delete analysis images.

        check(
            storage.delete_analysis_images(storage_key),
            "Delete analysis images"
        )

        # Test 15: Directory removed.

        check(
            not directory.exists(),
            "Analysis directory removed"
        )

        # Test 16: Missing heatmap supported.

        second_key = str(uuid4())

        result = storage.save_analysis_images(
            second_key,
            original,
            None,
            overlay
        )

        check(
            result["heatmap_available"] is False
            and not (
                storage.get_analysis_directory(second_key)
                / "heatmap.png"
            ).exists(),
            "Missing heatmap handled correctly"
        )

        storage.delete_analysis_images(second_key)


print("\n" + "=" * 50)

print(f"Storage service tests passed: {passed}/16")

print("=" * 50)
