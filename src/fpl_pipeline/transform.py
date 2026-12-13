
import json
import logging
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def load_latest_json(folder_name: str):
    """Load the most recent JSON snapshot from a raw data folder."""
    folder = RAW_DATA_DIR / folder_name
    files = sorted(folder.glob("*.json"))

    if not files:
        raise FileNotFoundError(f"No JSON files found in {folder}")

    latest_file = files[-1]

    logger.info("Loading raw file: %s", latest_file.name)

    with latest_file.open("r", encoding="utf-8") as file:
        return json.load(file)


def transform_players(data):
    """Create a clean player DataFrame."""
    columns = [
        "id",
        "first_name",
        "second_name",
        "web_name",
        "team",
        "element_type",
        "now_cost",
        "total_points",
        "event_points",
        "minutes",
        "goals_scored",
        "assists",
        "clean_sheets",
        "bonus",
        "bps",
        "form",
        "points_per_game",
        "selected_by_percent",
        "influence",
        "creativity",
        "threat",
        "ict_index",
        "expected_goals",
        "expected_assists",
        "expected_goals_conceded",
        "chance_of_playing_next_round",
        "status",
        "birth_date",
    ]

    df = pd.DataFrame(data["elements"])

    # Keep only columns available in the API response.
    df = df[[col for col in columns if col in df.columns]].copy()

    # Rename foreign keys to make their meaning clearer.
    df = df.rename(columns={
        "team": "team_id",
        "element_type": "position_id",
    })

    # Convert numeric strings to numeric values.
    numeric_columns = [
        "form",
        "points_per_game",
        "selected_by_percent",
        "influence",
        "creativity",
        "threat",
        "ict_index",
        "expected_goals",
        "expected_assists",
        "expected_goals_conceded",
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Convert date strings into datetime values.
    if "birth_date" in df.columns:
        df["birth_date"] = pd.to_datetime(
            df["birth_date"],
            errors="coerce"
        )

    # FPL stores prices in tenths of a million.
    df["now_cost_millions"] = df["now_cost"] / 10

    return df


def transform_teams(data):
    """Create a clean team DataFrame."""
    columns = [
        "id",
        "name",
        "short_name",
        "code",
        "played",
        "win",
        "draw",
        "loss",
        "points",
        "position",
    ]

    df = pd.DataFrame(data["teams"])

    df = df[[col for col in columns if col in df.columns]].copy()

    return df


def transform_positions(data):
    """Create a clean position DataFrame."""
    columns = [
        "id",
        "singular_name",
        "singular_name_short",
        "plural_name",
        "plural_name_short",
        "element_count",
    ]

    df = pd.DataFrame(data["element_types"])

    df = df[[col for col in columns if col in df.columns]].copy()

    return df


def validate_data(players_df, teams_df, positions_df):
    """Check the integrity of the transformed datasets."""

    logger.info("Running data quality checks")

    # Check primary keys.
    assert players_df["id"].notna().all(), "Players contain missing IDs"
    assert teams_df["id"].notna().all(), "Teams contain missing IDs"
    assert positions_df["id"].notna().all(), "Positions contain missing IDs"

    # Check uniqueness.
    assert players_df["id"].is_unique, "Duplicate player IDs found"
    assert teams_df["id"].is_unique, "Duplicate team IDs found"
    assert positions_df["id"].is_unique, "Duplicate position IDs found"

    # Check foreign key relationships.
    unknown_teams = set(players_df["team_id"].dropna()) - set(teams_df["id"])
    unknown_positions = set(players_df["position_id"].dropna()) - set(positions_df["id"])

    assert not unknown_teams, f"Unknown team IDs: {unknown_teams}"
    assert not unknown_positions, f"Unknown position IDs: {unknown_positions}"

    # Check player prices.
    assert (players_df["now_cost"] > 0).all(), "Invalid player prices found"

    logger.info("All data quality checks passed")


def create_enriched_players(players_df, teams_df, positions_df):
    """Join players with team and position descriptions."""

    enriched_df = players_df.merge(
        teams_df[["id", "name", "short_name"]],
        left_on="team_id",
        right_on="id",
        how="left",
        validate="many_to_one"
    )

    enriched_df = enriched_df.rename(columns={
        "name": "team_name",
        "short_name": "team_short_name"
    })

    enriched_df = enriched_df.drop(columns=["id_y"])

    enriched_df = enriched_df.rename(columns={
        "id_x": "id"
    })

    enriched_df = enriched_df.merge(
        positions_df[["id", "singular_name"]],
        left_on="position_id",
        right_on="id",
        how="left",
        validate="many_to_one",
        suffixes=("", "_position")
    )

    enriched_df = enriched_df.drop(columns=["id_position"])

    enriched_df = enriched_df.rename(columns={
        "singular_name": "position_name"
    })

    return enriched_df


def transform_fixtures(data):
    """Create a clean fixture DataFrame."""

    columns = [
        "id",
        "event",
        "team_h",
        "team_a",
        "team_h_score",
        "team_a_score",
        "kickoff_time",
        "finished",
        "minutes",
    ]

    df = pd.DataFrame(data)

    df = df[[col for col in columns if col in df.columns]].copy()

    df = df.rename(columns={
        "team_h": "home_team_id",
        "team_a": "away_team_id",
        "team_h_score": "home_score",
        "team_a_score": "away_score",
        "event": "gameweek_id",
    })

    df["kickoff_time"] = pd.to_datetime(
        df["kickoff_time"],
        errors="coerce",
        utc=True
    )

    return df


def enrich_fixtures(fixtures_df, teams_df):
    """Add home and away team names to fixtures."""

    home_teams = teams_df[["id", "name"]].rename(columns={
        "id": "home_team_id",
        "name": "home_team_name",
    })

    away_teams = teams_df[["id", "name"]].rename(columns={
        "id": "away_team_id",
        "name": "away_team_name",
    })

    enriched_df = fixtures_df.merge(
        home_teams,
        on="home_team_id",
        how="left",
        validate="many_to_one"
    )

    enriched_df = enriched_df.merge(
        away_teams,
        on="away_team_id",
        how="left",
        validate="many_to_one"
    )

    return enriched_df


def validate_fixtures(fixtures_df, teams_df):
    """Validate fixture records and team relationships."""

    logger.info("Running fixture data quality checks")

    assert fixtures_df["id"].notna().all(), "Missing fixture IDs"
    assert fixtures_df["id"].is_unique, "Duplicate fixture IDs"

    known_team_ids = set(teams_df["id"])

    home_ids = set(fixtures_df["home_team_id"].dropna())
    away_ids = set(fixtures_df["away_team_id"].dropna())

    assert home_ids.issubset(known_team_ids), "Unknown home team IDs"
    assert away_ids.issubset(known_team_ids), "Unknown away team IDs"

    logger.info("All fixture data quality checks passed")



def run_transformation():
    """Run the initial FPL transformation pipeline."""
    logger.info("Starting FPL transformation pipeline")

    bootstrap_data = load_latest_json("bootstrap_static")

    fixtures_data = load_latest_json("fixtures")
    players_df = transform_players(bootstrap_data)
    teams_df = transform_teams(bootstrap_data)
    positions_df = transform_positions(bootstrap_data)

    fixtures_df = transform_fixtures(fixtures_data)

    validate_fixtures(fixtures_df, teams_df)

    enriched_fixtures_df = enrich_fixtures(
        fixtures_df,
        teams_df
)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    players_df.to_csv(
        PROCESSED_DATA_DIR / "stg_players.csv",
        index=False
    )

    teams_df.to_csv(
        PROCESSED_DATA_DIR / "stg_teams.csv",
        index=False
    )

    positions_df.to_csv(
        PROCESSED_DATA_DIR / "stg_positions.csv",
        index=False
    )

    fixtures_df.to_csv(
    PROCESSED_DATA_DIR / "stg_fixtures.csv",
    index=False
    )

    enriched_fixtures_df.to_csv(
        PROCESSED_DATA_DIR / "stg_fixtures_enriched.csv",
        index=False
    )

    logger.info("Fixtures transformed: %s", len(fixtures_df))
    logger.info("Enriched fixtures created: %s", len(enriched_fixtures_df))

    validate_data(players_df, teams_df, positions_df)

    enriched_players_df = create_enriched_players(
        players_df,
        teams_df,
        positions_df
    )

    enriched_players_df.to_csv(
    PROCESSED_DATA_DIR / "stg_players_enriched.csv",
    index=False
    )

    logger.info(
        "Enriched players created: %s",
        len(enriched_players_df)
    )   

    logger.info("Players transformed: %s", len(players_df))
    logger.info("Teams transformed: %s", len(teams_df))
    logger.info("Positions transformed: %s", len(positions_df))

    logger.info("Transformation completed successfully")

    return (players_df,teams_df,positions_df,enriched_players_df,fixtures_df,enriched_fixtures_df)



if __name__ == "__main__":
    (
        players,
        teams,
        positions,
        enriched_players,
        fixtures,
        enriched_fixtures,
    ) = run_transformation()

    print("\nTransformation summary:")
    print(f"Players: {len(players)}")
    print(f"Teams: {len(teams)}")
    print(f"Positions: {len(positions)}")
    print(f"Enriched players: {len(enriched_players)}")
    print(f"Fixtures: {len(fixtures)}")
    print(f"Enriched fixtures: {len(enriched_fixtures)}")

    print("\nFixture preview:")
    print(
        enriched_fixtures[
            [
                "gameweek_id",
                "home_team_name",
                "away_team_name",
                "home_score",
                "away_score",
                "finished",
            ]
        ].head()
    )
