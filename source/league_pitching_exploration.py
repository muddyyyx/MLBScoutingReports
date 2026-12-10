
import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"

SEASON = 2026
TEAM_ID = 119
TARGET_PLAYER_ID = 808967

MIN_IP = {
    "SP": 100,
    "RP": 30,
    "HP": 50
}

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


# -----------------------------
# Utility functions
# -----------------------------

def safe_divide(numerator, denominator):
    if denominator == 0:
        return None

    return numerator / denominator


def format_metric(value, decimals=2):
    if value is None:
        return "N/A"

    return f"{value:.{decimals}f}"


def classify_pitcher(games, starts):
    if games == 0:
        return "N/A"

    start_rate = starts / games

    if start_rate >= 0.75:
        return "SP"

    if start_rate <= 0.25:
        return "RP"

    return "HP"


def percentile(value, values, higher_is_better=True):
    if value is None or not values:
        return None

    if higher_is_better:
        worse = sum(v < value for v in values)
    else:
        worse = sum(v > value for v in values)

    equal = sum(v == value for v in values)

    return (worse + 0.5 * equal) / len(values) * 100


# -----------------------------
# Extract pitching data
# -----------------------------

pitchers = []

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

        games = stats["gamesPitched"]
        starts = stats["gamesStarted"]

        outs = stats["outs"]
        innings = outs / 3

        hits = stats["hits"]
        walks = stats["baseOnBalls"]
        strikeouts = stats["strikeOuts"]
        home_runs = stats["homeRuns"]
        earned_runs = stats["earnedRuns"]

        batters_faced = stats["battersFaced"]
        pitches = stats["numberOfPitches"]
        strikes = stats["strikes"]

        role = classify_pitcher(games, starts)

        pitcher = {
            "player_id": split["player"]["id"],
            "name": split["player"]["fullName"],

            "team_id": split.get("team", {}).get("id"),

            "team": split.get(
                "team", {}
            ).get("name", "N/A"),

            "position": split.get(
                "position", {}
            ).get("abbreviation", "N/A"),

            "num_teams": split.get("numTeams"),

            "role": role,

            "games": games,
            "starts": starts,

            "outs": outs,
            "innings": innings,
            "innings_display": stats["inningsPitched"],

            "hits": hits,
            "walks": walks,
            "strikeouts": strikeouts,
            "home_runs": home_runs,
            "earned_runs": earned_runs,

            "batters_faced": batters_faced,
            "pitches": pitches,
            "strikes": strikes,

            "era": safe_divide(earned_runs * 9, innings),

            "whip": safe_divide(hits + walks, innings),

            "k9": safe_divide(strikeouts * 9, innings),

            "bb9": safe_divide(walks * 9, innings),

            "h9": safe_divide(hits * 9, innings),

            "hr9": safe_divide(home_runs * 9, innings),

            "k_rate": safe_divide(
                strikeouts * 100,
                batters_faced
            ),

            "bb_rate": safe_divide(
                walks * 100,
                batters_faced
            ),

            "k_bb_rate": safe_divide(
                (strikeouts - walks) * 100,
                batters_faced
            ),

            "k_bb_ratio": safe_divide(
                strikeouts,
                walks
            ),

            "strike_percentage": safe_divide(
                strikes * 100,
                pitches
            ),

            "pitches_per_inning": safe_divide(
                pitches,
                innings
            )
        }

        pitchers.append(pitcher)


# -----------------------------
# Validate records
# -----------------------------

unique_players = {
    p["player_id"] for p in pitchers
}

if len(unique_players) != len(pitchers):
    raise RuntimeError(
        "Duplicate player records detected."
    )


# -----------------------------
# Filter eligible pitchers
# -----------------------------

eligible_pitchers = [
    p for p in pitchers
    if p["role"] in MIN_IP
    and p["position"] in ("P", "TWP")
    and p["innings"] >= MIN_IP[p["role"]]
    and p["era"] is not None
]

starters = [
    p for p in eligible_pitchers
    if p["role"] == "SP"
]

relievers = [
    p for p in eligible_pitchers
    if p["role"] == "RP"
]

hybrids = [
    p for p in eligible_pitchers
    if p["role"] == "HP"
]


# -----------------------------
# Calculate aggregate benchmarks
# -----------------------------

def calculate_benchmarks(players):

    total_outs = sum(p["outs"] for p in players)
    total_ip = total_outs / 3

    total_er = sum(p["earned_runs"] for p in players)
    total_hits = sum(p["hits"] for p in players)
    total_walks = sum(p["walks"] for p in players)
    total_so = sum(p["strikeouts"] for p in players)
    total_hr = sum(p["home_runs"] for p in players)
    total_bf = sum(p["batters_faced"] for p in players)

    return {
        "era": safe_divide(total_er * 9, total_ip),

        "whip": safe_divide(
            total_hits + total_walks,
            total_ip
        ),

        "k9": safe_divide(total_so * 9, total_ip),

        "bb9": safe_divide(total_walks * 9, total_ip),

        "hr9": safe_divide(total_hr * 9, total_ip),

        "k_rate": safe_divide(total_so * 100, total_bf),

        "bb_rate": safe_divide(total_walks * 100, total_bf),

        "k_bb_rate": safe_divide(
            (total_so - total_walks) * 100,
            total_bf
        )
    }


def print_benchmarks(label, players):

    benchmarks = calculate_benchmarks(players)

    print(f"\n--- {label} ---")
    print(f"Players: {len(players)}")

    print(f"ERA: {format_metric(benchmarks['era'])}")
    print(f"WHIP: {format_metric(benchmarks['whip'])}")
    print(f"K/9: {format_metric(benchmarks['k9'])}")
    print(f"BB/9: {format_metric(benchmarks['bb9'])}")
    print(f"HR/9: {format_metric(benchmarks['hr9'])}")
    print(f"K%: {format_metric(benchmarks['k_rate'])}%")
    print(f"BB%: {format_metric(benchmarks['bb_rate'])}%")
    print(f"K-BB%: {format_metric(benchmarks['k_bb_rate'])}%")


# -----------------------------
# Display MLB pitching report
# -----------------------------

print("\n===== MLB PITCHING REPORT =====")

print(f"Season: {SEASON}")
print(f"Total Players: {len(pitchers)}")
print(f"Unique Players: {len(unique_players)}")

print(f"Eligible Pitchers: {len(eligible_pitchers)}")
print(f"Starting Pitchers: {len(starters)}")
print(f"Relief Pitchers: {len(relievers)}")
print(f"Hybrid Pitchers: {len(hybrids)}")

print_benchmarks("MLB Aggregate Statistics", pitchers)

print_benchmarks("Eligible Starting Pitchers", starters)
print_benchmarks("Eligible Relief Pitchers", relievers)
print_benchmarks("Eligible Hybrid Pitchers", hybrids)


# -----------------------------
# Rank pitchers by role
# -----------------------------

role_groups = {
    "SP": starters,
    "RP": relievers,
    "HP": hybrids
}

for role, players in role_groups.items():

    ranked = sorted(
        players,
        key=lambda p: p["era"]
    )

    print(f"\n--- Top 10 {role} by ERA ---")

    for rank, pitcher in enumerate(ranked[:10], 1):

        print(
            f"{rank}. {pitcher['name']} | "
            f"{pitcher['team']} | "
            f"IP: {pitcher['innings_display']} | "
            f"ERA: {pitcher['era']:.2f} | "
            f"WHIP: {pitcher['whip']:.2f}"
        )

    print(f"\n--- Dodgers {role} Rankings ---")

    for rank, pitcher in enumerate(ranked, 1):

        if pitcher["team_id"] == TEAM_ID:

            print(
                f"Role Rank: {rank} | "
                f"{pitcher['name']} | "
                f"IP: {pitcher['innings_display']} | "
                f"ERA: {pitcher['era']:.2f} | "
                f"WHIP: {pitcher['whip']:.2f}"
            )


# -----------------------------
# Individual scouting profile
# -----------------------------

target = next(
    (
        p for p in eligible_pitchers
        if p["player_id"] == TARGET_PLAYER_ID
    ),
    None
)

if target:

    comparison_group = role_groups[target["role"]]

    print(f"\n===== {target['name'].upper()} SCOUTING PROFILE =====")

    print(f"Role: {target['role']}")
    print(f"Comparison Group: {len(comparison_group)} pitchers")
    print(f"Innings Pitched: {target['innings_display']}")

    metrics = [
        ("ERA", "era", False),
        ("WHIP", "whip", False),
        ("K/9", "k9", True),
        ("BB/9", "bb9", False),
        ("H/9", "h9", False),
        ("HR/9", "hr9", False),
        ("K%", "k_rate", True),
        ("BB%", "bb_rate", False),
        ("K-BB%", "k_bb_rate", True),
        ("K/BB", "k_bb_ratio", True),
        ("Strike%", "strike_percentage", True)
    ]

    for label, key, higher_is_better in metrics:

        values = [
            p[key] for p in comparison_group
            if p[key] is not None
        ]

        score = percentile(
            target[key],
            values,
            higher_is_better
        )

        print(
            f"{label}: "
            f"{format_metric(target[key])} | "
            f"Percentile: {format_metric(score, 1)}"
        )

else:
    print("\nTarget pitcher is not eligible for rankings.")
