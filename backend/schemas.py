
import math
from datetime import datetime, timezone
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    model_validator
)


# ==============================
# Class Probabilities
# ==============================

class ClassProbabilities(BaseModel):

    model_config = ConfigDict(extra="forbid")

    NORMAL: float = Field(
        ge=0.0,
        le=1.0
    )

    PNEUMONIA: float = Field(
        ge=0.0,
        le=1.0
    )

    @model_validator(mode="after")
    def validate_sum(self):

        total = self.NORMAL + self.PNEUMONIA

        if not math.isclose(
            total,
            1.0,
            abs_tol=1e-6
        ):

            raise ValueError(
                "Probabilities must sum to 1"
            )

        return self


# ==============================
# Prediction Response
# ==============================

class PredictionResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    prediction: Literal[
        "NORMAL",
        "PNEUMONIA"
    ]

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    probabilities: ClassProbabilities

    @model_validator(mode="after")
    def validate_prediction(self):

        normal = self.probabilities.NORMAL

        pneumonia = self.probabilities.PNEUMONIA

        expected_class = (
            "NORMAL"
            if normal >= pneumonia
            else "PNEUMONIA"
        )

        if self.prediction != expected_class:

            raise ValueError(
                "Prediction does not match probabilities"
            )

        expected_confidence = max(
            normal,
            pneumonia
        )

        if not math.isclose(
            self.confidence,
            expected_confidence,
            abs_tol=1e-6
        ):

            raise ValueError(
                "Confidence does not match prediction"
            )

        return self


# ==============================
# Grad-CAM Response
# ==============================

class GradCAMResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    target_class: Literal[
        "NORMAL",
        "PNEUMONIA"
    ]

    heatmap_available: bool

    heatmap_base64: str | None = Field(...)

    overlay_base64: str = Field(
        min_length=1
    )

    width: int = Field(
        gt=0,
        le=1600
    )

    height: int = Field(
        gt=0,
        le=1600
    )

    alpha: float = Field(
        ge=0.0,
        le=1.0
    )

    image_format: Literal["PNG"] = "PNG"

    @model_validator(mode="after")
    def validate_heatmap(self):

        if self.heatmap_available:

            if not self.heatmap_base64:

                raise ValueError(
                    "Heatmap data is missing"
                )

        elif self.heatmap_base64 is not None:

            raise ValueError(
                "Unavailable heatmap must be null"
            )

        return self


# ==============================
# Unified Analysis Response
# ==============================

class AnalysisResponse(PredictionResponse):

    # Database record ID
    # None when persistent history is disabled
    analysis_id: str | None = None

    gradcam: GradCAMResponse

    processing_time_ms: float = Field(
        ge=0.0,
        allow_inf_nan=False
    )

    disclaimer: str = (
        "For educational and research purposes only. "
        "Predictions are not medical diagnoses. "
        "Grad-CAM highlights model-influential regions, "
        "not confirmed disease locations."
    )

# ==============================
# Saved Analysis Response
# ==============================

class HistoryResponse(PredictionResponse):

    id: str
    file_name: str | None = None
    images_available: bool = False
    thumbnail_url: str | None = None

    processing_time_ms: float = Field(
        ge=0.0,
        allow_inf_nan=False
    )

    heatmap_available: bool

    image_width: int = Field(gt=0)

    image_height: int = Field(gt=0)

    created_at: datetime

    @model_validator(mode="after")
    def normalize_timestamp(self):

        # SQLite does not preserve timezone offsets
        if self.created_at.tzinfo is None:

            self.created_at = self.created_at.replace(
                tzinfo=timezone.utc
            )

        else:

            self.created_at = self.created_at.astimezone(
                timezone.utc
            )

        return self


# ==============================
# Paginated History Response
# ==============================

class HistoryListResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    total: int = Field(ge=0)

    skip: int = Field(ge=0)

    limit: int = Field(ge=1, le=100)

    items: list[HistoryResponse]


# ==============================
# Delete Analysis Response
# ==============================

class DeleteAnalysisResponse(BaseModel):

    id: str

    message: str
