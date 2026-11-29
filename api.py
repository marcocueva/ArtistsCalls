import requests

from config import API_URL


def fetch_calls():
    response = requests.get(API_URL)

    response.raise_for_status()

    return response.json()
