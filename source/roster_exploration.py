
import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"

TEAM_ID = 119
SEASON = 2026

url = f"{BASE_URL}/teams/{TEAM_ID}/roster"

params = {
    "season": SEASON
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

data = response.json()

roster = data["roster"]

for player in roster:
    player_id = player["person"]["id"]
    name = player["person"]["fullName"]
    position = player["position"]["abbreviation"]
    jersey = player.get("jerseyNumber") or "N/A"
    status = player["status"]["description"]

    print(player_id, name, position, jersey, status)

print(f"\nTotal players: {len(roster)}")
