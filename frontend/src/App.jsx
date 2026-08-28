import React, { useEffect, useMemo, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const API = "http://localhost:8000";

function App() {
  const [metrics, setMetrics] = useState(null);
  const [audit, setAudit] = useState([]);
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState("all");
  const [error, setError] = useState("");

  async function run() {
    setLoading(true);
    setError("");

    try {
      console.log("Starting ReconPilot reconciliation...");

      const res = await fetch(`${API}/api/reconcile`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
      });

      console.log("Backend status:", res.status);

      if (!res.ok) {
        throw new Error(`Backend returned HTTP ${res.status}`);
      }

      const data = await res.json();

      console.log("ReconPilot response:", data);

      if (!data.metrics) {
        throw new Error("Backend response does not contain metrics.");
      }

      setMetrics(data.metrics);
      setAudit(Array.isArray(data.audit) ? data.audit : []);
    } catch (err) {
      console.error("ReconPilot error:", err);

      setError(
        "Unable to run reconciliation. Please make sure the FastAPI backend is running on http://localhost:8000."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    run();
  }, []);

  const visible = useMemo(() => {
    if (filter === "matched") {
      return audit.filter((x) => x.status === "matched");
    }

    if (filter === "unresolved") {
      return audit.filter((x) => x.status === "unresolved");
    }

    return audit;
  }, [audit, filter]);

  const chartData = metrics
    ? Object.entries(metrics.exception_breakdown || {}).map(
        ([name, value]) => ({
          name,
          value,
        })
      )
    : [];

  return (
    <div className="app">
      <header>
        <div>
          <div className="eyebrow">AI FINANCE CONTROLLER</div>

          <h1>
            ReconPilot <span>AI</span>
          </h1>

          <p>
            Explainable reconciliation for payment, order and settlement
            records.
          </p>
        </div>

        <button onClick={run} disabled={loading}>
          {loading ? "Running agent..." : "Run reconciliation"}
        </button>
      </header>

      {error && (
        <div className="error-box">
          <strong>Reconciliation Error</strong>
          <p>{error}</p>

          <button onClick={run} disabled={loading}>
            Try Again
          </button>
        </div>
      )}

      {loading && !metrics && (
        <div className="loading-box">
          <div className="loader"></div>

          <h2>ReconPilot AI is analyzing transactions...</h2>

          <p>
            Comparing payment records with settlement records and generating
            explainable decisions.
          </p>

          <small>
            This may take a few seconds for the 200-record demo dataset.
          </small>
        </div>
      )}

      {metrics && (
        <>
          <section className="metrics">
            <Metric
              title="Records processed"
              value={metrics.records_processed ?? 0}
            />

            <Metric
              title="Auto-match rate"
              value={`${metrics.match_rate ?? 0}%`}
            />

            <Metric
              title="Matched"
              value={metrics.matched_records ?? 0}
            />

            <Metric
              title="Exceptions"
              value={metrics.unresolved_records ?? 0}
            />

            <Metric
              title="Throughput"
              value={`${metrics.throughput_records_per_second ?? 0}/s`}
            />
          </section>

          <section className="grid">
            <div className="panel">
              <div className="panel-title">
                <div>
                  <h2>Exception intelligence</h2>
                  <span>AI decision breakdown</span>
                </div>
              </div>

              <div className="chart">
                {chartData.length > 0 ? (
                  <ResponsiveContainer width="100%" height={280}>
                    <BarChart data={chartData}>
                      <XAxis
                        dataKey="name"
                        tick={{ fontSize: 11 }}
                      />

                      <YAxis allowDecimals={false} />

                      <Tooltip />

                      <Bar dataKey="value" />
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="empty-chart">
                    No exceptions detected.
                  </div>
                )}
              </div>
            </div>

            <div className="panel">
              <div className="panel-title">
                <div>
                  <h2>Agent policy</h2>
                  <span>Safety gate</span>
                </div>
              </div>

              <div className="policy">
                <div>✓ Amount agreement</div>

                <div>✓ Settlement-date proximity</div>

                <div>✓ Reference + merchant similarity</div>

                <div>✓ Conservative confidence threshold</div>

                <div>✓ Unresolved cases are escalated</div>

                <div>✓ Every decision has an explanation</div>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="panel-title">
              <div>
                <h2>Audit trail</h2>

                <span>
                  {audit.length} reconciliation decisions
                </span>
              </div>

              <div className="filters">
                {["all", "matched", "unresolved"].map((x) => (
                  <button
                    key={x}
                    className={filter === x ? "active" : ""}
                    onClick={() => setFilter(x)}
                  >
                    {x}
                  </button>
                ))}
              </div>
            </div>

            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Transaction</th>
                    <th>Status</th>
                    <th>Confidence</th>
                    <th>Settlement</th>
                    <th>Exception</th>
                    <th>Agent explanation</th>
                  </tr>
                </thead>

                <tbody>
                  {visible.slice(0, 60).map((row, i) => (
                    <tr key={i}>
                      <td>{row.transaction_id || "—"}</td>

                      <td>
                        <span
                          className={`badge ${
                            row.status || "unknown"
                          }`}
                        >
                          {row.status || "unknown"}
                        </span>
                      </td>

                      <td>
                        {row.confidence !== null &&
                        row.confidence !== undefined
                          ? `${(
                              Number(row.confidence) * 100
                            ).toFixed(1)}%`
                          : "—"}
                      </td>

                      <td>{row.matched_settlement || "—"}</td>

                      <td>{row.exception_type || "—"}</td>

                      <td>{row.reason || "No explanation available"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {visible.length === 0 && (
              <div className="empty-table">
                No records found for this filter.
              </div>
            )}

            <small>
              Showing up to 60 audit events in the demo view.
            </small>
          </section>

          <section className="summary-panel">
            <div>
              <strong>AI reconciliation completed</strong>

              <p>
                ReconPilot analyzed{" "}
                <strong>
                  {metrics.records_processed ?? 0}
                </strong>{" "}
                payment records against{" "}
                <strong>
                  {metrics.settlement_records ?? 0}
                </strong>{" "}
                settlement records.
              </p>
            </div>

            <div className="summary-stat">
              <span>Match rate</span>

              <strong>{metrics.match_rate ?? 0}%</strong>
            </div>

            <div className="summary-stat">
              <span>Exceptions</span>

              <strong>{metrics.exception_count ?? 0}</strong>
            </div>
          </section>
        </>
      )}

      <footer>
        <span>ReconPilot AI</span>

        <span>
          Explainable Finance Automation • Demo Environment
        </span>
      </footer>
    </div>
  );
}

function Metric({ title, value }) {
  return (
    <div className="metric">
      <span>{title}</span>

      <strong>{value}</strong>
    </div>
  );
}

export default App;