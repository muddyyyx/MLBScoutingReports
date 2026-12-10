
from mlb_api import (
    get_teams,
    get_leagues,
    get_divisions
)

from database_manager import get_connection


SEASON = 2026


def ingest_organization_data():

    # =====================================
    # EXTRACT
    # =====================================

    print("Retrieving MLB organization data...")

    leagues = get_leagues(SEASON)["leagues"]
    divisions = get_divisions(SEASON)["divisions"]
    teams = get_teams(SEASON)["teams"]

    print(f"Leagues retrieved: {len(leagues)}")
    print(f"Divisions retrieved: {len(divisions)}")
    print(f"Teams retrieved: {len(teams)}")


    # =====================================
    # TRANSFORM
    # =====================================

    print("\nTransforming organization data...")

    league_records = []

    for league in leagues:

        league_records.append((
            league["id"],
            league["name"],
            league["abbreviation"]
        ))


    division_records = []

    for division in divisions:

        division_records.append((
            division["id"],
            division["league"]["id"],
            division["name"],
            division.get("abbreviation")
        ))


    # Use a dictionary to avoid duplicate venues

    venues = {}

    for team in teams:

        venue = team.get("venue")

        if venue:

            venues[venue["id"]] = (
                venue["id"],
                venue["name"]
            )

    venue_records = list(venues.values())


    team_records = []

    for team in teams:

        team_records.append((
            team["id"],
            team["league"]["id"],
            team.get("division", {}).get("id"),
            team.get("venue", {}).get("id"),
            team["name"],
            team["abbreviation"],
            team.get("teamName"),
            team.get("locationName"),
            int(team["active"])
        ))


    # =====================================
    # LOAD
    # =====================================

    print("\nLoading records into SQLite...")

    connection = get_connection()

    try:

        # Insert leagues

        connection.executemany("""
            INSERT INTO leagues (
                league_id,
                name,
                abbreviation
            )
            VALUES (?, ?, ?)

            ON CONFLICT (league_id)
            DO UPDATE SET
                name = excluded.name,
                abbreviation = excluded.abbreviation;
        """, league_records)


        # Insert divisions

        connection.executemany("""
            INSERT INTO divisions (
                division_id,
                league_id,
                name,
                abbreviation
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT (division_id)
            DO UPDATE SET
                league_id = excluded.league_id,
                name = excluded.name,
                abbreviation = excluded.abbreviation;
        """, division_records)


        # Insert venues

        connection.executemany("""
            INSERT INTO venues (
                venue_id,
                name
            )
            VALUES (?, ?)

            ON CONFLICT (venue_id)
            DO UPDATE SET
                name = excluded.name;
        """, venue_records)


        # Insert teams

        connection.executemany("""
            INSERT INTO teams (
                team_id,
                league_id,
                division_id,
                venue_id,
                name,
                abbreviation,
                team_name,
                location_name,
                active
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT (team_id)
            DO UPDATE SET
                league_id = excluded.league_id,
                division_id = excluded.division_id,
                venue_id = excluded.venue_id,
                name = excluded.name,
                abbreviation = excluded.abbreviation,
                team_name = excluded.team_name,
                location_name = excluded.location_name,
                active = excluded.active;
        """, team_records)


        # Save all changes

        connection.commit()

        print("\n===== INGESTION SUCCESSFUL =====")

        print(f"League records processed: {len(league_records)}")
        print(f"Division records processed: {len(division_records)}")
        print(f"Venue records processed: {len(venue_records)}")
        print(f"Team records processed: {len(team_records)}")

    except Exception as error:

        connection.rollback()

        print("\nIngestion failed.")
        print(f"Error: {error}")

        raise

    finally:

        connection.close()


if __name__ == "__main__":

    ingest_organization_data()
