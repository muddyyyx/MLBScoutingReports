
import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"


def get_data(endpoint, params=None):

    url = f"{BASE_URL}/{endpoint.lstrip('/')}"

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def get_teams(season):

    params = {
        "sportId": 1,
        "season": season
    }

    return get_data("teams", params)


def get_leagues(season):

    params = {
        "sportId": 1,
        "season": season
    }

    return get_data("leagues", params)


def get_divisions(season):

    params = {
        "sportId": 1,
        "season": season
    }

    return get_data("divisions", params)


def get_venue(venue_id):

    return get_data(f"venues/{venue_id}")
