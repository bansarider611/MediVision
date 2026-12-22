
import numpy as np
from PIL import Image, ImageDraw

from ml.detector.config import (
    SYNTHETIC_DIR,
    SYNTHETIC_SAMPLES,
    SEED
)

rng = np.random.default_rng(SEED)

SIZE = 224
SAMPLES_PER_TYPE = SYNTHETIC_SAMPLES // 5


def solid_image():
    color = tuple(
        int(x) for x in rng.integers(0, 256, 3)
    )

    return Image.new("RGB", (SIZE, SIZE), color)


def noise_image():
    array = rng.integers(
        0, 256,
        size=(SIZE, SIZE, 3),
        dtype=np.uint8
    )

    if rng.random() < 0.5:
        array = array[:, :, 0]
        return Image.fromarray(array).convert("RGB")

    return Image.fromarray(array)


def gradient_image():
    start = int(rng.integers(0, 100))
    end = int(rng.integers(150, 256))

    gradient = np.linspace(
        start, end, SIZE,
        dtype=np.uint8
    )

    array = np.tile(gradient, (SIZE, 1))

    if rng.random() < 0.5:
        array = array.T

    if rng.random() < 0.5:
        array = np.flip(array, axis=1)

    return Image.fromarray(array).convert("RGB")


def shapes_image():
    image = solid_image()
    draw = ImageDraw.Draw(image)

    for _ in range(int(rng.integers(3, 15))):
        x1, x2 = sorted(
            rng.integers(0, SIZE, 2).tolist()
        )

        y1, y2 = sorted(
            rng.integers(0, SIZE, 2).tolist()
        )

        color = tuple(
            int(x) for x in rng.integers(0, 256, 3)
        )

        box = (x1, y1, x2, y2)

        if rng.random() < 0.5:
            draw.rectangle(box, fill=color)
        else:
            draw.ellipse(box, fill=color)

    return image


def pattern_image():
    image = solid_image()
    draw = ImageDraw.Draw(image)

    for _ in range(int(rng.integers(10, 50))):
        coordinates = tuple(
            int(x) for x in rng.integers(0, SIZE, 4)
        )

        color = tuple(
            int(x) for x in rng.integers(0, 256, 3)
        )

        draw.line(
            coordinates,
            fill=color,
            width=int(rng.integers(1, 8))
        )

    return image


def main():
    SYNTHETIC_DIR.mkdir(
        parents=True, exist_ok=True
    )

    generators = {
        "solid": solid_image,
        "noise": noise_image,
        "gradient": gradient_image,
        "shapes": shapes_image,
        "pattern": pattern_image
    }

    total = 0

    print("=" * 60)
    print("MEDIVISION - SYNTHETIC DATASET")
    print("=" * 60)

    for category, generator in generators.items():
        output_dir = SYNTHETIC_DIR / category

        output_dir.mkdir(
            parents=True, exist_ok=True
        )

        for index in range(SAMPLES_PER_TYPE):
            image = generator()

            # Include grayscale examples
            if index % 2 == 0:
                image = image.convert("L")

            filename = f"{category}_{index:04d}.png"

            image.save(output_dir / filename)

            total += 1

        print(
            f"{category:<15}: "
            f"{SAMPLES_PER_TYPE} images generated"
        )

    print("=" * 60)
    print(f"Total generated images: {total}")
    print(f"Output directory: {SYNTHETIC_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
