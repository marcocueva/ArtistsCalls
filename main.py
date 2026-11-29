from api import fetch_calls
from calendar_builder import (
    create_calendar,
    save_calendar,
)
from config import SKIP_TYPES
from formatters import (
    format_deadline,
    get_application_url,
)

calendar_events = []

calls = fetch_calls()

for call in calls:
    call_type = call.get("callType")

    if not call_type:
        continue

    if call_type["name"] in SKIP_TYPES:
        continue

    deadline = call.get("applicationDeadline")

    if not deadline:
        continue

    print(call["name"])
    print("Deadline:", format_deadline(deadline))

    calendar_events.append(
        {
            "title": call["name"],
            "organization": call["organization"]["name"],
            "deadline": deadline,
            "url": get_application_url(call),
        }
    )

print(f"Skapar kalender med {len(calendar_events)} event")

cal = create_calendar(calendar_events)

save_calendar(cal)
