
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


for group in data["stats"]:
    for split in group["splits"]:

        stats = split["stat"]

        # Player information
        player_id = split["player"]["id"]
        name = split["player"]["fullName"]
        team = split["team"]["name"]
        season = split["season"]

        # Traditional statistics
        games = stats["gamesPlayed"]
        games_started = stats["gamesStarted"]

        wins = stats["wins"]
        losses = stats["losses"]

        strikeouts = stats["strikeOuts"]
        walks = stats["baseOnBalls"]

        hits = stats["hits"]
        home_runs = stats["homeRuns"]
        earned_runs = stats["earnedRuns"]

        batters_faced = stats["battersFaced"]
        total_pitches = stats["numberOfPitches"]
        strikes = stats["strikes"]

        # Convert outs to actual innings
        outs = stats["outs"]
        innings = outs / 3

        # Calculate pitching metrics
        era = earned_runs * 9 / innings if innings else None
        whip = (hits + walks) / innings if innings else None

        k9 = strikeouts * 9 / innings if innings else None
        bb9 = walks * 9 / innings if innings else None
        h9 = hits * 9 / innings if innings else None
        hr9 = home_runs * 9 / innings if innings else None

        k_rate = (
            strikeouts / batters_faced * 100
            if batters_faced else None
        )

        bb_rate = (
            walks / batters_faced * 100
            if batters_faced else None
        )

        k_bb_rate = (
            (strikeouts - walks) / batters_faced * 100
            if batters_faced else None
        )

        k_bb_ratio = strikeouts / walks if walks else None

        strike_percentage = (
            strikes / total_pitches * 100
            if total_pitches else None
        )

        pitches_per_inning = (
            total_pitches / innings if innings else None
        )

        def format_metric(value, suffix=""):
            if value is None:
                return "N/A"
            return f"{value:.2f}{suffix}"

        print("\n===== PLAYER PITCHING REPORT =====")

        print(f"Player ID: {player_id}")
        print(f"Player: {name}")
        print(f"Team: {team}")
        print(f"Season: {season}")

        print("\n--- Traditional Statistics ---")

        print(f"Games: {games}")
        print(f"Games Started: {games_started}")
        print(f"Innings Pitched: {stats['inningsPitched']}")
        print(f"Wins: {wins}")
        print(f"Losses: {losses}")
        print(f"Strikeouts: {strikeouts}")
        print(f"Walks: {walks}")
        print(f"Hits Allowed: {hits}")
        print(f"Home Runs Allowed: {home_runs}")
        print(f"Earned Runs: {earned_runs}")
        print(f"ERA: {format_metric(era)}")
        print(f"WHIP: {format_metric(whip)}")

        print("\n--- Calculated Metrics ---")

        print(f"K/9: {format_metric(k9)}")
        print(f"BB/9: {format_metric(bb9)}")
        print(f"H/9: {format_metric(h9)}")
        print(f"HR/9: {format_metric(hr9)}")
        print(f"K%: {format_metric(k_rate, '%')}")
        print(f"BB%: {format_metric(bb_rate, '%')}")
        print(f"K-BB%: {format_metric(k_bb_rate, '%')}")
        print(f"K/BB: {format_metric(k_bb_ratio)}")

        print(
            f"Strike Percentage: "
            f"{format_metric(strike_percentage, '%')}"
        )

        print(
            f"Pitches Per Inning: "
            f"{format_metric(pitches_per_inning)}"
        )
