
import random
from PIL import Image, ImageDraw, ImageFont

from ml.detector.config import (
    DOCUMENTS_DIR,
    SEED
)

rng = random.Random(SEED)

SIZE = 512
SAMPLES_PER_TYPE = 100

FONT = ImageFont.load_default()

WORDS = [
    "Report", "Analysis", "Summary",
    "Information", "Data", "Project",
    "Results", "Research", "Document",
    "Technology", "System", "Details"
]


def random_text(count=8):
    return " ".join(
        rng.choices(WORDS, k=count)
    )


def document_image():
    image = Image.new("RGB", (SIZE, SIZE), "white")
    draw = ImageDraw.Draw(image)

    draw.text(
        (30, 25),
        random_text(3).upper(),
        fill="black",
        font=FONT
    )

    draw.line(
        (30, 50, 480, 50),
        fill="black",
        width=2
    )

    for y in range(70, 480, 18):
        draw.text(
            (30, y),
            random_text(rng.randint(3, 7)),
            fill="black",
            font=FONT
        )

    return image


def screenshot_image():
    image = Image.new(
        "RGB", (SIZE, SIZE), "#eeeeee"
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (0, 0, SIZE, 40),
        fill="#263238"
    )

    draw.text(
        (20, 15),
        "Application Dashboard",
        fill="white",
        font=FONT
    )

    draw.rectangle(
        (0, 40, 110, SIZE),
        fill="#cfd8dc"
    )

    for y in range(65, 450, 45):
        draw.text(
            (10, y),
            rng.choice(WORDS),
            fill="black",
            font=FONT
        )

    for y in range(60, 450, 100):
        draw.rectangle(
            (130, y, 490, y + 80),
            fill="white",
            outline="#aaaaaa"
        )

        draw.text(
            (145, y + 20),
            random_text(4),
            fill="black",
            font=FONT
        )

    return image


def chart_image():
    image = Image.new("RGB", (SIZE, SIZE), "white")
    draw = ImageDraw.Draw(image)

    draw.line(
        (50, 40, 50, 460),
        fill="black",
        width=3
    )

    draw.line(
        (50, 460, 480, 460),
        fill="black",
        width=3
    )

    for index in range(8):
        height = rng.randint(30, 350)

        x = 65 + index * 50

        color = tuple(
            rng.randint(30, 220)
            for _ in range(3)
        )

        draw.rectangle(
            (x, 460 - height, x + 30, 459),
            fill=color
        )

    return image


def table_image():
    image = Image.new("RGB", (SIZE, SIZE), "white")
    draw = ImageDraw.Draw(image)

    for row in range(12):
        for col in range(5):

            x = 20 + col * 94
            y = 30 + row * 36

            draw.rectangle(
                (x, y, x + 94, y + 36),
                outline="black"
            )

            draw.text(
                (x + 8, y + 10),
                str(rng.randint(0, 9999)),
                fill="black",
                font=FONT
            )

    return image


def poster_image():
    color = tuple(
        rng.randint(0, 255)
        for _ in range(3)
    )

    image = Image.new("RGB", (SIZE, SIZE), color)
    draw = ImageDraw.Draw(image)

    for _ in range(8):
        x = rng.randint(10, 350)
        y = rng.randint(10, 350)

        fill = tuple(
            rng.randint(0, 255)
            for _ in range(3)
        )

        draw.ellipse(
            (x, y, x + 120, y + 120),
            fill=fill
        )

    draw.rectangle(
        (30, 210, 480, 290),
        fill="white"
    )

    draw.text(
        (50, 240),
        random_text(5).upper(),
        fill="black",
        font=FONT
    )

    return image


def main():

    generators = {
        "documents": document_image,
        "screenshots": screenshot_image,
        "charts": chart_image,
        "tables": table_image,
        "posters": poster_image
    }

    total = 0

    print("=" * 60)
    print("MEDIVISION - DOCUMENT DATASET")
    print("=" * 60)

    for category, generator in generators.items():

        folder = DOCUMENTS_DIR / category
        folder.mkdir(parents=True, exist_ok=True)

        for index in range(SAMPLES_PER_TYPE):

            image = generator()

            if index % 2 == 0:
                image = image.convert("L")

            image.save(
                folder / f"{category}_{index:04d}.png"
            )

            total += 1

        print(
            f"{category:<15}: "
            f"{SAMPLES_PER_TYPE} images generated"
        )

    print("=" * 60)
    print(f"Total generated images: {total}")
    print("=" * 60)


if __name__ == "__main__":
    main()
