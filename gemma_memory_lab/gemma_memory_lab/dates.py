"""Source wall times. Never use a date mentioned inside the utterance as its anchor."""
from datetime import datetime
from functools import lru_cache


@lru_cache(maxsize=None)
def wall_time(value):
    if not isinstance(value, str):
        raise ValueError("Missing source or question timestamp")
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        pass
    for pattern in ("%Y/%m/%d (%a) %H:%M", "%I:%M %p on %d %B, %Y",
                    "%d %B %Y", "%B-%d-%Y"):
        try:
            return datetime.strptime(value, pattern)
        except ValueError:
            continue
    raise ValueError("Unrecognized source or question timestamp")
