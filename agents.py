import json
from google import genai
from google.genai import types
from tools import inspect_error_logs, validate_python_syntax

MODEL_ID = "gemini-3.5-flash-lite"



def get_client(api_key: str):
    return genai.Client(api_key=api_key)    
    
def run_intake_agent(client, ticket_text: str, log_text: str) -> dict:
    """Agent 1: Classifies ticket and runs log inspection tool."""
    tool_findings = inspect_error_logs(log_text) if log_text.strip() else {"detected_errors": [], "file_locations": []}
    
    prompt = f"""
    You are Agent 1 (Intake & Triage Classifier) in an autonomous SaaS DevOps system.
    Analyze the support ticket and automated log tool output.
    Return ONLY valid JSON with keys: "title", "severity" (Critical/High/Medium/Low), "category", "summary", "reproduction_steps".

    Ticket: {ticket_text}
    Log Tool Output: {json.dumps(tool_findings)}
    """
    res = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    data = json.loads(res.text)
    data["tool_telemetry"] = tool_findings
    return data

def run_root_cause_agent(client, intake_data: dict, code_context: str, log_text: str) -> dict:
    """Agent 2: Diagnoses root cause using intake state and source code."""
    prompt = f"""
    You are Agent 2 (Autonomous Root-Cause Engineer).
    Using Agent 1's structured triage report, logs, and source code, pinpoint the exact technical root cause.
    Return ONLY valid JSON with keys: "root_cause", "affected_component", "confidence_score" (0-100), "fix_strategy".

    Agent 1 Triage Data: {json.dumps(intake_data)}
    Logs: {log_text}
    Source Code: {code_context}
    """
    res = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    return json.loads(res.text)

def run_resolution_agent(client, intake_data: dict, diagnosis_data: dict, code_context: str) -> dict:
    """Agent 3: Generates code patch, verifies syntax via tool, and writes customer update."""
    prompt = f"""
    You are Agent 3 (Resolution & Patch Engineer).
    Generate a clean Python code fix, a unit test, and a polite customer/team status update.
    Return ONLY valid JSON with keys: "patched_code", "unit_test", "customer_response".

    Triage: {json.dumps(intake_data)}
    Root Cause: {json.dumps(diagnosis_data)}
    Original Code: {code_context}
    """
    res = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    result = json.loads(res.text)
    result["syntax_check"] = validate_python_syntax(result.get("patched_code", ""))
    return result
