# calendar_builder.py

import hashlib
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from icalendar import (
    Alarm,
    Calendar,
    Event,
)

from config import (
    ALARM_DAYS,
    ICS_FILE,
)


def create_alarm(days_before, message):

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


def create_calendar(events):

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

            # DETTA SAKNAS
            cal.add_component(event)
        return cal


def save_calendar(
    cal,
    filename="konstutlysningar.ics",
):

    with open(
        ICS_FILE,
        "wb",
    ) as f:
        f.write(cal.to_ical())
