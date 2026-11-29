import re

API_URL = (
    "https://konstpool.se/api/public/calls/available"
    "?culturalFields=Bild/form"
    "&sort=deadline"
    "&limit=100"
    "&skip=0"
)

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
