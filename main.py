# main.py

import hashlib
import json
import re
from datetime import datetime

from calendar_builder import (
    create_calendar,
    save_calendar,
)
from config import (
    HISTORY_FILE,
    MARKDOWN_FILE,
    NEW_MARKDOWN_FILE,
)
from md_builder import generate_markdown
from scraper import collect_events

# ============================================================
# History
# ============================================================


def event_hash(event):
    key = (
        f"{event['source']}|"
        f"{event['title'].strip().lower()}|"
        f"{event['organization']}|"
        f"{event['deadline']}"
    )

    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def load_history():

    if not HISTORY_FILE.exists():
        return {
            "version": 1,
            "events": {},
        }

    with open(
        HISTORY_FILE,
        encoding="utf-8",
    ) as f:
        return json.load(f)


def save_history(history):

    with open(
        HISTORY_FILE,
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(
            history,
            f,
            ensure_ascii=False,
            indent=2,
        )


def find_new_events(events):

    history = load_history()

    known = history["events"]

    new_events = []

    now = datetime.now().isoformat()

    for event in events:
        h = event_hash(event)

        if h not in known:
            known[h] = {
                "title": event["title"],
                "deadline": event["deadline"],
                "first_seen": now,
            }

            new_events.append(event)

    save_history(history)

    return new_events


# ============================================================
# Deduplication
# ============================================================


def normalize_title(title):

    title = title.lower()

    title = re.sub(
        r"[^a-zåäö0-9 ]",
        "",
        title,
    )

    title = re.sub(
        r"\s+",
        " ",
        title,
    )

    return title.strip()


def deduplicate(events):

    unique = []
    seen = set()

    for event in events:
        deadline = event["deadline"][:10] if event["deadline"] else ""

        key = (
            normalize_title(event["title"]),
            deadline,
        )

        if key in seen:
            print(f"SKIP DUPLICATE: {event['title']}")

            continue

        seen.add(key)

        unique.append(event)

    return unique


def main():
    events = collect_events()
    print(f"Hittade {len(events)} annonser")

    events = deduplicate(events)

    print(f"{len(events)} annonser efter deduplicering")

    new_events = find_new_events(events)

    print(f"{len(new_events)} nya annonser")

    generate_markdown(
        events,
        MARKDOWN_FILE,
    )

    # cal = create_calendar(events)
    # save_calendar(cal)
    from calendar_builder import save_all_calendars

    save_all_calendars(events)

    generate_markdown(
        new_events,
        NEW_MARKDOWN_FILE,
    )

    print("Markdown-filer skapade.")


if __name__ == "__main__":
    main()
