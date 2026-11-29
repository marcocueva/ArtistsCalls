from datetime import datetime
from zoneinfo import ZoneInfo

from config import MONTHS


def format_deadline(deadline):

    dt = datetime.fromisoformat(deadline.replace("Z", "+00:00"))

    dt = dt.astimezone(ZoneInfo("Europe/Stockholm"))

    days_left = (dt.date() - datetime.now(ZoneInfo("Europe/Stockholm")).date()).days

    return (
        f"{dt.day} "
        f"{MONTHS[dt.month]} "
        f"{dt.year} "
        f"{dt:%H:%M} "
        f"(svensk tid), "
        f"{days_left} dagar kvar"
    )


def get_application_url(call):

    url = call.get("url")

    if url:
        return url

    nested_call = call.get("call")

    if nested_call:
        return f"https://konstpool.se/sv/calls/view/{nested_call['_id']}"

    return f"https://konstpool.se/sv/calls/view/{call['_id']}"
