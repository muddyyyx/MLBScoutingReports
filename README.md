# MLB Scouting Reports (work in Progess!!!)

## Overview

MLB Scouting Reports is an ongoing baseball analytics and scouting project focused on evaluating Major League Baseball player performance, with an emphasis on the Los Angeles Dodgers for the initial testing phase and exploration.

The project utilizes Python and SQL to collect, organize, and analyze baseball statistics to support player evaluation, scouting, and baseball strategy alongside educational purposes.

## Project Objectives

- Develop automated MLB data ingestion pipelines.
- Store historical player and team statistics in a relational database.
- Analyze traditional and advanced baseball performance metrics.
- Compare Dodgers players against league-wide benchmarks.
- Develop a statistical player rating methodology.
- Identify player strengths, weaknesses, and performance trends.
- Identify potential scouting and player acquisition targets.
- Generate data-driven scouting reports.

## Data Sources

### Currently Integrated

- MLB Stats API — Team information, roster information, and player identifiers.

### Planned Integrations

- Baseball Savant / Statcast
- FanGraphs

## Current Features

- Successful integration with the MLB Stats API.
- Retrieval of Los Angeles Dodgers organization information.
- Retrieval of Dodgers roster information.
- Access to unique MLB player identifiers.
- Retrieval and exploration of structured JSON data.

## Installation

Clone the repository and navigate to the project directory.

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Retrieve Dodgers organization information:

```bash
python source/api_exploration.py
```

Retrieve Dodgers roster information:

```bash
python source/roster_exploration.py
```

## Project Status

This project is currently in active development, with an initial focus on data source exploration and establishing the foundation for a baseball scouting analytics platform.

## Disclaimer

This is an independent educational and sports analytics project. It is not affiliated with Major League Baseball or the Los Angeles Dodgers. All baseball data belongs to its respective providers and is subject to their applicable terms of use.
