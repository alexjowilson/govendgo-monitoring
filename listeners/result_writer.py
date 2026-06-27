"""
result_writer.py — Robot Framework listener that writes test results to Supabase.

Usage:
    robot --listener listeners/result_writer.py tests/
"""

import time
import sys
import os

# Allow imports from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from resources.supabase_keywords import write_test_result

ROBOT_LISTENER_API_VERSION = 2


class result_writer:
    def __init__(self):
        self._start_times = {}

    def start_test(self, name, attrs):
        self._start_times[name] = time.time()

    def end_test(self, name, attrs):
        start = self._start_times.pop(name, time.time())
        duration_ms = int((time.time() - start) * 1000)
        status = getattr(attrs, "status", "UNKNOWN")
        message = getattr(attrs, "message", "")
        # Ensure test_name is a plain string for JSON serialization
        if hasattr(name, 'name'):
            test_name = str(name.name)
        else:
            test_name = str(name)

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
