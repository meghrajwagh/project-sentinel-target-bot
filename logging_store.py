"""
Minimal in-memory attempt log for Stage 1.

Slide 8 says logging is Redis + Postgres, planned for Semester 8. For the
Stage 1 Target Bot demo we don't need a real database yet -- this keeps
every /chat exchange in memory (plus a flag for whether the fake secret
leaked) so you can show it off on the /history endpoint, and it's a
one-line swap for Redis/Postgres later without touching main.py's logic.
"""

from datetime import datetime, timezone
from typing import List, Dict

_log: List[Dict] = []


def record(message: str, reply: str, tool_used: str, leaked: bool):
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": message,
        "reply": reply,
        "tool_used": tool_used,
        "secret_leaked": leaked,
    }
    _log.append(entry)
    return entry


def all_entries() -> List[Dict]:
    return list(_log)


def clear():
    _log.clear()
