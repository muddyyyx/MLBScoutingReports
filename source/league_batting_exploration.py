
import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"

SEASON = 2026
TEAM_ID = 119
MIN_PA = 300

url = f"{BASE_URL}/stats"

params = {
    "stats": "season",
    "group": "hitting",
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


def safe_divide(numerator, denominator):
    if denominator == 0:
        return None

    return numerator / denominator


def format_metric(value, decimals=3):
    if value is None:
        return "N/A"

    return f"{value:.{decimals}f}"


def percentile(value, values, higher_is_better=True):
    if value is None or not values:
        return None

    if higher_is_better:
        worse = sum(v < value for v in values)
    else:
        worse = sum(v > value for v in values)

    equal = sum(v == value for v in values)

    return (worse + 0.5 * equal) / len(values) * 100


players = []

for group in data["stats"]:

    splits = group["splits"]

    print(f"Records Returned: {len(splits)}")
    print(f"Available Records: {group.get('totalSplits')}")

    if group.get("totalSplits", len(splits)) > len(splits):
        raise RuntimeError(
            "Incomplete results. Pagination is required."
        )

    for split in splits:

        stats = split["stat"]

        pa = stats["plateAppearances"]
        ab = stats["atBats"]

        hits = stats["hits"]
        walks = stats["baseOnBalls"]
        strikeouts = stats["strikeOuts"]
        home_runs = stats["homeRuns"]

        total_bases = stats["totalBases"]
        hbp = stats["hitByPitch"]
        sac_flies = stats["sacFlies"]

        obp_denominator = ab + walks + hbp + sac_flies

        avg = safe_divide(hits, ab)

        obp = safe_divide(
            hits + walks + hbp,
            obp_denominator
        )

        slg = safe_divide(total_bases, ab)

        ops = (
            obp + slg
            if obp is not None and slg is not None
            else None
        )

        iso = (
            slg - avg
            if slg is not None and avg is not None
            else None
        )

        k_rate = safe_divide(strikeouts * 100, pa)
        bb_rate = safe_divide(walks * 100, pa)

        player = {
            "player_id": split["player"]["id"],
            "name": split["player"]["fullName"],
            "team_id": split.get("team", {}).get("id"),
            "team": split.get("team", {}).get("name", "N/A"),
            "position": split.get(
                "position", {}
            ).get("abbreviation", "N/A"),
            "num_teams": split.get("numTeams"),
            "pa": pa,
            "ab": ab,
            "hits": hits,
            "walks": walks,
            "strikeouts": strikeouts,
            "home_runs": home_runs,
            "total_bases": total_bases,
            "hbp": hbp,
            "sac_flies": sac_flies,
            "avg": avg,
            "obp": obp,
            "slg": slg,
            "ops": ops,
            "iso": iso,
            "k_rate": k_rate,
            "bb_rate": bb_rate
        }

        players.append(player)


# Verify unique player records
unique_players = {
    p["player_id"] for p in players
}

if len(unique_players) != len(players):
    raise RuntimeError("Duplicate player records detected.")


# Filter eligible players
eligible_players = [
    p for p in players
    if p["pa"] >= MIN_PA
    and p["ops"] is not None
]

ranked_players = sorted(
    eligible_players,
    key=lambda p: p["ops"],
    reverse=True
)


# Calculate MLB aggregate statistics
total_pa = sum(p["pa"] for p in players)
total_ab = sum(p["ab"] for p in players)
total_hits = sum(p["hits"] for p in players)
total_walks = sum(p["walks"] for p in players)
total_strikeouts = sum(p["strikeouts"] for p in players)
total_bases = sum(p["total_bases"] for p in players)
total_hbp = sum(p["hbp"] for p in players)
total_sf = sum(p["sac_flies"] for p in players)

league_avg = safe_divide(total_hits, total_ab)

league_obp = safe_divide(
    total_hits + total_walks + total_hbp,
    total_ab + total_walks + total_hbp + total_sf
)

league_slg = safe_divide(total_bases, total_ab)

league_ops = (
    league_obp + league_slg
    if league_obp is not None and league_slg is not None
    else None
)

league_k_rate = safe_divide(
    total_strikeouts * 100,
    total_pa
)

league_bb_rate = safe_divide(
    total_walks * 100,
    total_pa
)


print("\n===== MLB BATTING REPORT =====")

print(f"Season: {SEASON}")
print(f"Total Players: {len(players)}")
print(f"Unique Players: {len(unique_players)}")
print(f"Minimum PA for Rankings: {MIN_PA}")
print(f"Eligible Players: {len(eligible_players)}")

print("\n--- MLB Aggregate Statistics ---")

print(f"AVG: {format_metric(league_avg)}")
print(f"OBP: {format_metric(league_obp)}")
print(f"SLG: {format_metric(league_slg)}")
print(f"OPS: {format_metric(league_ops)}")
print(f"K%: {format_metric(league_k_rate, 2)}%")
print(f"BB%: {format_metric(league_bb_rate, 2)}%")


# Top 10 MLB hitters
print("\n--- Top 10 MLB Hitters by OPS ---")

for rank, player in enumerate(ranked_players[:10], 1):

    print(
        f"{rank}. {player['name']} | "
        f"{player['team']} | "
        f"PA: {player['pa']} | "
        f"AVG: {player['avg']:.3f} | "
        f"OPS: {player['ops']:.3f}"
    )


# Dodgers player rankings
print("\n--- Dodgers Hitters by OPS ---")

for rank, player in enumerate(ranked_players, 1):

    if player["team_id"] == TEAM_ID:

        print(
            f"MLB Rank: {rank} | "
            f"{player['name']} | "
            f"PA: {player['pa']} | "
            f"OPS: {player['ops']:.3f}"
        )


# Freddie Freeman scouting comparison
freeman = next(
    (
        p for p in eligible_players
        if p["player_id"] == 518692
    ),
    None
)

if freeman:

    print("\n===== FREDDIE FREEMAN SCOUTING PROFILE =====")

    metrics = [
        ("AVG", "avg", True),
        ("OBP", "obp", True),
        ("SLG", "slg", True),
        ("OPS", "ops", True),
        ("ISO", "iso", True),
        ("K%", "k_rate", False),
        ("BB%", "bb_rate", True)
    ]

    for label, key, higher_is_better in metrics:

        values = [
            p[key] for p in eligible_players
            if p[key] is not None
        ]

        score = percentile(
            freeman[key],
            values,
            higher_is_better
        )

        print(
            f"{label}: "
            f"{format_metric(freeman[key])} | "
            f"Percentile: {format_metric(score, 1)}"
        )
