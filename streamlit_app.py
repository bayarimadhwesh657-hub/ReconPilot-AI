import streamlit as st
import sys
from pathlib import Path

# Add backend folder to Python path
BASE_DIR = Path(__file__).parent
BACKEND_DIR = BASE_DIR / "backend"

sys.path.insert(0, str(BACKEND_DIR))

from reconciliation import reconcile, dataset_preview


st.set_page_config(
    page_title="ReconPilot AI",
    page_icon="💳",
    layout="wide"
)

st.title("💳 ReconPilot AI")
st.subheader("Explainable reconciliation for payment, order and settlement records")

if st.button("🚀 Run Reconciliation"):

    with st.spinner("Running AI reconciliation..."):
        metrics, audit = reconcile()

    st.success("AI reconciliation completed!")

    # Metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Records Processed",
        metrics["records_processed"]
    )

    col2.metric(
        "Match Rate",
        f'{metrics["match_rate"]}%'
    )

    col3.metric(
        "Matched",
        metrics["matched_records"]
    )

    col4.metric(
        "Exceptions",
        metrics["exception_count"]
    )

    st.divider()

    # Exception breakdown
    st.subheader("📊 Exception Intelligence")

    breakdown = metrics["exception_breakdown"]

    if breakdown:
        st.bar_chart(breakdown)

    st.divider()

    # Audit trail
    st.subheader("🔍 Audit Trail")

    if audit:
        st.dataframe(
            audit,
            use_container_width=True
        )

    st.divider()

    st.subheader("🤖 Agent Policy")

    st.success("✓ Amount agreement")
    st.success("✓ Settlement-date proximity")
    st.success("✓ Reference + merchant similarity")
    st.success("✓ Conservative confidence threshold")
    st.success("✓ Unresolved cases are escalated")
    st.success("✓ Every decision has an explanation")