# Resume Agent (FastAPI Foundation)

Starter foundation for the Resume Agent MVP API.

## Prerequisites

- Python 3.13+
- `uv` (recommended) or `pip`

## Environment Variables

Create a `.env` file with:

```env
GEMINI_API_KEY=your-key
GEMINI_MODEL=gemini-2.5-flash
REQUEST_TIMEOUT_SECONDS=30
LOG_LEVEL=INFO
```

## Install

Using `uv`:

```bash
uv sync --extra dev
```

Using `pip`:

```bash
pip install -e ".[dev]"
```

## Run Locally

```bash
uvicorn app.main:app --reload
```

or

```bash
python main.py
```

## Current API

- `GET /health`
- `POST /analyze` (placeholder response until ADK integration is added)
