
import requests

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


def format_metric(value, decimals=3):
    if value is None:
        return "N/A"

    return f"{value:.{decimals}f}"


for group in data["stats"]:

    splits = group["splits"]

    if not splits:
        print("No game records available.")
        continue

    print("\n===== PLAYER GAME LOG REPORT =====")

    print(f"Player: {splits[0]['player']['fullName']}")
    print(f"Season: {SEASON}")
    print(f"Total Game Records: {len(splits)}")

    print("\n--- Individual Game Statistics ---")

    for split in splits:

        stats = split["stat"]

        game_id = split["game"]["gamePk"]
        date = split["date"]

        opponent = split["opponent"]["name"]

        location = "Home" if split["isHome"] else "Away"
        result = "W" if split["isWin"] else "L"

        at_bats = stats["atBats"]
        hits = stats["hits"]
        home_runs = stats["homeRuns"]
        walks = stats["baseOnBalls"]
        strikeouts = stats["strikeOuts"]
        plate_appearances = stats["plateAppearances"]

        total_bases = stats["totalBases"]
        hit_by_pitch = stats["hitByPitch"]
        sacrifice_flies = stats["sacFlies"]

        # Calculate individual game metrics
        avg = hits / at_bats if at_bats else None

        obp_denominator = (
            at_bats + walks + hit_by_pitch + sacrifice_flies
        )

        obp = (
            (hits + walks + hit_by_pitch) / obp_denominator
            if obp_denominator else None
        )

        slg = total_bases / at_bats if at_bats else None

        ops = (
            obp + slg
            if obp is not None and slg is not None
            else None
        )

        print(f"\nGame ID: {game_id}")
        print(f"Date: {date}")
        print(f"Opponent: {opponent}")
        print(f"Location: {location}")
        print(f"Result: {result}")

        print(f"PA: {plate_appearances}")
        print(f"AB: {at_bats}")
        print(f"H: {hits}")
        print(f"HR: {home_runs}")
        print(f"BB: {walks}")
        print(f"SO: {strikeouts}")

        print(f"Game AVG: {format_metric(avg)}")
        print(f"Game OBP: {format_metric(obp)}")
        print(f"Game SLG: {format_metric(slg)}")
        print(f"Game OPS: {format_metric(ops)}")
