import math
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    model_validator
)


class ClassProbabilities(BaseModel):

    model_config = ConfigDict(extra="forbid")

    NORMAL: float = Field(ge=0.0, le=1.0)
    PNEUMONIA: float = Field(ge=0.0, le=1.0)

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


class PredictionResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    prediction: Literal["NORMAL", "PNEUMONIA"]

    confidence: float = Field(ge=0.0, le=1.0)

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
    