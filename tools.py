import re

def inspect_error_logs(log_text: str) -> dict:
    """Extracts error types, file names, and line numbers from raw stack traces."""
    error_lines = [line.strip() for line in log_text.splitlines() if any(k in line for k in ["Error", "Exception", "Traceback", "Failed", "WARN"])]
    file_refs = re.findall(r'File "([^"]+)", line (\d+)', log_text)
    return {
        "detected_errors": error_lines[:10],
        "file_locations": [{"file": f, "line": l} for f, l in file_refs],
        "total_lines": len(log_text.splitlines())
    }

def validate_python_syntax(code_snippet: str) -> str:
    """Checks whether generated Python patch code has valid syntax."""
    try:
        compile(code_snippet, "<patch>", "exec")
        return "VALID_SYNTAX: Patch compiled cleanly with zero syntax errors."
    except SyntaxError as e:
        return f"SYNTAX_ERROR at line {e.lineno}: {e.msg}"
