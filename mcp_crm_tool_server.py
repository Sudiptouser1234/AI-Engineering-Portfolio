from datetime import datetime, timezone
from typing import Any, Callable

CRM_DB: dict[str, dict[str, Any]] = {
    "lead_001": {"name": "Aarav Mehta", "company": "Apex Auto Care", "stage": "qualified", "notes": []},
    "lead_002": {"name": "Maya Nair", "company": "Aura Wellness Spa", "stage": "new", "notes": []},
}


def search_lead(company_name: str) -> dict[str, Any]:
    if not isinstance(company_name, str) or len(company_name.strip()) < 2:
        raise ValueError("company_name must be a string with at least 2 characters.")
    query = company_name.strip().lower()
    for lead_id, data in CRM_DB.items():
        if query in data["company"].lower():
            return {"lead_id": lead_id, **data}
    return {"message": "No matching lead found."}


def log_call_note(lead_id: str, note: str) -> dict[str, Any]:
    if lead_id not in CRM_DB:
        raise ValueError(f"Lead ID '{lead_id}' not found.")
    if not isinstance(note, str) or len(note.strip()) < 5:
        raise ValueError("note must be a string with at least 5 characters.")

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "note": note.strip(),
    }
    CRM_DB[lead_id]["notes"].append(entry)
    return {"status": "logged", "lead_id": lead_id, "entry": entry}


TOOL_REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {
    "search_lead": search_lead,
    "log_call_note": log_call_note,
}


def dispatch_tool(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Safely routes and executes an AI agent tool call."""
    if tool_name not in TOOL_REGISTRY:
        return {"ok": False, "error": f"Unknown tool: {tool_name}"}
    try:
        result = TOOL_REGISTRY[tool_name](**arguments)
        return {"ok": True, "tool": tool_name, "result": result}
    except Exception as exc:
        return {"ok": False, "tool": tool_name, "error": str(exc)}


if __name__ == "__main__":
    print(dispatch_tool("search_lead", {"company_name": "Apex"}))
    print(dispatch_tool("log_call_note", {"lead_id": "lead_001", "note": "Discovery call confirmed for Friday."}))
    print(dispatch_tool("log_call_note", {"lead_id": "lead_999", "note": "Should return safe error."}))
