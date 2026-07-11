import os
import requests
from resources.variables import SUPABASE_URL, SUPABASE_KEY


def _validate_supabase_config():
    if not SUPABASE_URL:
        raise RuntimeError("SUPABASE_URL must be set")
    if not SUPABASE_KEY:
        raise RuntimeError("SUPABASE_KEY must be set")


def _headers():
    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
    }


def write_monitoring_event(event_name: str, status: str, details=None):
    url = f"{SUPABASE_URL}/rest/v1/monitoring_events"
    payload = {
        "event_name": event_name,
        "status": status,
        "details": details or {},
    }
    response = requests.post(url, headers=_headers(), json=payload)
    response.raise_for_status()
    # PostgREST returns 201 with an empty body on insert (no
    # Prefer: return=representation header), so don't parse JSON.
    return f"Event '{event_name}' written ({response.status_code})"
