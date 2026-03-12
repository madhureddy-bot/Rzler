import tempfile
from pathlib import Path
from typing import Optional
from logging import Logger

from fastapi import APIRouter, Depends, File, UploadFile, Form, Request

from romp_pipeline.api.models.schemas import (
    MeasureRequest,
    MeasurementResponse,
    BatchMeasureRequest,
    BatchMeasurementResponse,
    BatchItemResult,
    APIInfoResponse,
    MeasurementInfo,
)
from romp_pipeline.api.dependencies import (
    get_logger,
    get_image_service,
    get_romp_service,
    get_measurement_service,
)
from romp_pipeline.api.services.image_service import ImageService
from romp_pipeline.api.services.romp_service import ROMPService
from romp_pipeline.api.services.measurement_service import MeasurementService
from romp_pipeline.api.exceptions import ImageValidationError
from romp_pipeline.api.config import settings

router = APIRouter()


@router.post(
    "/measure",
    response_model=MeasurementResponse,
    summary="Extract body measurements from an image",
    responses={
        400: {"description": "Invalid image or request"},
        503: {"description": "ROMP service unavailable"},
    },
)
async def measure_body(
    request: Request,
    image: Optional[UploadFile] = File(None),
    image_url: Optional[str] = Form(None),
    target_height_cm: Optional[float] = Form(None),
    logger: Logger = Depends(get_logger),
    image_service: ImageService = Depends(get_image_service),
    romp_service: ROMPService = Depends(get_romp_service),
    measurement_service: MeasurementService = Depends(get_measurement_service),
):
    """Extract body measurements from an image.

    Accepts **JSON** (`image_url` + `target_height_cm`) or
    **multipart/form-data** (file upload + `target_height_cm`).
    """
    tmp_path: Optional[Path] = None
    output_dir: Optional[Path] = None

    try:
        content_type = request.headers.get("content-type", "")

        if "application/json" in content_type:
            try:
                data = await request.json()
                req_model = MeasureRequest(**data)
                url = str(req_model.image_url)
                height = req_model.target_height_cm
                tmp_path = image_service.download_image(url, logger)
            except ImageValidationError:
                raise
            except Exception as e:
                raise ImageValidationError(f"Invalid JSON request: {e}")
        else:
            if image:
                if not target_height_cm:
                    raise ImageValidationError("target_height_cm is required")
                height = float(target_height_cm)
                tmp_path = await image_service.save_uploaded_file(image, logger)
            elif image_url:
                if not target_height_cm:
                    raise ImageValidationError("target_height_cm is required")
                height = float(target_height_cm)
                tmp_path = image_service.download_image(image_url, logger)
            else:
                raise ImageValidationError(
                    "Either 'image' file or 'image_url' is required"
                )

        if not (30.0 <= height <= 300.0):
            raise ImageValidationError("target_height_cm must be between 30 and 300")

        output_dir = Path(tempfile.mkdtemp())
        npz_path = romp_service.run_inference(tmp_path, output_dir, logger)
        measurements = measurement_service.extract_measurements(
            npz_path, height, logger
        )

        return MeasurementResponse(measurements=measurements)

    finally:
        if tmp_path:
            image_service.cleanup_file(tmp_path)
        if output_dir:
            image_service.cleanup_dir(output_dir)


@router.post(
    "/measure/batch",
    response_model=BatchMeasurementResponse,
    summary="Batch-measure multiple images",
    responses={
        400: {"description": "Invalid request body"},
        503: {"description": "ROMP service unavailable"},
    },
)
async def measure_batch(
    payload: BatchMeasureRequest,
    logger: Logger = Depends(get_logger),
    image_service: ImageService = Depends(get_image_service),
    romp_service: ROMPService = Depends(get_romp_service),
    measurement_service: MeasurementService = Depends(get_measurement_service),
):
    """Process 1–10 images sequentially and return all results."""

    results: list[BatchItemResult] = []
    successful = 0

    for item in payload.items:
        tmp_path: Optional[Path] = None
        output_dir: Optional[Path] = None
        try:
            url = str(item.image_url)
            tmp_path = image_service.download_image(url, logger)

            output_dir = Path(tempfile.mkdtemp())
            npz_path = romp_service.run_inference(tmp_path, output_dir, logger)
            measurements = measurement_service.extract_measurements(
                npz_path, item.target_height_cm, logger
            )
            results.append(
                BatchItemResult(
                    image_url=url,
                    success=True,
                    measurements=measurements,
                )
            )
            successful += 1
        except Exception as exc:
            logger.warning(f"Batch item failed ({item.image_url}): {exc}")
            results.append(
                BatchItemResult(
                    image_url=str(item.image_url),
                    success=False,
                    error=str(exc),
                )
            )
        finally:
            if tmp_path:
                image_service.cleanup_file(tmp_path)
            if output_dir:
                image_service.cleanup_dir(output_dir)

    total = len(results)
    return BatchMeasurementResponse(
        results=results,
        total=total,
        successful=successful,
        failed=total - successful,
    )


@router.get(
    "/info",
    response_model=APIInfoResponse,
    summary="List available measurements and API metadata",
)
async def api_info():
    """Return the list of measurements the API can compute together with their types."""

    from romp_pipeline.core.measurement_definitions import (
        MEASUREMENT_TYPES,
        MeasurementType,
    )

    FRIENDLY_DESCRIPTIONS = {
        "height": "Total body height (head top to heels)",
        "neck": "Neck circumference at Adam's apple",
        "front_suit_coat_blazer_length": "Shoulder top to inseam point",
        "full_chest_horizontal": "Chest circumference at nipple level",
        "full_stomach_horizontal": "Stomach circumference at belly button",
        "waist_width": "Waist circumference",
        "hips_seat_width": "Hip/seat circumference",
        "wrist_width_cuff": "Wrist circumference",
        "biceps": "Upper arm (bicep) circumference",
        "forearms": "Forearm circumference",
        "full_sleeve": "Sleeve length (shoulder to wrist)",
        "inside leg height": "Inseam (inner leg length)",
        "thigh_width": "Thigh circumference",
        "calf_width": "Calf circumference",
        "leg_opening_leg_bottom": "Ankle/leg-opening circumference",
        "knee_width": "Knee circumference",
        "full_shoulder_width": "Shoulder-to-shoulder distance",
        "full_crotch_vertical": "Full crotch length (front waist to back waist via crotch)",
        "out_seam_length": "Outer seam length (waist side to heel)",
    }

    items = []
    for name, mtype in MEASUREMENT_TYPES.items():
        items.append(
            MeasurementInfo(
                name=name,
                type=mtype,
                description=FRIENDLY_DESCRIPTIONS.get(name, name.replace("_", " ").title()),
            )
        )

    return APIInfoResponse(
        name=settings.PROJECT_NAME,
        version=settings.VERSION,
        available_measurements=items,
    )
