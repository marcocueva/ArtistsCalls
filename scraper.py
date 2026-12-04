# scraper.py

from copy import deepcopy
from datetime import datetime
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from api import fetch_all_sources
from config import (
    EVENT_TEMPLATE,
    MONTHS,
    SKIP_TYPES,
    budget_pattern,
    skiss_pattern,
)


def format_deadline(deadline):
    """Convert ISO timestamp to Swedish human-readable format."""

    dt = datetime.fromisoformat(deadline.replace("Z", "+00:00")).astimezone(
        ZoneInfo("Europe/Stockholm")
    )

    days_left = (dt.date() - datetime.now(ZoneInfo("Europe/Stockholm")).date()).days

    return (
        f"{dt.day} "
        f"{MONTHS[dt.month]} "
        f"{dt.year} kl. "
        f"{dt:%H:%M} "
        f"(svensk tid), "
        f"{days_left} dagar kvar"
    )


def get_application_url(call):
    """Return application URL, falling back to call page."""

    url = call.get("url")

    if url:
        return url

    if call.get("call"):
        return f"https://konstpool.se/sv/calls/view/{call['call']['_id']}"

    return f"https://konstpool.se/sv/calls/view/{call['_id']}"


def extract_budget(description):
    """Extract budget from free-text description."""
    if not description:
        return None

    match = budget_pattern.search(description)

    if not match:
        return None

    return int(match.group(1).replace(" ", ""))


def extract_skissuppdrag(description):
    """Extract sketch assignments and fee."""
    if not description:
        return None

    match = skiss_pattern.search(description)

    if not match:
        return None

    count = int(match.group(1)) if match.group(1) else 1

    fee = int(match.group(2).replace(" ", ""))

    return count, fee


def parse_konstpool(data):
    events = []

    for call in data:
        call_type = call.get("callType")

        if not call_type:
            continue

        if call_type.get("name") in SKIP_TYPES:
            continue

        deadline = call.get("applicationDeadline")

        if not deadline:
            continue

        description = call.get("description", "")

        proposal_fee = call.get("proposalFee")
        execution_fee = call.get("executionFee")

        # API-fält först, regex som fallback
        budget = execution_fee or extract_budget(description)

        if proposal_fee:
            skissuppdrag = (1, proposal_fee)
        else:
            skissuppdrag = extract_skissuppdrag(description)

        event = deepcopy(EVENT_TEMPLATE)

        event.update(
            {
                "source": "Konstpool",
                "id": call.get("_id"),
                "title": call.get("name", ""),
                "organization": (call.get("organization", {}).get("name", "")),
                "description": description,
                "deadline": deadline,
                "deadline_human": format_deadline(deadline),
                "application_url": get_application_url(call),
                "pdf_url": "",
                "budget": budget,
                "skissuppdrag": skissuppdrag,
                "call_type": call_type.get("name"),
            }
        )

        events.append(event)

    return events


# def parse_konstpool(data):
#
#    events = []
#
#    for call in data:
#        call_type = call.get("callType")
#
#        if not call_type:
#            continue
#
#        if call_type.get("name") in SKIP_TYPES:
#            continue
#
#        deadline = call.get("applicationDeadline")
#
#        if not deadline:
#            continue
#
#        description = call.get(
#            "description",
#            "",
#        )
#
#        event = deepcopy(EVENT_TEMPLATE)
#
#        event.update(
#            {
#                "source": "Konstpool",
#                "id": call.get("_id"),
#                "title": call.get("name", ""),
#                "organization": (call.get("organization", {}).get("name", "")),
#                "description": description,
#                "deadline": deadline,
#                "deadline_human": format_deadline(deadline),
#                "application_url": get_application_url(call),
#                "pdf_url": "",
#                "budget": extract_budget(description),
#                "skissuppdrag": (extract_skissuppdrag(description)),
#                "call_type": call_type.get("name"),
#            }
#        )
#
#        events.append(event)
#
#    return events


def parse_stockholm_konst(html):
    """
    Parse Stockholm Konst active announcements.
    """

    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    events = []

    title = ""
    application_url = ""
    pdf_url = ""
    deadline = ""
    description = ""
    call_type = ""

    for a in soup.find_all("a", href=True):
        href = a["href"]
        text = a.get_text(" ", strip=True)

        if "kommersannons.se" in href:
            # Titel-länk
            if not text.lower().startswith("ansök här"):
                title = text
                application_url = href

            # Deadline-länk
            elif "ansök här senast" in text.lower():
                application_url = href

                parts = text.split()

                if parts:
                    date_str = parts[-1]

                    # 270106 -> 2027-01-06
                    if len(date_str) == 6 and date_str.isdigit():
                        deadline = f"20{date_str[:2]}-{date_str[2:4]}-{date_str[4:6]}"

        elif "wp.stockholmkonst.se" in href and href.lower().endswith(".pdf"):
            pdf_url = href

    if title:
        event = deepcopy(EVENT_TEMPLATE)

        event.update(
            {
                "source": "Stockholm Konst",
                "id": application_url,
                "title": title,
                "organization": "Stockholm Konst",
                "description": description,
                "deadline": deadline,
                "deadline_human": deadline,
                "application_url": application_url,
                "pdf_url": pdf_url,
                "budget": None,
                "skissuppdrag": None,
                "call_type": "Gestaltningsuppdrag",
            }
        )

        events.append(event)

    print(f"Stockholm Konst: {len(events)} annonser")

    return events


PARSERS = {
    "konstpool": parse_konstpool,
    "stockholm_konst": parse_stockholm_konst,
}


def collect_events():
    """
    Fetch all sources and run the
    appropriate parser for each one.
    """

    raw_sources = fetch_all_sources()

    all_events = []

    for source_name, data in raw_sources.items():
        parser = PARSERS.get(source_name)

        if parser is None:
            print(f"No parser found for {source_name}")
            continue

        try:
            events = parser(data)
            all_events.extend(events)

        except Exception as exc:
            print(f"Parser failed for {source_name}: {exc}")

    return all_events
