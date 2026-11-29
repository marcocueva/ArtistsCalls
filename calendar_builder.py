from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from icalendar import (
    Alarm,
    Calendar,
    Event,
)


def create_calendar(events):

    cal = Calendar()

    cal.add("prodid", "-//Konstpool deadlines//")

    cal.add("version", "2.0")

    for event_data in events:
        deadline = datetime.fromisoformat(event_data["deadline"].replace("Z", "+00:00"))

        deadline = deadline.astimezone(ZoneInfo("Europe/Stockholm"))

        event = Event()

        event.add("summary", f"Deadline: {event_data['title']}")

        event.add(
            "description",
            (
                f"Organisation: "
                f"{event_data['organization']}\n"
                f"Ansök här: "
                f"{event_data['url']}"
            ),
        )

        event.add(
            "url",
            event_data["url"],
        )

        event.add(
            "dtstart",
            deadline,
        )

        event.add(
            "dtend",
            deadline + timedelta(minutes=30),
        )

        alarm_7 = Alarm()
        alarm_7.add("action", "DISPLAY")
        alarm_7.add("description", f"7 dagar kvar: {event_data['title']}")
        alarm_7.add("trigger", timedelta(days=-7))

        event.add_component(alarm_7)

        alarm_1 = Alarm()
        alarm_1.add("action", "DISPLAY")
        alarm_1.add("description", f"Deadline imorgon: {event_data['title']}")
        alarm_1.add("trigger", timedelta(days=-1))

        event.add_component(alarm_1)

        cal.add_component(event)

    return cal


def save_calendar(cal):

    with open(
        "konstpool_deadlines.ics",
        "wb",
    ) as f:
        f.write(cal.to_ical())
