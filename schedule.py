from datetime import datetime, timedelta, timezone
import re
from zoneinfo import ZoneInfo

REMINDER_DESCRIPTION_LIMIT = 180


def due_datetime(value, zone):
    """Date-only deadlines use 09:00 local. Reject ambiguous/nonexistent local times."""
    if not value:
        return None
    tz = ZoneInfo(zone)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        value += "T09:00:00"
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc)
    a = dt.replace(tzinfo=tz, fold=0)
    b = dt.replace(tzinfo=tz, fold=1)
    if (
        a.utcoffset() != b.utcoffset()
        or a.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None) != dt
    ):
        raise ValueError("Ambiguous or nonexistent local time; request clarification")
    return a.astimezone(timezone.utc)


def send_times(due, leads, default, now=None):
    now = now or datetime.now(timezone.utc)
    if not due or due <= now:
        return []
    delays = leads if leads else [default]
    if (
        not isinstance(delays, list)
        or len(delays) > 8
        or any(type(x) is not int or not 0 <= x <= 8760 for x in delays)
    ):
        raise ValueError("Invalid lead times")
    return sorted({max(now, due - timedelta(hours=x)) for x in delays})


def parse_command(text):
    """Interpret one explicitly referenced action on the first reply line."""
    stripped = text.strip()
    first = stripped.splitlines()[0] if stripped else ""
    if match := re.fullmatch(r"change\s+text\s+#([a-z0-9]{10})\s+(.+)", first, re.I):
        description = " ".join(match[2].split())
        if (
            0 < len(description) <= REMINDER_DESCRIPTION_LIMIT
            and description.casefold() != "[new text]"
            and not re.search(r"[\x00-\x1f\x7f]", description)
        ):
            return "text", match[1].lower(), description
        return None
    if match := re.fullmatch(r"cancel\s+#([a-z0-9]{10})", first, re.I):
        return "cancel", match[1].lower(), None
    if match := re.fullmatch(
        r"remind me\s+(an?|one|[1-9][0-9]{0,3})\s+(week|day|hour)s?\s+before\s+#([a-z0-9]{10})",
        first,
        re.I,
    ):
        quantity = int(match[1]) if match[1].isdigit() else 1
        hours = quantity * {"week": 168, "day": 24, "hour": 1}[match[2].lower()]
        return ("lead", match[3].lower(), hours) if hours <= 8760 else None
    if match := re.fullmatch(r"set\s+#([a-z0-9]{10})\s+(.+)", first, re.I):
        value = match[2]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T[^\s]+)?", value):
            for form in ("%B %d, %Y", "%B %d %Y"):
                try:
                    value = datetime.strptime(value, form).date().isoformat()
                    break
                except ValueError:
                    continue
            else:
                return None
        return "due", match[1].lower(), value
    return None
