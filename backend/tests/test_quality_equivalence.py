
from pathlib import Path

import numpy as np
import pandas as pd

from services.image_quality import assess_image_quality


ROOT = Path(__file__).resolve().parents[2]

DATASET = ROOT / "dataset" / "chest_xray"

REFERENCE = ROOT / "dataset" / "quality_reference.csv"

METRICS = [
    "blur_score",
    "contrast",
    "flat_region_ratio",
    "edge_density"
]


def main():

    reference = pd.read_csv(REFERENCE)

    assert len(reference) == 618

    rows = []

    print("=" * 60)
    print("WINDOWS VS COLAB QUALITY VERIFICATION")
    print("=" * 60)

    for index, row in reference.iterrows():

        path = DATASET / row["image_path"]

        result = assess_image_quality(
            path.read_bytes()
        )

        differences = {
            metric: abs(
                float(row[metric]) -
                result["metrics"][metric]
            )
            for metric in METRICS
        }

        metrics_match = all(
            np.isclose(
                float(row[metric]),
                result["metrics"][metric],
                atol=1e-6,
                rtol=0
            )
            for metric in METRICS
        )

        expected = str(
            row["quality_passed"]
        ).strip().lower()

        assert expected in {"true", "false"}

        decision_match = (
            (expected == "true") ==
            result["quality_passed"]
        )

        rows.append({
            "image_path": row["image_path"],
            "metrics_match": metrics_match,
            "decision_match": decision_match,
            **differences
        })

        if (index + 1) % 100 == 0:
            print(
                f"Processed {index + 1}/{len(reference)}"
            )

    df = pd.DataFrame(rows)

    print("\nFINAL RESULTS")
    print("-" * 60)

    print("Total images:", len(df))

    print(
        "Matching metrics:",
        df["metrics_match"].sum()
    )

    print(
        "Matching decisions:",
        df["decision_match"].sum()
    )

    print(
        "Metric mismatches:",
        (~df["metrics_match"]).sum()
    )

    print(
        "Decision mismatches:",
        (~df["decision_match"]).sum()
    )

    print("\nMAXIMUM METRIC DIFFERENCES")
    print(df[METRICS].max())

    mismatches = df[
        ~df["metrics_match"] |
        ~df["decision_match"]
    ]

    output = ROOT / "dataset" / "quality_comparison.csv"

    df.to_csv(output, index=False)

    if mismatches.empty:
        print("\nCROSS-PLATFORM VERIFICATION PASSED")
    else:
        print("\nMISMATCHED IMAGES")
        print(mismatches.to_string(index=False))

    assert df["decision_match"].all(), (
        "Quality decisions differ between platforms"
    )

    assert df["metrics_match"].all(), (
        "Quality metrics differ between platforms"
    )


if __name__ == "__main__":
    main()
