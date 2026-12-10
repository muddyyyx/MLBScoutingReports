
-- MLB Scouting Reports
-- Database Schema
-- Version: 0.1
-- Database Engine: SQLite

PRAGMA foreign_keys = ON;


-- =========================================
-- Table 001: Leagues
-- =========================================

CREATE TABLE IF NOT EXISTS leagues (
    league_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    abbreviation TEXT NOT NULL
);


-- =========================================
-- Table 002: Divisions
-- =========================================

CREATE TABLE IF NOT EXISTS divisions (
    division_id INTEGER PRIMARY KEY,
    league_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    abbreviation TEXT,

    FOREIGN KEY (league_id)
        REFERENCES leagues (league_id),

    UNIQUE (division_id, league_id)
);


-- =========================================
-- Table 003: Venues
-- =========================================

CREATE TABLE IF NOT EXISTS venues (
    venue_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT,
    state TEXT
);


-- =========================================
-- Table 004: Teams
-- =========================================

CREATE TABLE IF NOT EXISTS teams (
    team_id INTEGER PRIMARY KEY,
    league_id INTEGER NOT NULL,
    division_id INTEGER,
    venue_id INTEGER,

    name TEXT NOT NULL,
    abbreviation TEXT NOT NULL,
    team_name TEXT,
    location_name TEXT,

    active INTEGER NOT NULL DEFAULT 1
        CHECK (active IN (0, 1)),

    FOREIGN KEY (league_id)
        REFERENCES leagues (league_id),

    FOREIGN KEY (division_id, league_id)
        REFERENCES divisions (division_id, league_id),

    FOREIGN KEY (venue_id)
        REFERENCES venues (venue_id)
);
