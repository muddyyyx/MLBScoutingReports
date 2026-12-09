
import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"

PLAYER_ID = 669257
SEASON = 2026

url = f"{BASE_URL}/people/{PLAYER_ID}/stats"

params = {
    "stats": "season",
    "group": "fielding",
    "season": SEASON,
    "sportIds": 1,
    "gameType": "R"
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

data = response.json()


# Convert baseball innings notation to outs
def innings_to_outs(value):
    whole, fraction = str(value).split(".")

    if fraction not in ("0", "1", "2"):
        raise ValueError("Invalid innings notation")

    return int(whole) * 3 + int(fraction)


# Format calculated metrics
def format_metric(value, decimals=2, suffix=""):
    if value is None:
        return "N/A"

    return f"{value:.{decimals}f}{suffix}"


for group in data["stats"]:
    for split in group["splits"]:

        stats = split["stat"]

        # Player information
        player_id = split["player"]["id"]
        name = split["player"]["fullName"]
        team = split["team"]["name"]
        season = split["season"]

        position = split["position"]["abbreviation"]

        # Traditional fielding statistics
        games = stats["gamesPlayed"]
        games_started = stats["gamesStarted"]

        putouts = stats["putOuts"]
        assists = stats["assists"]
        errors = stats["errors"]
        chances = stats["chances"]

        double_plays = stats["doublePlays"]

        # Convert defensive innings
        outs = innings_to_outs(stats["innings"])
        innings = outs / 3

        # Calculate defensive metrics
        fielding_percentage = (
            (putouts + assists) / chances
            if chances else None
        )

        error_rate = (
            errors / chances * 100
            if chances else None
        )

        range_factor_game = (
            (putouts + assists) / games
            if games and innings else None
        )

        range_factor_nine = (
            (putouts + assists) * 9 / innings
            if innings else None
        )

        print("\n===== PLAYER FIELDING REPORT =====")

        print(f"Player ID: {player_id}")
        print(f"Player: {name}")
        print(f"Team: {team}")
        print(f"Season: {season}")
        print(f"Position: {position}")

        print("\n--- Traditional Statistics ---")

        print(f"Games: {games}")
        print(f"Games Started: {games_started}")
        print(f"Innings: {stats['innings']}")
        print(f"Putouts: {putouts}")
        print(f"Assists: {assists}")
        print(f"Errors: {errors}")
        print(f"Chances: {chances}")
        print(f"Double Plays: {double_plays}")

        print("\n--- Calculated Metrics ---")

        print(
            f"Fielding Percentage: "
            f"{format_metric(fielding_percentage, 3)}"
        )

        print(
            f"Error Rate: "
            f"{format_metric(error_rate, 2, '%')}"
        )

        print(
            f"Range Factor Per Game: "
            f"{format_metric(range_factor_game)}"
        )

        print(
            f"Range Factor Per 9 Innings: "
            f"{format_metric(range_factor_nine)}"
        )

        # Catcher-specific statistics
        if position == "C":

            caught_stealing = stats.get("caughtStealing")
            stolen_bases = stats.get("stolenBases")
            passed_balls = stats.get("passedBall")
            catcher_era = stats.get("catcherERA")

            attempts = (
                caught_stealing + stolen_bases
                if caught_stealing is not None
                and stolen_bases is not None
                else None
            )

            caught_stealing_rate = (
                caught_stealing / attempts * 100
                if attempts else None
            )

            passed_balls_nine = (
                passed_balls * 9 / innings
                if innings and passed_balls is not None
                else None
            )

            print("\n--- Catcher Statistics ---")

            print(f"Caught Stealing: {caught_stealing}")
            print(f"Stolen Bases Allowed: {stolen_bases}")
            print(f"Passed Balls: {passed_balls}")
            print(f"Catcher ERA: {catcher_era}")

            print(
                f"Caught Stealing Rate: "
                f"{format_metric(caught_stealing_rate, 2, '%')}"
            )

            print(
                f"Passed Balls Per 9 Innings: "
                f"{format_metric(passed_balls_nine)}"
            )
