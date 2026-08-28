# ReconPilot AI

ReconPilot AI is an AI-assisted finance reconciliation agent built for the Razorpay AI Builder Internship 2026 — Track 04: AI Finance Controller.

## What it does

It closes a finance-ops reconciliation loop across a synthetic batch of 200 transaction records:

1. Loads payment, order and settlement records.
2. Generates realistic synthetic data with exact matches, amount differences, duplicates and missing records.
3. Uses a scoring engine combining amount proximity, date proximity, reference similarity and merchant similarity.
4. Automatically matches high-confidence records.
5. Creates an honest exception list for records it cannot safely resolve.
6. Produces throughput, match-rate and exception metrics.
7. Exposes an explainable audit trail for every decision.

This follows the Track 04 requirement to demonstrate a 50+ record synthetic-data batch, measured match rate, throughput and unresolved exceptions.

## Architecture

React dashboard
    |
    v
FastAPI backend
    |
    +--> Reconciliation Agent
    |       +--> Candidate generation
    |       +--> Similarity scoring
    |       +--> Decision policy
    |       +--> Exception classification
    |       +--> Audit trail
    |
    +--> Synthetic dataset generator

## Tech stack

- Frontend: React + Vite
- Backend: Python + FastAPI
- AI/data layer: scikit-learn TF-IDF + feature scoring
- Dataset: synthetic CSV records
- Charts: Recharts

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python generate_data.py
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, normally http://localhost:5173.

## API

- GET `/api/health`
- GET `/api/dataset`
- POST `/api/reconcile`
- GET `/api/metrics`
- GET `/api/audit`

## Demo story

Run reconciliation on the generated 200-record batch and show:

- records processed
- automatic match rate
- unresolved exceptions
- exception categories
- sample audit explanations
- one deliberately unresolved case

Do not claim production payment integration. This submission uses synthetic data and simulated finance operations, as required by the challenge.
