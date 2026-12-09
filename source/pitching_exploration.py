
import requests
import json

BASE_URL = "https://statsapi.mlb.com/api/v1"

PLAYER_ID = 808967
SEASON = 2026

url = f"{BASE_URL}/people/{PLAYER_ID}/stats"

params = {
    "stats": "season",
    "group": "pitching",
    "season": SEASON,
    "sportIds": 1,
    "gameType": "R"
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

data = response.json()

print(json.dumps(data, indent=4))
