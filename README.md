# 🤖 TriageFlow AI — Autonomous Multi-Agent SaaS Bug Triage & Patch Pipeline

**TriageFlow AI** is an autonomous, multi-agent DevOps system built with **Google Gemini (`gemini-3.5-flash-lite`)** and **Streamlit** for the **Zyrelyx Global AI Hackathon**. It transforms raw customer bug reports, stack traces, and source code into verified, production-ready code patches, unit tests, and stakeholder updates in seconds.

🔗 **Live App:** https://streamlit.app

---

## 🏗️ Multi-Agent Architecture

TriageFlow AI orchestrates a deterministic 3-agent pipeline with automated tool-calling and self-verification:

1. **Agent 1 — Intake & Log Inspection Classifier (`run_intake_agent`)**
   * Parses unstructured customer support tickets and invokes the custom `inspect_error_logs` tool to extract exception types, tracebacks, and affected file paths.
   * Outputs structured JSON triage metadata (`title`, `severity`, `category`, `summary`, `reproduction_steps`).

2. **Agent 2 — Autonomous Root-Cause Engineer (`run_root_cause_agent`)**
   * Cross-references Agent 1's structured triage telemetry with the raw stack trace and source code context.
   * Pinpoints the exact technical root cause, affected component, confidence score (`0–100`), and remediation strategy.

3. **Agent 3 — Resolution, Unit-Test & Verification Engineer (`run_resolution_agent`)**
   * Generates a clean Python code fix (`patched_code`), a `unittest` suite (`unit_test`), and a customer/stakeholder status update (`customer_response`).
   * Automatically runs the `validate_python_syntax` AST tool on the generated patch to guarantee syntax validity before surfacing it to engineers.

---

## 🛠️ Tech Stack
* **AI Model & SDK:** Google GenAI SDK (`google-genai`) with `gemini-3.5-flash-lite` & Structured JSON Outputs
* **Frontend & Orchestration:** Streamlit
* **Verification Tools:** Python `ast` syntax validator & regex log telemetry extractor

---

## 🚀 Run Locally

```bash
git clone https://github.com
cd triageflow-ai
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key_here"
streamlit run app.py
```
