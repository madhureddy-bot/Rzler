from typing import Dict, List, Optional
from pydantic import BaseModel, Field, HttpUrl


class MeasureRequest(BaseModel):
    """JSON request body for ``POST /measure``."""

    image_url: HttpUrl = Field(..., description="URL to image file")
    target_height_cm: float = Field(
        ..., ge=30, le=300, description="Target height in cm (30–300)"
    )

    model_config = {"json_schema_extra": {
        "examples": [
            {
                "image_url": "https://example.com/person.jpg",
                "target_height_cm": 176,
            }
        ]
    }}


class MeasurementResult(BaseModel):
    """Measurements for a single image."""

    measurements: Dict[str, float] = Field(
        ..., description="Body measurements in cm, normalized to target height"
    )

    model_config = {"json_schema_extra": {
        "examples": [
            {
                "measurements": {
                    "neck": 38.42,
                    "full_chest_horizontal": 96.12,
                    "full_stomach_horizontal": 88.50,
                    "waist_width": 82.77,
                    "hips_seat_width": 96.68,
                    "wrist_width_cuff": 16.30,
                    "biceps": 27.17,
                    "forearms": 25.20,
                    "thigh_width": 48.79,
                    "calf_width": 35.08,
                    "leg_opening_leg_bottom": 22.50,
                    "knee_width": 37.40,
                    "front_suit_coat_blazer_length": 72.55,
                    "full_sleeve": 60.10,
                    "full_shoulder_width": 44.80,
                    "full_crotch_vertical": 68.35,
                    "out_seam_length": 105.20,
                }
            }
        ]
    }}


# Keep backward-compatible alias
MeasurementResponse = MeasurementResult


class BatchMeasureItem(BaseModel):
    """Single item in a batch measurement request."""

    image_url: HttpUrl = Field(..., description="URL to image file")
    target_height_cm: float = Field(
        ..., ge=30, le=300, description="Target height in cm (30–300)"
    )


class BatchMeasureRequest(BaseModel):
    """Request body for ``POST /measure/batch``."""

    items: List[BatchMeasureItem] = Field(
        ..., min_length=1, max_length=10, description="1–10 images to measure"
    )


class BatchItemResult(BaseModel):
    """Result for a single item in a batch response."""

    image_url: str
    success: bool
    measurements: Optional[Dict[str, float]] = None
    error: Optional[str] = None


class BatchMeasurementResponse(BaseModel):
    """Response for batch measurement."""

    results: List[BatchItemResult]
    total: int
    successful: int
    failed: int


class HealthResponse(BaseModel):
    """Health-check response."""

    status: str
    romp_available: bool
    device: str
    version: str
    uptime_seconds: Optional[float] = None


class ErrorDetail(BaseModel):
    """Standard error response body."""

    detail: str
    code: Optional[str] = None


class MeasurementInfo(BaseModel):
    """Metadata about a single available measurement."""

    name: str
    type: str
    description: str


class APIInfoResponse(BaseModel):
    """``GET /info`` response."""

    name: str
    version: str
    available_measurements: List[MeasurementInfo]
