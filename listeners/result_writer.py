"""
result_writer.py — Robot Framework listener that writes test results to Supabase.

Usage:
    robot --listener listeners/result_writer.py tests/
"""

import sys
import os

# Allow imports from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from resources.supabase_keywords import write_test_result


class result_writer:
    # Listener API v3: end_test receives (data, result) model objects.
    ROBOT_LISTENER_API_VERSION = 3

    def end_test(self, data, result):
        test_name = str(data.name)
        status = getattr(result, "status", "UNKNOWN")
        message = getattr(result, "message", "") or ""
        duration_ms = int(getattr(result, "elapsedtime", 0))

        try:
            write_test_result(
                test_name=test_name,
                status=status,
                duration_ms=duration_ms,
                message=message,
            )
            print(f"[result_writer] Logged: {test_name} → {status} ({duration_ms}ms)")
        except Exception as e:
            print(f"[result_writer] WARNING: Failed to write result for '{test_name}': {e}")
