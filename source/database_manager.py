
import sqlite3

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATABASE_DIR = PROJECT_ROOT / "database"

DATABASE_PATH = DATABASE_DIR / "mlb_scouting.db"

SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_connection():

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():

    connection = get_connection()

    try:

        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:

            schema = file.read()

        connection.executescript(schema)

        connection.commit()

        print("Database initialized successfully.")
        print(f"Database path: {DATABASE_PATH}")

        cursor = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name;
        """)

        print("\n--- Database Tables ---")

        for table in cursor.fetchall():

            print(table[0])

    finally:

        connection.close()


if __name__ == "__main__":

    initialize_database()
