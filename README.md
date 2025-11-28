# GST Invoice Agent — Fully Agentic Prototype

**What this repo contains**

A runnable prototype that:
- Accepts PDF tax invoice uploads (FastAPI)
- OCRs the PDF (Tesseract / EasyOCR fallback)
- Uses an LLM (OpenAI placeholder) to extract structured invoice JSON
- Runs GST/ITC validation rules
- Produces an Excel (.xlsx) output
- Implements an agentic self-correction loop and vendor-template learning placeholders
- Integrates (placeholder) GSTN IRP / GSTIN status checks
- Includes a React single-file upload widget and a simple manual review UI for low-confidence invoices

This is **prototype-quality**: production hardening (security, rate-limiting, authentication, error handling, scaling) is required before real use.

---

## Quickstart (local, development)

Prereqs:
- Python 3.10+
- Tesseract OCR installed and available on PATH
- Node (optional if building frontend)

1. Create a virtualenv and install Python deps:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Create a `.env` file in the repo root (see `.env.example`) and set at minimum:
```
OPENAI_API_KEY=sk-...
STORAGE_PATH=./data
MAX_RETRIES=2
GSTN_API_KEY=your_gstn_api_key (optional)
```

3. Run the FastAPI server:

```bash
uvicorn app:app --reload --port 8000
```

4. Open the demo frontend (there are two single-file React components provided) or call `/upload` using `curl` or Postman.

---

## Files of interest
- `app.py` — FastAPI app and orchestrator
- `ocr_utils.py` — OCR helpers
- `extractor.py` — LLM prompt and JSON parsing glue (OpenAI HTTP)
- `validator.py` — GST/ITC validation rules
- `excel_utils.py` — Excel generation
- `gstn_client.py` — placeholder GSTN IRP / GSTIN status client (fill credentials)
- `frontend/UploadWidget.jsx` — single-file React upload widget
- `frontend/ManualReview.jsx` — manual review UI for low-confidence invoices
- `Dockerfile` and `docker-compose.yml` — containerized example

---

## GSTN / IRP integration
There are placeholders in `gstn_client.py` showing where to add IRP/IRN or GSTIN status calls. When you provide API details, put them in `.env` and update code accordingly.

Be mindful of GSTN terms of use and rate limits.

---

## Docker
Build and run:

```bash
docker build -t gst-agent .
docker run -p 8000:8000 --env-file .env gst-agent
```

Or use docker-compose (provided) to run with a small Redis service (template) for queueing.

---

## Notes & Next steps
- This repo is intentionally opinionated but modular. Replace the LLM call in `extractor.py` with your internal LLM if required.
- Add authentication for the `/upload` and manual review endpoints before using with real invoices.
- For large-scale use, move storage to S3 and DB to Postgres; run workers in separate containers.

If you want, I can now:
- Add a GitHub Actions workflow to build and push an image.
- Wire up GSTN IRP integration if you provide API credentials.
- Add a small Postgres schema & Alembic migration for templates and audit logs.

