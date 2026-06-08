import re
from datetime import datetime
from typing import Optional, Tuple


def parse_expiry(raw_expiry: Optional[str]) -> Tuple[Optional[int], Optional[int]]:
    """Normalize a raw card expiry string into (month, year)."""
    if not raw_expiry:
        return None, None

    candidate = raw_expiry.strip()
    match = re.search(r"(\d{1,2})\s*/\s*(\d{2,4})", candidate)
    if match:
        month = int(match.group(1))
        year = int(match.group(2))
        if 1 <= month <= 12:
            if year < 100:
                year += 2000
            return month, year

    candidate = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", candidate, flags=re.IGNORECASE)
    candidate = candidate.replace("-", " /").replace(",", "").replace(".", "")

    parse_formats = [
        "%m/%Y",
        "%m/%y",
        "%B %Y",
        "%b %Y",
        "%d %B %Y",
        "%d %b %Y",
        "%B %d %Y",
        "%b %d %Y",
    ]

    for fmt in parse_formats:
        try:
            dt = datetime.strptime(candidate, fmt)
            return dt.month, dt.year
        except ValueError:
            continue

    return None, None
