from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from reconciliation import reconcile, dataset_preview
import math
import numpy as np

app = FastAPI(
    title="ReconPilot AI API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Convert NaN / NumPy values into JSON-safe values
def clean_for_json(obj):
    if isinstance(obj, dict):
        return {
            key: clean_for_json(value)
            for key, value in obj.items()
        }

    if isinstance(obj, list):
        return [
            clean_for_json(value)
            for value in obj
        ]

    if isinstance(obj, tuple):
        return [
            clean_for_json(value)
            for value in obj
        ]

    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj

    if isinstance(obj, np.floating):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return float(obj)

    if isinstance(obj, np.integer):
        return int(obj)

    return obj


_last = {
    "metrics": None,
    "audit": []
}


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "ReconPilot AI"
    }


@app.get("/api/dataset")
def dataset():
    return dataset_preview()


@app.post("/api/reconcile")
def run_reconciliation():
    metrics, audit = reconcile()

    metrics = clean_for_json(metrics)
    audit = clean_for_json(audit)

    _last["metrics"] = metrics
    _last["audit"] = audit

    return {
        "metrics": metrics,
        "audit": audit
    }


@app.get("/api/metrics")
def metrics():
    if _last["metrics"] is None:
        m, a = reconcile()

        m = clean_for_json(m)
        a = clean_for_json(a)

        _last["metrics"] = m
        _last["audit"] = a

    return _last["metrics"]


@app.get("/api/audit")
def audit():
    if not _last["audit"]:
        m, a = reconcile()

        m = clean_for_json(m)
        a = clean_for_json(a)

        _last["metrics"] = m
        _last["audit"] = a

    return _last["audit"]