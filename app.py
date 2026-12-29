import streamlit as st
from agents import get_client, run_intake_agent, run_root_cause_agent, run_resolution_agent

st.set_page_config(page_title="TriageFlow AI — Autonomous DevOps Agents", page_icon="🤖", layout="wide")

st.title("🤖 TriageFlow AI")
st.caption("Autonomous Multi-Agent SaaS Bug Triage, Root-Cause Diagnosis & Self-Verifying Patch Pipeline")

if "ticket_val" not in st.session_state:
    st.session_state.ticket_val = ""
if "log_val" not in st.session_state:
    st.session_state.log_val = ""
if "code_val" not in st.session_state:
    st.session_state.code_val = ""

api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    api_key = st.sidebar.text_input("Enter Gemini API Key", type="password")

with st.sidebar:
    st.header("System Architecture")
    st.markdown("""
    - **Agent 1 (Intake):** Ticket classification + `inspect_error_logs` tool
    - **Agent 2 (Diagnostics):** Stack trace & code root-cause reasoning
    - **Agent 3 (Resolution):** Patch generation + `validate_python_syntax` tool
    """)
    if st.button("Load Sample Production Bug"):
        st.session_state.ticket_val = "Checkout API throws 500 error whenever a user applies a 100% discount coupon."
        st.session_state.log_val = """Traceback (most recent call last):
  File "billing/checkout.py", line 42, in calculate_total
    discount_ratio = total_amount / discount_value
ZeroDivisionError: division by zero"""
        st.session_state.code_val = """def calculate_total(total_amount, discount_value):
    discount_ratio = total_amount / discount_value
    return max(0, total_amount - discount_value)"""

col1, col2 = st.columns(2)
with col1:
    ticket_input = st.text_area("1. Customer Ticket / Bug Description", key="ticket_val", height=120)
    log_input = st.text_area("2. Error Logs / Stack Trace", key="log_val", height=140)
with col2:
    code_input = st.text_area("3. Relevant Source Code (Optional)", key="code_val", height=285)

if st.button("🚀 Run Autonomous Agent Pipeline", type="primary"):
    if not api_key:
        st.error("Please configure GEMINI_API_KEY in Streamlit Secrets or the sidebar.")
    elif not ticket_input.strip():
        st.warning("Please enter a bug description or click 'Load Sample Production Bug'.")
    else:
        client = get_client(api_key)

        with st.status("Agent 1: Running Intake & Log Inspection Tool...", expanded=True) as s1:
            intake = run_intake_agent(client, ticket_input, log_input)
            st.json(intake)
            s1.update(label=f"Agent 1 Complete — Severity: {intake.get('severity')}", state="complete")

        with st.status("Agent 2: Analyzing Root Cause & Code Context...", expanded=True) as s2:
            diagnosis = run_root_cause_agent(client, intake, code_input, log_input)
            st.json(diagnosis)
            s2.update(label=f"Agent 2 Complete — Confidence: {diagnosis.get('confidence_score')}%", state="complete")

        with st.status("Agent 3: Generating Patch & Verifying Python Syntax...", expanded=True) as s3:
            resolution = run_resolution_agent(client, intake, diagnosis, code_input)
            st.info(resolution["syntax_check"])
            s3.update(label="Agent 3 Complete — Verified Patch Ready", state="complete")

        st.divider()
        r1, r2 = st.columns(2)
        with r1:
            st.subheader("Verified Code Patch")
            st.code(resolution.get("patched_code", ""), language="python")
            st.subheader("Generated Unit Test")
            st.code(resolution.get("unit_test", ""), language="python")
        with r2:
            st.subheader("Customer / Stakeholder Update")
            st.success(resolution.get("customer_response", ""))
