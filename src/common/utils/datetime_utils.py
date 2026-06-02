from datetime import datetime, timezone


def unix_to_iso(timestamp: int) -> str:
    """
    Convert Unix timestamp to ISO8601 string
    """
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()
