import os
import requests
from datetime import datetime, timezone, timedelta
from resources.variables import SUPABASE_URL, SUPABASE_KEY, TRUCK_ID


def _validate_supabase_config():
    if not SUPABASE_URL:
        raise RuntimeError(
            "SUPABASE_URL must be set as an environment variable before running tests."
        )
    if not SUPABASE_KEY:
        raise RuntimeError(
            "SUPABASE_KEY must be set as an environment variable before running tests."
        )


def _headers():
    _validate_supabase_config()
    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
    }


def get_latest_gps_ping():
    """Fetch the most recent GPS entry for the truck."""
    url = (
        f"{SUPABASE_URL}/rest/v1/truck_locations"
        f"?truck_id=eq.{TRUCK_ID}&order=recorded_at.desc&limit=1"
    )
    response = requests.get(url, headers=_headers())
    response.raise_for_status()
    data = response.json()
    if not data:
        raise AssertionError("No GPS records found in truck_locations")
    return data[0]


def gps_ping_should_be_recent(threshold_minutes: int = 10):
    """Fail if the latest GPS ping is older than threshold_minutes."""
    ping = get_latest_gps_ping()
    recorded_at_str = ping.get("recorded_at")
    if not recorded_at_str:
        raise AssertionError(
            "GPS record missing recorded_at field"
        )

    created_at = datetime.fromisoformat(recorded_at_str.replace("Z", "+00:00"))
    age = datetime.now(timezone.utc) - created_at
    threshold = timedelta(minutes=int(threshold_minutes))

    if age > threshold:
        raise AssertionError(
            f"GPS ping is stale: last ping was {int(age.total_seconds() / 60)} minutes ago "
            f"(threshold: {threshold_minutes} minutes)"
        )
    return f"GPS ping OK — {int(age.total_seconds() / 60)}m ago"


def get_menu_items():
    """Fetch all available menu items for the truck."""
    url = (
        f"{SUPABASE_URL}/rest/v1/menu_items"
        f"?truck_id=eq.{TRUCK_ID}&available=eq.true&order=sort_order"
    )
    response = requests.get(url, headers=_headers())
    response.raise_for_status()
    return response.json()


def menu_should_have_minimum_items(min_count: int = 3):
    """Fail if fewer than min_count items are available."""
    items = get_menu_items()
    if len(items) < int(min_count):
        raise AssertionError(
            f"Only {len(items)} menu item(s) available — expected at least {min_count}"
        )
    return f"Menu OK — {len(items)} items available"


def menu_items_should_have_valid_prices(min_price: float = 0.01):
    """Fail if any item has a price at or below min_price (catches test data)."""
    items = get_menu_items()
    bad = [i for i in items if i.get("price", 0) <= float(min_price)]
    if bad:
        names = [i.get("name", "unknown") for i in bad]
        raise AssertionError(f"Menu items with suspicious prices found: {names}")
    return f"All {len(items)} item prices look valid"


def write_test_result(test_name: str, status: str, duration_ms: int, message: str = ""):
    """Write a test result row to the test_runs table in Supabase."""
    url = f"{SUPABASE_URL}/rest/v1/test_runs"
    payload = {
        "test_name": test_name,
        "status": status,
        "duration_ms": int(duration_ms),
        "message": message,
    }
    response = requests.post(url, headers=_headers(), json=payload)
    response.raise_for_status()
