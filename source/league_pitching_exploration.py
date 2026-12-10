
import requests
import json

BASE_URL = "https://statsapi.mlb.com/api/v1"

SEASON = 2026

url = f"{BASE_URL}/stats"

params = {
    "stats": "season",
    "group": "pitching",
    "season": SEASON,
    "sportIds": 1,
    "gameType": "R",
    "playerPool": "ALL",
    "limit": 1000,
    "offset": 0
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

data = response.json()

for group in data["stats"]:

    splits = group["splits"]

    print(f"Total Records Returned: {len(splits)}")
    print(
        f"Total Available Records: "
        f"{group.get('totalSplits', 'N/A')}"
    )

    unique_players = {
        split["player"]["id"]
        for split in splits
    }

    print(f"Unique Players: {len(unique_players)}")

    for split in splits[:3]:
        print(json.dumps(split, indent=4))
