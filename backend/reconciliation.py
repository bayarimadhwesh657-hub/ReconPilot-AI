from pathlib import Path
from datetime import datetime
import math
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DATA = Path(__file__).parent / "data"


# ---------------------------------------------------------
# Convert values to JSON-safe Python values
# ---------------------------------------------------------
def _clean_value(value):
    """
    Convert pandas / numpy values into values that FastAPI
    can safely serialize as JSON.
    """

    # Handle pandas missing values
    if pd.isna(value):
        return None

    # Handle datetime values
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()

    # Handle float NaN / infinity
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None
        return value

    # Convert numpy scalar values
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass

    return value


def _clean_records(records):
    """
    Recursively clean dictionaries/lists so that the
    final FastAPI response contains valid JSON.
    """

    if isinstance(records, dict):
        return {
            str(key): _clean_records(value)
            for key, value in records.items()
        }

    if isinstance(records, list):
        return [_clean_records(value) for value in records]

    return _clean_value(records)


# ---------------------------------------------------------
# Date similarity
# ---------------------------------------------------------
def _date_score(a, b):

    try:
        da = pd.to_datetime(a)
        db = pd.to_datetime(b)

        if pd.isna(da) or pd.isna(db):
            return 0.0

        days = abs((da - db).days)

        if days == 0:
            return 1.0

        if days == 1:
            return 0.95

        if days == 2:
            return 0.85

        if days <= 3:
            return 0.70

        if days <= 5:
            return 0.45

        return 0.10

    except Exception:
        return 0.0


# ---------------------------------------------------------
# Amount similarity
# ---------------------------------------------------------
def _amount_score(a, b):

    try:

        if pd.isna(a) or pd.isna(b):
            return 0.0

        a = float(a)
        b = float(b)

        if a == 0:
            return 0.0

        diff = abs(a - b)
        pct = diff / abs(a)

        if diff < 0.01:
            return 1.0

        if pct <= 0.005:
            return 0.97

        if pct <= 0.01:
            return 0.90

        if pct <= 0.03:
            return 0.65

        if pct <= 0.10:
            return 0.30

        return 0.0

    except Exception:
        return 0.0


# ---------------------------------------------------------
# Text similarity
# ---------------------------------------------------------
def _text_similarity(pay, settle):

    try:

        left = (
            f"{pay.get('transaction_id', '')} "
            f"{pay.get('merchant_id', '')} "
            f"{pay.get('merchant_name', '')}"
        )

        right = (
            f"{settle.get('transaction_id', '')} "
            f"{settle.get('merchant_id', '')} "
            f"{settle.get('merchant_name', '')}"
        )

        vec = TfidfVectorizer(
            analyzer="char",
            ngram_range=(2, 5)
        )

        matrix = vec.fit_transform([left, right])

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0]

        if math.isnan(similarity) or math.isinf(similarity):
            return 0.0

        return float(similarity)

    except Exception:
        return 0.0


# ---------------------------------------------------------
# Generate reconciliation reason
# ---------------------------------------------------------
def _reason(
    payment,
    settlement,
    score,
    amount_score,
    date_score,
    text_score
):

    reasons = []

    if amount_score >= 0.97:
        reasons.append("amount matches")

    elif amount_score >= 0.65:
        reasons.append("amount is close")

    else:
        reasons.append("amount mismatch")

    if date_score >= 0.95:
        reasons.append(
            "date is within expected settlement window"
        )

    elif date_score >= 0.70:
        reasons.append(
            "date is moderately close"
        )

    else:
        reasons.append("date drift")

    if text_score >= 0.85:
        reasons.append(
            "reference/merchant similarity is high"
        )

    elif text_score >= 0.55:
        reasons.append(
            "reference similarity is partial"
        )

    else:
        reasons.append(
            "reference similarity is weak"
        )

    return "; ".join(reasons)


# ---------------------------------------------------------
# Main reconciliation function
# ---------------------------------------------------------
def reconcile():

    start = datetime.now()

    payments_path = DATA / "payments.csv"
    settlements_path = DATA / "settlements.csv"

    # Check files exist
    if not payments_path.exists():
        raise FileNotFoundError(
            f"Payments file not found: {payments_path}"
        )

    if not settlements_path.exists():
        raise FileNotFoundError(
            f"Settlements file not found: {settlements_path}"
        )

    # Read CSV files
    payments = pd.read_csv(payments_path)
    settlements = pd.read_csv(settlements_path)

    used = set()
    results = []

    # -----------------------------------------------------
    # Process every payment
    # -----------------------------------------------------
    for _, p in payments.iterrows():

        candidates = []

        for sidx, s in settlements.iterrows():

            # Do not reuse a settlement
            if sidx in used:
                continue

            # Merchant must match
            if str(p.get("merchant_id", "")) != str(
                s.get("merchant_id", "")
            ):
                continue

            # Calculate individual scores
            amount_score = _amount_score(
                p.get("amount"),
                s.get("amount")
            )

            date_score = _date_score(
                p.get("transaction_date"),
                s.get("transaction_date")
            )

            # Convert Series to dictionaries
            payment_dict = p.to_dict()
            settlement_dict = s.to_dict()

            text_score = _text_similarity(
                payment_dict,
                settlement_dict
            )

            # Overall weighted score
            score = (
                0.50 * amount_score
                + 0.25 * date_score
                + 0.25 * text_score
            )

            candidates.append(
                (
                    score,
                    sidx,
                    amount_score,
                    date_score,
                    text_score
                )
            )

        # Sort candidates by highest score
        candidates.sort(
            key=lambda x: x[0],
            reverse=True
        )

        # -------------------------------------------------
        # No settlement candidate
        # -------------------------------------------------
        if not candidates:

            results.append({
                "transaction_id": _clean_value(
                    p.get("transaction_id")
                ),
                "status": "unresolved",
                "exception_type": "missing_settlement",
                "confidence": 0.0,
                "matched_settlement": None,
                "amount": _clean_value(
                    p.get("amount")
                ),
                "reason": (
                    "No settlement candidate found "
                    "for the merchant."
                )
            })

            continue

        # Best candidate
        score, sidx, amount_score, date_score, text_score = (
            candidates[0]
        )

        s = settlements.iloc[sidx]

        settlement_id = _clean_value(
            s.get("settlement_id")
        )

        payment_amount = _clean_value(
            p.get("amount")
        )

        # -------------------------------------------------
        # Safety gate for automatic matching
        # -------------------------------------------------
        if (
            score >= 0.86
            and amount_score >= 0.90
            and date_score >= 0.70
            and text_score >= 0.55
        ):

            used.add(sidx)

            results.append({
                "transaction_id": _clean_value(
                    p.get("transaction_id")
                ),
                "status": "matched",
                "exception_type": None,
                "confidence": round(
                    float(score),
                    4
                ),
                "matched_settlement": settlement_id,
                "amount": payment_amount,
                "reason": _reason(
                    p.to_dict(),
                    s.to_dict(),
                    score,
                    amount_score,
                    date_score,
                    text_score
                )
            })

        # -------------------------------------------------
        # Unresolved transaction
        # -------------------------------------------------
        else:

            if amount_score < 0.65:
                exception_type = "amount_mismatch"

            elif date_score < 0.70:
                exception_type = "date_drift"

            elif text_score < 0.55:
                exception_type = "reference_mismatch"

            else:
                exception_type = "low_confidence"

            results.append({
                "transaction_id": _clean_value(
                    p.get("transaction_id")
                ),
                "status": "unresolved",
                "exception_type": exception_type,
                "confidence": round(
                    float(score),
                    4
                ),
                "matched_settlement": settlement_id,
                "amount": payment_amount,
                "reason": _reason(
                    p.to_dict(),
                    s.to_dict(),
                    score,
                    amount_score,
                    date_score,
                    text_score
                )
            })

    # ---------------------------------------------------------
    # Detect orphan settlements
    # ---------------------------------------------------------
    matched_ids = {
        r["matched_settlement"]
        for r in results
        if r["status"] == "matched"
    }

    for _, s in settlements.iterrows():

        settlement_id = _clean_value(
            s.get("settlement_id")
        )

        if settlement_id not in matched_ids:

            # Avoid duplicate representation
            already_present = any(
                r.get("matched_settlement") == settlement_id
                for r in results
            )

            if not already_present:

                results.append({
                    "transaction_id": None,
                    "status": "unresolved",
                    "exception_type": "orphan_settlement",
                    "confidence": 0.0,
                    "matched_settlement": settlement_id,
                    "amount": _clean_value(
                        s.get("amount")
                    ),
                    "reason": (
                        "Settlement record has no "
                        "safely matched payment."
                    )
                })

    # ---------------------------------------------------------
    # Calculate metrics
    # ---------------------------------------------------------
    elapsed = max(
        (datetime.now() - start).total_seconds(),
        0.001
    )

    # Convert all records to JSON-safe values
    results = _clean_records(results)

    df = pd.DataFrame(results)

    if df.empty:

        matched = 0
        unresolved = 0
        exception_breakdown = {}

    else:

        matched = int(
            (df["status"] == "matched").sum()
        )

        unresolved = int(
            (df["status"] == "unresolved").sum()
        )

        exception_breakdown = (
            df[
                df["status"] == "unresolved"
            ]["exception_type"]
            .value_counts()
            .to_dict()
        )

        exception_breakdown = _clean_records(
            exception_breakdown
        )

    payment_count = len(payments)

    if payment_count > 0:
        match_rate = round(
            (matched / payment_count) * 100,
            2
        )
    else:
        match_rate = 0.0

    metrics = {
        "records_processed": int(
            len(payments)
        ),

        "settlement_records": int(
            len(settlements)
        ),

        "matched_records": matched,

        "unresolved_records": unresolved,

        "match_rate": match_rate,

        "throughput_records_per_second": round(
            len(payments) / elapsed,
            2
        ),

        "processing_time_ms": round(
            elapsed * 1000,
            2
        ),

        "exception_count": unresolved,

        "exception_breakdown": exception_breakdown
    }

    # Final safety cleanup
    metrics = _clean_records(metrics)
    results = _clean_records(results)

    return metrics, results


# ---------------------------------------------------------
# Dataset preview
# ---------------------------------------------------------
def dataset_preview():

    payments_path = DATA / "payments.csv"
    settlements_path = DATA / "settlements.csv"

    payments = pd.read_csv(
        payments_path
    )

    settlements = pd.read_csv(
        settlements_path
    )

    result = {
        "payments": payments.head(20).to_dict(
            orient="records"
        ),

        "settlements": settlements.head(20).to_dict(
            orient="records"
        )
    }

    # Important:
    # This also removes NaN values from dataset preview.
    return _clean_records(result)