# api.py

import requests

from config import SOURCES


def fetch_source(source):
    response = requests.get(source["url"], timeout=30)
    response.raise_for_status()

    if source["type"] == "json_api":
        return response.json()

    if source["type"] == "html":
        return response.text

    raise ValueError(f"Unknown source type: {source['type']}")


def fetch_all_sources():
    results = {}

    for source in SOURCES:
        try:
            results[source["name"]] = fetch_source(source)

        except Exception as e:
            print(f"Failed to fetch {source['name']}: {e}")

    return results
