import time

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
import torch

from romp_pipeline.api.models.schemas import HealthResponse
from romp_pipeline.api.dependencies import get_romp_service
from romp_pipeline.api.services.romp_service import ROMPService
from romp_pipeline.api.config import settings

router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="General health check")
async def health_check(
    request: Request,
    romp_service: ROMPService = Depends(get_romp_service),
):
    romp_available = romp_service.check_availability()
    start_time = getattr(request.app.state, "start_time", None)
    uptime = round(time.time() - start_time, 2) if start_time else None

    return HealthResponse(
        status="ready" if romp_available else "degraded",
        romp_available=romp_available,
        device="GPU" if torch.cuda.is_available() else "CPU",
        version=settings.VERSION,
        uptime_seconds=uptime,
    )


@router.get("/health/live", summary="Liveness probe")
async def liveness_probe():
    """Returns 200 if the process is alive (Kubernetes liveness)."""
    return {"status": "alive"}


@router.get("/health/ready", summary="Readiness probe")
async def readiness_probe(
    romp_service: ROMPService = Depends(get_romp_service),
):
    """Returns 200 when ROMP is available, 503 otherwise (Kubernetes readiness)."""
    if not romp_service.check_availability():
        return JSONResponse(
            status_code=503,
            content={"status": "not ready", "detail": "ROMP not available"},
        )
    return {"status": "ready"}
