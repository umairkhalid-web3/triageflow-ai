import os
import json
import time
import streamlit as st
from google import genai
from google.genai import types
from tools import inspect_error_logs, validate_python_syntax

MODEL_ID = "gemini-3.5-flash-lite"


def get_client(api_key: str = None):
    api_key = api_key or st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in Streamlit secrets or environment.")
    return genai.Client(api_key=api_key)



def generate_with_retry(client, prompt: str, retries: int = 3):
    for attempt in range(retries):
        try:
            return client.models.generate_content(
                model=MODEL_ID,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
        except Exception as e:
            if "503" in str(e) and attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            raise e


def run_intake_agent(client, ticket_text: str, error_logs: str) -> dict:
    tool_output = inspect_error_logs(error_logs)
    prompt = f"""You are Agent 1: Autonomous SaaS Bug Intake & Triage Classifier.
Analyze the customer bug ticket, raw error logs, and extracted log telemetry.

Ticket:
{ticket_text}

Error Logs:
{error_logs}

Log Tool Output: {json.dumps(tool_output)}

Return a JSON object with exact keys:
- "title": concise engineering issue title
- "severity": one of ["Critical", "High", "Medium", "Low"]
- "category": e.g. "API / Backend", "Billing", "Auth", "Database", "UI"
- "summary": 1-2 sentence technical summary
- "reproduction_steps": list of clear steps to reproduce
- "extracted_telemetry": the tool output dictionary
"""
    response = generate_with_retry(client, prompt)
    return json.loads(response.text)


def run_root_cause_agent(client, intake_data: dict, error_logs: str, source_code: str) -> dict:
    prompt = f"""You are Agent 2: Autonomous Root-Cause Diagnosis Engineer.
Correlate the structured intake triage data with the stack trace and source code.

Intake Data:
{json.dumps(intake_data, indent=2)}

Error Logs:
{error_logs}

Source Code Context:
{source_code if source_code.strip() else "No source code provided; infer from stack trace."}

Return a JSON object with exact keys:
- "root_cause": exact technical explanation of why the bug happens
- "affected_component": file, function, or module name
- "confidence_score": integer from 0 to 100
- "fix_strategy": concise plan to fix the bug safely without regressions
"""
    response = generate_with_retry(client, prompt)
    return json.loads(response.text)


def run_resolution_agent(client, intake_data: dict, root_cause_data: dict, source_code: str) -> dict:
    prompt = f"""You are Agent 3: Autonomous Patch & Verification Engineer.
Generate a clean, production-ready Python fix, a comprehensive unit test, and a clear customer/stakeholder update.

Intake Data:
{json.dumps(intake_data, indent=2)}

Root Cause Analysis:
{json.dumps(root_cause_data, indent=2)}

Original Source Code:
{source_code if source_code.strip() else "Write the fixed function based on the stack trace."}

Return a JSON object with exact keys:
- "patched_code": complete, syntactically valid Python code fixing the issue
- "unit_test": valid Python unittest code testing both the edge case and normal behavior
- "customer_response": polite, non-technical update for the customer/support team
"""
    response = generate_with_retry(client, prompt)
    result = json.loads(response.text)
    validation = validate_python_syntax(result.get("patched_code", ""))
    result["syntax_verification"] = validation
    return result
