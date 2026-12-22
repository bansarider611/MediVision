
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    String,
    Float,
    Integer,
    Boolean,
    DateTime,
    CheckConstraint,
    Index,
)

from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Analysis(Base):

    __tablename__ = "analyses"

    # Unique analysis ID

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    # Model prediction

    prediction: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    confidence: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    # Class probabilities

    normal_probability: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    pneumonia_probability: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    # Processing time

    processing_time_ms: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    # Grad-CAM metadata

    heatmap_available: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    image_width: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    image_height: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Persistent image storage

    image_hash: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    file_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    model_version: Mapped[str | None] = mapped_column(
        String(128),
        nullable=True,
    )

    storage_key: Mapped[str | None] = mapped_column(
        String(36),
        nullable=True,
    )

    original_format: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
    )

    gradcam_alpha: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    # Analysis creation time (UTC)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    # Database validation constraints

    __table_args__ = (

        CheckConstraint(
            "prediction IN ('NORMAL', 'PNEUMONIA')",
            name="valid_prediction",
        ),

        CheckConstraint(
            "confidence >= 0 AND confidence <= 1",
            name="valid_confidence",
        ),

        CheckConstraint(
            "normal_probability >= 0 AND normal_probability <= 1",
            name="valid_normal_probability",
        ),

        CheckConstraint(
            "pneumonia_probability >= 0 AND pneumonia_probability <= 1",
            name="valid_pneumonia_probability",
        ),

        CheckConstraint(
            "ABS(normal_probability + pneumonia_probability - 1) <= 0.000001",
            name="valid_probability_sum",
        ),

        CheckConstraint(
            "processing_time_ms >= 0",
            name="valid_processing_time",
        ),

        CheckConstraint(
            "image_width > 0 AND image_height > 0",
            name="valid_image_dimensions",
        ),

        # Prevent duplicate results for the same
        # image and model/pipeline version.

        Index(
            "uq_analysis_image_model",
            "image_hash",
            "model_version",
            unique=True,
        ),
    )
