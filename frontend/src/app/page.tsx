"use client";

import React, { useState } from "react";

export default function Dashboard() {
  const [selectedTab, setSelectedTab] = useState("runs");
  const [selectedRun, setSelectedRun] = useState("run-001");
  const [approveStatus, setApproveStatus] = useState<string | null>(null);

  const steps = [
    { name: "Planner", status: "completed", icon: "✓" },
    { name: "Repository Agent", status: "completed", icon: "✓" },
    { name: "Debugger", status: "completed", icon: "✓" },
    { name: "Code Agent", status: "completed", icon: "✓" },
    { name: "Verification", status: "completed", icon: "✓" },
    { name: "Security", status: "completed", icon: "✓" },
    { name: "Red Team", status: "running", icon: "●" },
    { name: "Reviewer", status: "pending", icon: "○" },
  ];

  const evidence = [
    { file: "src/math/calculator.py", lines: "L12-L15", method: "AST Symbol Match", score: 0.95, snippet: "def divide(a, b):\n    return a / b" },
    { file: "tests/test_math.py", lines: "L8", method: "Keyword Search", score: 0.88, snippet: "def test_divide():\n    assert divide(10, 2) == 5" },
  ];

  const hypotheses = [
    { id: "H1", title: "Missing Zero Check in Division", confidence: 0.95, evidence: "calculator.py:L13 fails on denominator 0" },
    { id: "H2", title: "Incorrect type cast in inputs", confidence: 0.20, evidence: "input inputs are validated as string" },
  ];

  const mockDiff = `--- a/src/math/calculator.py
+++ b/src/math/calculator.py
@@ -12,3 +12,5 @@
 def divide(a, b):
+    if b == 0:
+        raise ValueError("Denominator cannot be zero")
     return a / b`;

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      {/* Sidebar Navigation */}
      <aside className="glass-panel" style={{ width: "260px", padding: "2rem", borderRight: "1px solid var(--border-color)", display: "flex", flexDirection: "column", gap: "2rem" }}>
        <h2 style={{ fontSize: "1.5rem", fontWeight: "bold", background: "var(--accent-gradient)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>FORGE AI</h2>
        <nav style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
          {["Dashboard", "Repositories", "Runs", "Security", "Incidents", "Evaluations"].map((tab) => (
            <button
              key={tab}
              onClick={() => setSelectedTab(tab.toLowerCase())}
              style={{
                textAlign: "left",
                padding: "0.75rem 1rem",
                borderRadius: "8px",
                border: "none",
                background: selectedTab === tab.toLowerCase() ? "var(--accent-gradient)" : "transparent",
                color: "#fff",
                fontWeight: selectedTab === tab.toLowerCase() ? "600" : "400",
                cursor: "pointer",
              }}
              className="interactive-item"
            >
              {tab}
            </button>
          ))}
        </nav>
        <div style={{ marginTop: "auto", fontSize: "0.8rem", color: "var(--text-secondary)" }}>
          <p>Status: <span style={{ color: "var(--success-color)", fontWeight: "bold" }}>● Online</span></p>
          <p>Local Stack (Offline Mode)</p>
        </div>
      </aside>

      {/* Main Panel Content */}
      <main style={{ flex: 1, padding: "2rem", display: "flex", flexDirection: "column", gap: "2rem", overflowY: "auto" }}>
        {/* Top Header Metrics */}
        <header className="glass-panel" style={{ padding: "1.5rem", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h1 style={{ fontSize: "1.25rem", fontWeight: "bold" }}>Agent Orchestrator Control</h1>
            <p style={{ fontSize: "0.9rem", color: "var(--text-secondary)" }}>Run ID: {selectedRun}</p>
          </div>
          <div style={{ display: "flex", gap: "2rem" }}>
            <div style={{ textAlign: "right" }}>
              <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>TOTAL COST</p>
              <p style={{ fontSize: "1.2rem", fontWeight: "bold", color: "var(--accent-cyan)" }}>$0.005</p>
            </div>
            <div style={{ textAlign: "right" }}>
              <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>ACCUMULATED TOKENS</p>
              <p style={{ fontSize: "1.2rem", fontWeight: "bold" }}>2,145</p>
            </div>
            <div style={{ textAlign: "right" }}>
              <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>STATUS</p>
              <p style={{ fontSize: "1.2rem", fontWeight: "bold", color: "var(--success-color)" }}>RUNNING</p>
            </div>
          </div>
        </header>

        {/* Live Execution Workflow Steps */}
        <section className="glass-panel" style={{ padding: "1.5rem" }}>
          <h3 style={{ marginBottom: "1rem", fontSize: "1.1rem" }}>Execution Sequence Graph</h3>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "1rem" }}>
            {steps.map((step, idx) => (
              <div
                key={step.name}
                style={{
                  flex: 1,
                  minWidth: "150px",
                  padding: "1rem",
                  borderRadius: "8px",
                  border: "1px solid var(--border-color)",
                  background: step.status === "running" ? "rgba(6, 182, 212, 0.15)" : "rgba(255, 255, 255, 0.03)",
                  position: "relative",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span style={{ fontSize: "0.85rem", fontWeight: "bold" }}>{step.name}</span>
                  <span style={{
                    color: step.status === "completed" ? "var(--success-color)" : step.status === "running" ? "var(--accent-cyan)" : "var(--text-secondary)",
                    fontWeight: "bold",
                  }}>
                    {step.icon}
                  </span>
                </div>
                <p style={{ fontSize: "0.75rem", color: "var(--text-secondary)", marginTop: "0.25rem" }}>{step.status}</p>
              </div>
            ))}
          </div>
        </section>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "2rem" }}>
          {/* Evidence Gathered */}
          <section className="glass-panel" style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
            <h3 style={{ fontSize: "1.1rem" }}>Evidence & Citations</h3>
            {evidence.map((item, idx) => (
              <div key={idx} style={{ padding: "1rem", borderRadius: "8px", background: "rgba(255, 255, 255, 0.02)", border: "1px solid var(--border-color)" }}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.85rem", marginBottom: "0.5rem" }}>
                  <span style={{ color: "var(--accent-cyan)", fontWeight: "bold" }}>{item.file} ({item.lines})</span>
                  <span style={{ color: "var(--text-secondary)" }}>{item.method}</span>
                </div>
                <pre style={{ fontSize: "0.8rem", background: "rgba(0, 0, 0, 0.2)", padding: "0.5rem", borderRadius: "4px", overflowX: "auto" }}>{item.snippet}</pre>
              </div>
            ))}
          </section>

          {/* Root-cause Hypotheses */}
          <section className="glass-panel" style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
            <h3 style={{ fontSize: "1.1rem" }}>Root-Cause Hypotheses</h3>
            {hypotheses.map((h, idx) => (
              <div key={idx} style={{ padding: "1rem", borderRadius: "8px", background: "rgba(255, 255, 255, 0.02)", border: "1px solid var(--border-color)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <h4 style={{ fontSize: "0.95rem", fontWeight: "bold" }}>{h.title}</h4>
                  <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>Evidence: {h.evidence}</p>
                </div>
                <span style={{ color: h.confidence > 0.8 ? "var(--success-color)" : "var(--text-secondary)", fontWeight: "bold", fontSize: "0.9rem" }}>
                  {(h.confidence * 100).toFixed(0)}% Conf
                </span>
              </div>
            ))}
          </section>
        </div>

        {/* Patch & Approval */}
        <section className="glass-panel" style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1.5rem" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 style={{ fontSize: "1.1rem" }}>Proposed Patch (Diff)</h3>
            <div style={{ display: "flex", gap: "1rem" }}>
              <button onClick={() => setApproveStatus("approved")} className="button-accent" style={{ padding: "0.5rem 1.5rem" }}>Approve PR</button>
              <button onClick={() => setApproveStatus("rejected")} style={{ background: "rgba(239, 68, 68, 0.2)", color: "var(--error-color)", border: "1px solid var(--error-color)", fontWeight: "bold", padding: "0.5rem 1.5rem", borderRadius: "8px", cursor: "pointer" }}>Reject</button>
            </div>
          </div>

          {approveStatus && (
            <div style={{ padding: "1rem", borderRadius: "8px", background: approveStatus === "approved" ? "rgba(16, 185, 129, 0.15)" : "rgba(239, 68, 68, 0.15)", border: `1px solid ${approveStatus === "approved" ? "var(--success-color)" : "var(--error-color)"}` }}>
              <p style={{ fontWeight: "bold" }}>Decision Registered: {approveStatus.toUpperCase()}</p>
              <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)", marginTop: "0.25rem" }}>
                {approveStatus === "approved" ? "Patch is queued for branch push and GitHub PR creation." : "Workflow terminated. Patch returned to engineering feedback loop."}
              </p>
            </div>
          )}

          <pre style={{ padding: "1.5rem", borderRadius: "8px", background: "rgba(0, 0, 0, 0.3)", border: "1px solid var(--border-color)", overflowX: "auto", fontSize: "0.9rem", color: "#a7f3d0", fontFamily: "monospace" }}>
            {mockDiff}
          </pre>
        </section>
      </main>
    </div>
  );
}
