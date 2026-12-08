# # calendar_builder.py

import hashlib
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from config import (
    ALARM_DAYS,
    ICS_FILE,
)
from icalendar import (
    Alarm,
    Calendar,
    Event,
)


def create_alarm(days_before, message):
    """
    Create a display alarm that triggers
    a given number of days before the event.
    """

    alarm = Alarm()

    alarm.add(
        "action",
        "DISPLAY",
    )

    alarm.add(
        "description",
        message,
    )

    alarm.add(
        "trigger",
        timedelta(days=-days_before),
    )

    return alarm


def create_calendar(events, with_alarms=True):
    """
    Build an iCalendar object from a list of events.

    Parameters
    ----------
    events : list
        Event dictionaries.

    with_alarms : bool
        If True, attach reminders.
        If False, generate a clean calendar.
    """

    cal = Calendar()

    cal.add(
        "prodid",
        "-//KonstAnnonser//",
    )

    cal.add(
        "version",
        "2.0",
    )

    for event_data in events:
        deadline = event_data.get("deadline")

        if not deadline:
            continue

        try:
            dt = datetime.fromisoformat(
                deadline.replace(
                    "Z",
                    "+00:00",
                )
            )

        except ValueError:
            print(f"Kunde inte tolka deadline: {deadline}")
            continue

        dt = dt.astimezone(ZoneInfo("Europe/Stockholm"))

        event = Event()

        # Create a stable UID based on title + deadline
        uid = hashlib.sha256(
            (event_data["title"] + deadline).encode("utf-8")
        ).hexdigest()

        event.add(
            "uid",
            uid,
        )

        event.add(
            "summary",
            f"Deadline: {event_data['title']}",
        )

        description = [
            f"Källa: {event_data['source']}",
            f"Organisation: {event_data['organization']}",
            "",
            event_data.get(
                "description",
                "",
            ),
            "",
        ]

        if event_data.get("application_url"):
            description.append(f"Ansökan: {event_data['application_url']}")

        if event_data.get("pdf_url"):
            description.append(f"PDF: {event_data['pdf_url']}")

        event.add(
            "description",
            "\n".join(description),
        )

        if event_data.get("application_url"):
            event.add(
                "url",
                event_data["application_url"],
            )

        event.add(
            "dtstart",
            dt,
        )

        event.add(
            "dtend",
            dt + timedelta(minutes=30),
        )

        # Optional alarms
        if with_alarms:
            for days in ALARM_DAYS:
                if days == 1:
                    text = f"Deadline imorgon: {event_data['title']}"

                elif days == 7:
                    text = f"7 dagar kvar: {event_data['title']}"

                elif days == 14:
                    text = f"Två veckor kvar: {event_data['title']}"

                else:
                    text = f"{days} dagar kvar: {event_data['title']}"

                event.add_component(
                    create_alarm(
                        days,
                        text,
                    )
                )

        # Add the event ONCE after alarms have been attached
        cal.add_component(event)

    # Return after processing ALL events
    return cal


def save_calendar(cal, filename):
    """
    Save an iCalendar file.
    """

    with open(filename, "wb") as f:
        f.write(cal.to_ical())


def save_all_calendars(events):
    """
    Generate both calendar variants:
    - with alarms
    - without alarms
    """

    calendar_with_alarms = create_calendar(
        events,
        with_alarms=True,
    )

    calendar_without_alarms = create_calendar(
        events,
        with_alarms=False,
    )

    save_calendar(
        calendar_with_alarms,
        ICS_FILE,
    )

    save_calendar(
        calendar_without_alarms,
        "konstutlysningar_no_alarms.ics",
    )

    print(f"ICS files saved ({len(events)} events)")
