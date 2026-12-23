from pathlib import Path

import numpy as np
import pydicom

from PIL import Image
from pydicom.pixels import (
    apply_modality_lut,
    apply_voi_lut
)


PREPROCESSING_VERSION = "1.0.0"


def convert_pixels(ds, raw):

    # Only support single-frame grayscale images.
    if raw.ndim != 2:
        raise ValueError("Unsupported image dimensions")

    photometric = str(
        ds.get("PhotometricInterpretation", "")
    ).upper()

    if photometric not in (
        "MONOCHROME1",
        "MONOCHROME2"
    ):
        raise ValueError("Unsupported photometric format")

    # Exclude pixel padding from intensity calculations.
    valid = np.ones(raw.shape, dtype=bool)

    if "PixelPaddingValue" in ds:

        padding = int(ds.PixelPaddingValue)

        if "PixelPaddingRangeLimit" in ds:

            limit = int(ds.PixelPaddingRangeLimit)

            lo = min(padding, limit)
            hi = max(padding, limit)

            valid &= ~((raw >= lo) & (raw <= hi))

        else:
            valid &= raw != padding

    # Apply modality transformation.
    pixels = apply_modality_lut(raw, ds)

    # Apply the first available VOI transformation.
    pixels = apply_voi_lut(
        pixels,
        ds,
        index=0,
        prefer_lut=True
    )

    pixels = np.asarray(
        pixels,
        dtype=np.float64
    )

    if not np.isfinite(pixels).all():
        raise ValueError("Non-finite pixel values")

    if not valid.any():
        raise ValueError("No valid image pixels")

    minimum = pixels[valid].min()
    maximum = pixels[valid].max()

    if maximum <= minimum:
        raise ValueError("Constant or blank image")

    # Normalize into the 8-bit intensity range.
    pixels = (
        (pixels - minimum) /
        (maximum - minimum)
    ) * 255.0

    pixels = np.clip(
        pixels, 0, 255
    )

    # MONOCHROME1 uses the opposite intensity convention.
    if photometric == "MONOCHROME1":
        pixels = 255.0 - pixels

    # Render padding as black.
    pixels[~valid] = 0

    pixels = np.rint(pixels).astype(np.uint8)

    # Convert grayscale into RGB.
    return Image.fromarray(
        pixels
    ).convert("RGB")


def dicom_to_rgb(image_path):

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(image_path)

    ds = pydicom.dcmread(image_path)

    frames = int(
        ds.get("NumberOfFrames", 1)
    )

    if frames != 1:
        raise ValueError("Multiframe DICOM is unsupported")

    raw = ds.pixel_array

    return convert_pixels(ds, raw)


if __name__ == "__main__":

    print("DICOM preprocessing module ready")
    print("Version:", PREPROCESSING_VERSION)