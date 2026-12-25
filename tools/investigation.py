import json
from langchain_core.tools import tool
from aws.cloudwatch_service import fetch_recent_logs
from storage.history import search_history

@tool
def inspect_cloudwatch_logs(minutes: int = 120) -> str:
    """Retrieve recent real application log events from the configured AWS CloudWatch log group."""
    try:
        logs = fetch_recent_logs(minutes=minutes, limit=200)
        return json.dumps({"source":"AWS CloudWatch","count":len(logs),"events":logs}, default=str)
    except Exception as exc:
        return json.dumps({"source":"AWS CloudWatch","error":str(exc)})

@tool
def search_previous_incidents(keyword: str) -> str:
    """Search locally stored previous CloudSentry investigations for similar incidents."""
    return json.dumps({"source":"SQLite incident history","matches":search_history(keyword)})

@tool
def summarize_service_errors(service_keyword: str = "") -> str:
    """Count errors and warnings in recent AWS CloudWatch events, optionally filtered by keyword."""
    try:
        logs = fetch_recent_logs(minutes=120, limit=200)
        selected = [x for x in logs if not service_keyword or service_keyword.lower() in x["message"].lower()]
        errors = [x for x in selected if "ERROR" in x["message"].upper() or "EXCEPTION" in x["message"].upper()]
        warnings = [x for x in selected if "WARNING" in x["message"].upper()]
        return json.dumps({"source":"AWS CloudWatch","matching_events":len(selected),
                           "error_count":len(errors),"warning_count":len(warnings),
                           "error_events":errors[:30],"warning_events":warnings[:30]}, default=str)
    except Exception as exc:
        return json.dumps({"error":str(exc)})
