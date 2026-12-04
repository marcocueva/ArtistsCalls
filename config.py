# config.py
import re
from pathlib import Path

# ============================================================
# Paths
# ============================================================

HISTORY_FILE = Path("known_events.json")
ICS_FILE = "konst_utlysningar.ics"
MARKDOWN_FILE = "README.md"
NEW_MARKDOWN_FILE = "nya_utlysningar.md"

# ============================================================
# Alarms
# ============================================================

ALARM_DAYS = [
    14,  # två veckor före deadline
    7,  # en vecka före deadline
    1,  # dagen före deadline
]

SOURCES = [
    {
        "name": "konstpool",
        "type": "json_api",
        "url": (
            "https://konstpool.se/api/public/calls/available"
            "?culturalFields=Bild/form"
            "&sort=deadline"
            "&limit=100"
            "&skip=0"
        ),
    },
    {
        "name": "stockholm_konst",
        "type": "html",
        "url": "https://www.stockholmkonst.se/utlysningar",
    },
]


SKIP_TYPES = {
    "Utbildning / Seminarium / Konferens",
    "Ateljé / Studio",
    "Residens",
    "Utställning / Publikation",
    "Visning / Performance",
    "Utbudsdag / Portfolievisning",
    "Workshop",
    "Audition",
    "Anställning / Uppdrag",
    "Frivillig förhandsinsyn",
    "Efterannons",
}

EVENT_TEMPLATE = {
    "source": "",
    "id": "",
    "title": "",
    "organization": "",
    "description": "",
    "deadline": "",
    "deadline_human": "",
    "application_url": "",
    "pdf_url": "",
    "budget": None,
    "skissuppdrag": None,
    "metadata": {},
}


MONTHS = {
    1: "januari",
    2: "februari",
    3: "mars",
    4: "april",
    5: "maj",
    6: "juni",
    7: "juli",
    8: "augusti",
    9: "september",
    10: "oktober",
    11: "november",
    12: "december",
}

budget_pattern = re.compile(
    r"budget\s*:?\s*([\d\s]+)\s*(?:sek|kr)\b",
    re.IGNORECASE,
)

skiss_pattern = re.compile(
    r"skissuppdrag\s*:?\s*(?:\s*(\d+)\s*x\s*)?\s*([\d\s]+)\s*(?:sek|kr)\b",
    re.IGNORECASE,
)
