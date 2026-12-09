
import requests
import json

BASE_URL = "https://statsapi.mlb.com/api/v1"

PLAYER_ID = 518692
SEASON = 2026

url = f"{BASE_URL}/people/{PLAYER_ID}/stats"

params = {
    "stats": "season",
    "group": "hitting",
    "season": SEASON,
    "sportIds": 1,
    "gameType": "R"
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

data = response.json()


for group in data["stats"]:
    for split in group["splits"]:

        stats = split["stat"]

        player_id = split["player"]["id"]
        name = split["player"]["fullName"]
        team = split["team"]["name"]
        season = split["season"]

        games = stats["gamesPlayed"]
        plate_appearances = stats["plateAppearances"]
        at_bats = stats["atBats"]

        hits = stats["hits"]
        home_runs = stats["homeRuns"]
        doubles = stats["doubles"]
        triples = stats["triples"]

        walks = stats["baseOnBalls"]
        strikeouts = stats["strikeOuts"]

        avg = float(stats["avg"])
        obp = float(stats["obp"])
        slg = float(stats["slg"])
        ops = float(stats["ops"])

        # Calculate advanced metrics
        strikeout_rate = (
            strikeouts / plate_appearances * 100
            if plate_appearances > 0 else None
        )

        walk_rate = (
            walks / plate_appearances * 100
            if plate_appearances > 0 else None
        )

        isolated_power = slg - avg

        extra_base_hits = doubles + triples + home_runs

        print("\n===== PLAYER BATTING REPORT =====")

        print(f"Player ID: {player_id}")
        print(f"Player: {name}")
        print(f"Team: {team}")
        print(f"Season: {season}")

        print("\n--- Traditional Statistics ---")

        print(f"Games: {games}")
        print(f"Plate Appearances: {plate_appearances}")
        print(f"At Bats: {at_bats}")
        print(f"Hits: {hits}")
        print(f"Home Runs: {home_runs}")
        print(f"AVG: {avg:.3f}")
        print(f"OBP: {obp:.3f}")
        print(f"SLG: {slg:.3f}")
        print(f"OPS: {ops:.3f}")

        print("\n--- Calculated Metrics ---")

        print(f"K%: {strikeout_rate:.2f}%" 
              if strikeout_rate is not None else "K%: N/A")

        print(f"BB%: {walk_rate:.2f}%" 
              if walk_rate is not None else "BB%: N/A")

        print(f"ISO: {isolated_power:.3f}")
        print(f"Extra Base Hits: {extra_base_hits}")

