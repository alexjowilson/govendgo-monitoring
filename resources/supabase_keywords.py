import os
import requests
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from resources.variables import (
    SUPABASE_URL,
    SUPABASE_KEY,
    TRUCK_ID,
    OPERATING_TZ,
    OPERATING_START_HOUR,
    OPERATING_END_HOUR,
    OPENING_GRACE_MINUTES,
)


class SkipCheck(Exception):
    """Raised to mark a Robot test as SKIP instead of FAIL."""

    ROBOT_SKIP_EXECUTION = True


def _operating_status(now_utc=None):
    """Return (is_open, in_grace, local_now) based on truck operating hours."""
    now_utc = now_utc or datetime.now(timezone.utc)
    local_now = now_utc.astimezone(ZoneInfo(OPERATING_TZ))
    is_open = OPERATING_START_HOUR <= local_now.hour < OPERATING_END_HOUR
    minutes_since_open = (
        (local_now.hour - OPERATING_START_HOUR) * 60 + local_now.minute
    )
    in_grace = is_open and minutes_since_open < OPENING_GRACE_MINUTES
    return is_open, in_grace, local_now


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


def gps_ping_should_be_recent(threshold_minutes: int = 15):
    """Fail if the latest GPS ping is older than threshold_minutes.

    Outside operating hours (or during the opening grace window) the check
    is skipped — the tracker is expected to be powered off overnight.
    """
    is_open, in_grace, local_now = _operating_status()

    ping = get_latest_gps_ping()
    recorded_at_str = ping.get("recorded_at")
    if not recorded_at_str:
        raise AssertionError(
            "GPS record missing recorded_at field"
        )

    created_at = datetime.fromisoformat(recorded_at_str.replace("Z", "+00:00"))
    age = datetime.now(timezone.utc) - created_at
    age_minutes = int(age.total_seconds() / 60)
    threshold = timedelta(minutes=int(threshold_minutes))

    if not is_open:
        raise SkipCheck(
            f"Outside operating hours ({OPERATING_START_HOUR}:00–"
            f"{OPERATING_END_HOUR}:00 {OPERATING_TZ}, now "
            f"{local_now.strftime('%H:%M')}) — staleness check skipped. "
            f"Last ping was {age_minutes}m ago."
        )

    if age > threshold:
        if in_grace:
            raise SkipCheck(
                f"Within {OPENING_GRACE_MINUTES}m opening grace window — "
                f"tracker may still be powering up. Last ping was "
                f"{age_minutes}m ago."
            )
        raise AssertionError(
            f"GPS ping is stale: last ping was {age_minutes} minutes ago "
            f"(threshold: {threshold_minutes} minutes)"
        )
    return f"GPS ping OK — {age_minutes}m ago"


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
