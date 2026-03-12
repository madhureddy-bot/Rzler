# AGENTS.md — Cursor Cloud Agent Instructions

## Project Overview

ROMP Pipeline is a Python FastAPI service that uses ROMP (Regression of Multiple People) and SMPL body models to extract anthropometric measurements from images. It exposes a REST API with `/measure` and `/health` endpoints.

## Tech Stack

- **Language:** Python 3.8+
- **Framework:** FastAPI + Uvicorn
- **ML/CV:** PyTorch, simple-romp, smplx, trimesh, OpenCV
- **Package Manager:** pip with `pyproject.toml` (setuptools)

## Project Structure

```
src/romp_pipeline/
├── api/                    # FastAPI application
│   ├── main.py             # App factory and run_server()
│   ├── config.py           # Pydantic settings (env vars / .env)
│   ├── dependencies.py     # Shared FastAPI dependencies
│   ├── exceptions.py       # Exception handlers
│   ├── logging_config.py   # Structured logging setup
│   ├── middleware.py        # Request ID, timeout middleware
│   ├── models/schemas.py   # Pydantic request/response schemas
│   ├── routers/
│   │   ├── health.py       # GET /health, /health/live, /health/ready
│   │   └── measurement.py  # POST /measure
│   └── services/
│       ├── image_service.py       # Image download/validation
│       ├── measurement_service.py # Orchestrates ROMP → measurements
│       └── romp_service.py        # ROMP CLI subprocess wrapper
├── config/
│   └── settings.py         # Shared config utilities
└── core/                   # Measurement computation logic
    ├── joint_definitions.py
    ├── landmark_definitions.py
    ├── measure.py
    ├── measurement_definitions.py
    └── utils.py
```

## Environment Setup

### Install dependencies

```bash
pip install numpy Cython wheel setuptools
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install simple-romp
pip install -e .
```

### Required data assets (for full functionality)

The ROMP/SMPL model files must be placed under `data/`. See `docs/installation.md` for download instructions. Without these files, the `/measure` endpoint will return errors, but the API will still start and `/health` endpoints will work.

## Running the Application

```bash
# Option 1: Using the installed script
romp-api

# Option 2: Using uvicorn directly
uvicorn romp_pipeline.api.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`. Swagger docs at `http://localhost:8000/docs`.

## Running Tests

```bash
pytest
```

## Linting and Formatting

```bash
black src/          # Code formatting
ruff check src/     # Linting
mypy src/           # Type checking (optional)
```

## Configuration

Settings are managed via environment variables or `.env` file. Key settings:

| Variable | Default | Description |
|----------|---------|-------------|
| `API_V1_STR` | `""` | Optional URL prefix (e.g., `/api/v1`) |
| `MAX_UPLOAD_SIZE_BYTES` | `20971520` | Max upload size (20 MB) |
| `DOWNLOAD_TIMEOUT` | `20` | Image download timeout (seconds) |
| `ROMP_TIMEOUT` | `60` | ROMP subprocess timeout (seconds) |
| `LOG_LEVEL` | `INFO` | Logging level |
| `BACKEND_CORS_ORIGINS` | `*` | Comma-separated CORS origins |

## Cursor Cloud Specific Instructions

### Testing guidance

- For API code changes, start the server with `uvicorn` and test endpoints using `curl`.
- For core measurement logic changes, run `pytest` to execute unit tests.
- For UI/docs changes, no manual browser testing is required.
- The `/health` endpoint is the simplest way to verify the server starts correctly.

### Environment limitations

- SMPL model files (`data/smpl_models/`) are not included in the repo due to licensing. The API will start but `/measure` will fail without them.
- GPU is not available in Cloud Agent VMs. Use CPU-only PyTorch.
