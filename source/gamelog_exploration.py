
import requests
import json

BASE_URL = "https://statsapi.mlb.com/api/v1"

PLAYER_ID = 660271
SEASON = 2026

url = f"{BASE_URL}/people/{PLAYER_ID}/stats"

params = {
    "stats": "gameLog",
    "group": "hitting",
    "season": SEASON,
    "sportIds": 1,
    "gameType": "R"
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

data = response.json()

for group in data["stats"]:

    splits = group["splits"]

    print(f"Total Game Records: {len(splits)}")

    # Display the first three game records
    for split in splits[:3]:
        print(json.dumps(split, indent=4))
