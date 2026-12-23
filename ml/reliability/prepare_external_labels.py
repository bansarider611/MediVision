import re
from pathlib import Path

import pandas as pd


DATASET_DIR = Path(
    r"D:\MediVision-Private\VinDr-PCXR\vindr-pcxr-1.0.0"
)

OUTPUT_DIR = Path(
    r"D:\MediVision-Private\external_evaluation"
)

EXPECTED_IMAGES = 1397


def normalize_column(name):

    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(name).lower().strip()
    ).strip("_")


def main():

    print("=" * 60)
    print("MEDIVISION - EXTERNAL LABEL PREPARATION")
    print("=" * 60)

    labels = pd.read_csv(
        DATASET_DIR / "image_labels_test.csv"
    )

    annotations = pd.read_csv(
        DATASET_DIR / "annotations_test.csv"
    )

    # Standardize column names.
    labels.columns = [
        normalize_column(c)
        for c in labels.columns
    ]

    annotations.columns = [
        normalize_column(c)
        for c in annotations.columns
    ]

    print("\nDATASET INFORMATION")

    print("Label rows:", len(labels))
    print("Annotation rows:", len(annotations))
    print("Label columns:", labels.columns.tolist())
    print("Annotation columns:", annotations.columns.tolist())

    assert len(labels) == EXPECTED_IMAGES

    assert labels.columns.is_unique
    assert annotations.columns.is_unique

    assert "image_id" in labels.columns
    assert "image_id" in annotations.columns
    assert "class_name" in annotations.columns

    assert "no_finding" in labels.columns
    assert "pneumonia" in labels.columns

    assert labels["image_id"].notna().all()
    assert labels["image_id"].is_unique

    metadata_columns = {
        "image_id",
        "rad_id",
        "radid"
    }

    disease_columns = [
        col for col in labels.columns
        if col not in metadata_columns
    ]

    # Confirm expected image-level label schema.
    assert len(disease_columns) == 15, (
        "Unexpected disease label schema"
    )

    # Require complete binary disease labels.
    for column in disease_columns:

        assert labels[column].isin([0, 1]).all(), (
            f"Invalid label values: {column}"
        )

    print("\nORIGINAL LABEL DISTRIBUTION")
    print("-" * 60)

    for column in disease_columns:

        print(
            f"{column}: "
            f"{int(labels[column].sum())}"
        )

    annotations["class_name"] = (
        annotations["class_name"]
        .map(normalize_column)
    )

    abnormal_ids = set(
        annotations.loc[
            annotations["class_name"] != "no_finding",
            "image_id"
        ]
    )

    annotation_ids = set(
        annotations["image_id"]
    )

    selected = []
    excluded = []
    secondary = []

    for _, row in labels.iterrows():

        image_id = row["image_id"]

        positive_labels = [
            column
            for column in disease_columns
            if row[column] == 1
        ]

        record = {
            "image_id": image_id,
            "image_path": f"test/{image_id}.dicom"
        }

        if positive_labels == ["no_finding"]:

            if image_id not in annotation_ids:

                excluded.append({
                    **record,
                    "reason": "Missing annotation record"
                })

            elif image_id in abnormal_ids:

                excluded.append({
                    **record,
                    "reason": "Conflicting local findings"
                })

            else:

                selected.append({
                    **record,
                    "label": "NORMAL",
                    "label_index": 0
                })

        elif positive_labels == ["pneumonia"]:

            selected.append({
                **record,
                "label": "PNEUMONIA",
                "label_index": 1
            })

        elif len(positive_labels) == 1 and (
            positive_labels[0] in {
                "broncho_pneumonia",
                "bronchopneumonia",
                "brocho_pneumonia"
            }
        ):

            secondary.append({
                **record,
                "label": "BRONCHOPNEUMONIA"
            })

        else:

            excluded.append({
                **record,
                "reason": (
                    "Other, missing or conflicting disease labels"
                )
            })

    selected_df = pd.DataFrame(
        selected,
        columns=[
            "image_id",
            "image_path",
            "label",
            "label_index"
        ]
    )

    excluded_df = pd.DataFrame(
        excluded,
        columns=[
            "image_id",
            "image_path",
            "reason"
        ]
    )

    secondary_df = pd.DataFrame(
        secondary,
        columns=[
            "image_id",
            "image_path",
            "label"
        ]
    )

    assert (
        len(selected_df)
        + len(excluded_df)
        + len(secondary_df)
    ) == len(labels)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    selected_df.to_csv(
        OUTPUT_DIR / "label_candidates.csv",
        index=False
    )

    excluded_df.to_csv(
        OUTPUT_DIR / "excluded_labels.csv",
        index=False
    )

    secondary_df.to_csv(
        OUTPUT_DIR / "secondary_candidates.csv",
        index=False
    )

    print("\nPRIMARY EVALUATION CANDIDATES")
    print("-" * 60)

    print(selected_df["label"].value_counts())

    print("\nFINAL SUMMARY")
    print("=" * 60)

    print("Original images:", len(labels))
    print("Primary candidates:", len(selected_df))
    print("Secondary candidates:", len(secondary_df))
    print("Excluded images:", len(excluded_df))

    print("\nLABEL PREPARATION COMPLETED")


if __name__ == "__main__":
    main()