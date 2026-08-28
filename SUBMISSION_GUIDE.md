# Razorpay Submission Guide

## Suggested submission

Track: **04 — AI Finance Controller**

Project: **ReconPilot AI — Explainable AI Finance Reconciliation Agent**

### Project objective
Build an AI-assisted reconciliation agent that closes the payment-to-settlement matching loop across a 200-record synthetic batch, automatically resolving high-confidence matches while escalating ambiguous exceptions with an audit trail.

### What it solves
Finance teams often reconcile payment and settlement records manually. ReconPilot AI compares records across multiple signals, resolves safe matches, and produces an exception queue for cases requiring human review.

### Before submitting

- [ ] Push this project to a **public GitHub repository**.
- [ ] Run the backend and frontend locally.
- [ ] Capture your own demo showing the 200-record batch.
- [ ] Explain the scoring and safety gate in your pitch.
- [ ] Report the actual metrics displayed by your running version.
- [ ] Show at least one unresolved exception and explain why the agent refused to auto-match it.
- [ ] Do not claim that this demo processes real Razorpay production transactions.
- [ ] Add your GitHub URL to the Google Form.
- [ ] Add your 5-minute video URL to the Google Form.

## 5-minute pitch structure

**0:00–0:30 — Problem**

Finance reconciliation is a manual verification loop. A payment can have a missing settlement, amount mismatch, date drift or corrupted reference.

**0:30–1:10 — Solution**

ReconPilot AI is an explainable reconciliation agent. It compares payment and settlement records using amount, date, merchant and reference signals, then applies a conservative safety gate.

**1:10–3:20 — Live demo**

- Start with the dashboard.
- Show 200 records.
- Click Run reconciliation.
- Show match rate, throughput and exception count.
- Filter to unresolved.
- Explain several decisions.
- Highlight one case where the agent refused to match.

**3:20–4:15 — Technical architecture**

React → FastAPI → reconciliation agent → TF-IDF similarity + numeric/date scoring → policy gate → audit trail.

**4:15–5:00 — Results and future work**

Discuss measured match rate, unresolved exceptions, throughput, and how the next version could integrate Razorpay test-mode data, human approval, settlement APIs and production-grade observability.
