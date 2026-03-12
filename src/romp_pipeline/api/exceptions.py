import logging

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

logger = logging.getLogger(__name__)


class APIException(Exception):
    """Base class for API exceptions with a machine-readable error code."""

    code: str = "api_error"

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
    ):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ROMPNotAvailableError(APIException):
    code = "romp_unavailable"

    def __init__(self):
        super().__init__(
            "ROMP is not installed or not available",
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )


class ImageDownloadError(APIException):
    code = "image_download_failed"

    def __init__(self, detail: str):
        super().__init__(
            f"Failed to download image: {detail}", status.HTTP_400_BAD_REQUEST
        )


class ImageValidationError(APIException):
    code = "image_validation_failed"

    def __init__(self, detail: str):
        super().__init__(f"Invalid image: {detail}", status.HTTP_400_BAD_REQUEST)


class MeasurementExtractionError(APIException):
    code = "measurement_extraction_failed"

    def __init__(self, detail: str):
        super().__init__(
            f"Measurement extraction failed: {detail}",
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


class ROMPProcessingError(APIException):
    code = "romp_processing_failed"

    def __init__(self, detail: str):
        super().__init__(
            f"ROMP processing failed: {detail}",
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def api_exception_handler(request: Request, exc: APIException):
    logger.error("API Exception: %s (Status: %s)", exc.message, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "code": exc.code},
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    logger.warning("Validation error: %s", exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "code": "validation_error",
            "errors": exc.errors(),
        },
    )


async def general_exception_handler(request: Request, exc: Exception):
    logger.exception("Unexpected error occurred")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error", "code": "internal_error"},
    )
