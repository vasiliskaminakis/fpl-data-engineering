import pandas as pd
import pytest
import fpl_pipeline.transform as transform_module

from fpl_pipeline.transform import (
    transform_players,
    validate_data,
    transform_fixtures,
    validate_fixtures,
    enrich_fixtures
)

from fpl_pipeline.transform import transform_players, validate_data


def test_transform_players_renames_foreign_keys():
    data = {
        "elements": [
            {
                "id": 1,
                "first_name": "Mohamed",
                "second_name": "Salah",
                "web_name": "Salah",
                "team": 12,
                "element_type": 3,
                "now_cost": 150,
                "total_points": 180,
                "form": "8.5",
                "points_per_game": "7.2",
            }
        ]
    }

    result = transform_players(data)

    assert "team_id" in result.columns
    assert "position_id" in result.columns
    assert "team" not in result.columns
    assert "element_type" not in result.columns

    assert result.loc[0, "team_id"] == 12
    assert result.loc[0, "position_id"] == 3


def test_transform_players_converts_numeric_columns():
    data = {
        "elements": [
            {
                "id": 1,
                "team": 12,
                "element_type": 3,
                "now_cost": 150,
                "form": "8.5",
                "points_per_game": "7.2",
            }
        ]
    }

    result = transform_players(data)

    assert result.loc[0, "form"] == 8.5
    assert result.loc[0, "points_per_game"] == 7.2
    assert result.loc[0, "now_cost_millions"] == 15.0

def create_valid_test_data():
    players = pd.DataFrame({
        "id": [1, 2],
        "team_id": [1, 2],
        "position_id": [1, 2],
        "now_cost": [100, 85]
    })

    teams = pd.DataFrame({
        "id": [1, 2]
    })

    positions = pd.DataFrame({
        "id": [1, 2]
    })

    return players, teams, positions

def test_validate_data_accepts_valid_data():
    players, teams, positions = create_valid_test_data()

    validate_data(players, teams, positions)


def test_validate_data_rejects_duplicate_player_ids():
    players, teams, positions = create_valid_test_data()
    players.loc[1, "id"] = 1

    with pytest.raises(AssertionError):
        validate_data(players, teams, positions)


def test_validate_data_rejects_missing_player_ids():
    players, teams, positions = create_valid_test_data()
    players.loc[1, "id"] = None

    with pytest.raises(AssertionError):
        validate_data(players, teams, positions)


def test_validate_data_rejects_unknown_team_ids():
    players, teams, positions = create_valid_test_data()
    players.loc[0, "team_id"] = 999

    with pytest.raises(AssertionError):
        validate_data(players, teams, positions)


def test_validate_data_rejects_unknown_position_ids():
    players, teams, positions = create_valid_test_data()
    players.loc[0, "position_id"] = 999

    with pytest.raises(AssertionError):
        validate_data(players, teams, positions)


def test_validate_data_rejects_invalid_player_prices():
    players, teams, positions = create_valid_test_data()
    players.loc[0, "now_cost"] = 0

    with pytest.raises(AssertionError):
        validate_data(players, teams, positions)

def create_valid_fixture_test_data():
    fixtures_data = [
        {
            "id": 100,
            "event": 10,
            "team_h": 1,
            "team_a": 2,
            "team_h_score": 2,
            "team_a_score": 1,
            "kickoff_time": "2026-12-01T15:00:00Z",
            "finished": True,
            "minutes": 90
        }
    ]

    teams = pd.DataFrame({
        "id": [1, 2]
    })

    return fixtures_data, teams

def test_transform_fixtures_renames_columns():
    fixtures_data, _ = create_valid_fixture_test_data()

    result = transform_fixtures(fixtures_data)

    assert "gameweek_id" in result.columns
    assert "home_team_id" in result.columns
    assert "away_team_id" in result.columns
    assert "event" not in result.columns
    assert "team_h" not in result.columns
    assert "team_a" not in result.columns


def test_transform_fixtures_converts_kickoff_time():
    fixtures_data, _ = create_valid_fixture_test_data()

    result = transform_fixtures(fixtures_data)

    assert pd.api.types.is_datetime64_any_dtype(
        result["kickoff_time"]
    )


def test_validate_fixtures_accepts_valid_data():
    fixtures_data, teams = create_valid_fixture_test_data()
    fixtures = transform_fixtures(fixtures_data)

    validate_fixtures(fixtures, teams)


def test_validate_fixtures_rejects_duplicate_fixture_ids():
    fixtures_data, teams = create_valid_fixture_test_data()
    fixtures = transform_fixtures(fixtures_data)

    fixtures = pd.concat(
        [fixtures, fixtures],
        ignore_index=True
    )

    with pytest.raises(AssertionError):
        validate_fixtures(fixtures, teams)


def test_validate_fixtures_rejects_unknown_team_ids():
    fixtures_data, teams = create_valid_fixture_test_data()
    fixtures = transform_fixtures(fixtures_data)

    fixtures.loc[0, "home_team_id"] = 999

    with pytest.raises(AssertionError):
        validate_fixtures(fixtures, teams)

def test_enrich_fixtures_adds_team_names():
    fixtures_data, teams = create_valid_fixture_test_data()

    fixtures_df = transform_fixtures(fixtures_data)

    teams["name"] = ["Arsenal", "Chelsea"]

    enriched = enrich_fixtures(fixtures_df, teams)

    assert enriched.loc[0, "home_team_name"] == "Arsenal"
    assert enriched.loc[0, "away_team_name"] == "Chelsea"


def test_enrich_fixtures_preserves_fixture_count():
    fixtures_data, teams = create_valid_fixture_test_data()

    fixtures_df = transform_fixtures(fixtures_data)

    teams["name"] = ["Arsenal", "Chelsea"]

    enriched = enrich_fixtures(fixtures_df, teams)

    assert len(enriched) == len(fixtures_df)


def test_enrich_fixtures_unknown_team_has_missing_name():
    fixtures_data, teams = create_valid_fixture_test_data()

    fixtures_df = transform_fixtures(fixtures_data)

    teams["name"] = ["Arsenal", "Chelsea"]
    teams = teams[teams["id"] == 1]

    enriched = enrich_fixtures(fixtures_df, teams)

    assert pd.isna(enriched.loc[0, "away_team_name"])

def test_run_transformation(monkeypatch, tmp_path):
    players_df = pd.DataFrame({"id": [1], "web_name": ["Player A"]})
    teams_df = pd.DataFrame({"id": [1], "name": ["Arsenal"]})
    positions_df = pd.DataFrame({"id": [1], "singular_name": ["Goalkeeper"]})
    fixtures_df = pd.DataFrame({"id": [100], "home_team_id": [1]})

    enriched_players_df = players_df.copy()
    enriched_fixtures_df = fixtures_df.copy()

    monkeypatch.setattr(
        transform_module,
        "load_latest_json",
        lambda name: {"elements": []} if name == "bootstrap_static" else []
    )

    monkeypatch.setattr(transform_module, "transform_players", lambda data: players_df)
    monkeypatch.setattr(transform_module, "transform_teams", lambda data: teams_df)
    monkeypatch.setattr(transform_module, "transform_positions", lambda data: positions_df)
    monkeypatch.setattr(transform_module, "transform_fixtures", lambda data: fixtures_df)

    monkeypatch.setattr(transform_module, "validate_fixtures", lambda *args: None)
    monkeypatch.setattr(transform_module, "validate_data", lambda *args: None)

    monkeypatch.setattr(
        transform_module,
        "enrich_fixtures",
        lambda *args: enriched_fixtures_df
    )

    monkeypatch.setattr(
        transform_module,
        "create_enriched_players",
        lambda *args: enriched_players_df
    )

    monkeypatch.setattr(transform_module, "PROCESSED_DATA_DIR", tmp_path)

    result = transform_module.run_transformation()

    assert len(result) == 6
    assert (tmp_path / "stg_players.csv").exists()
    assert (tmp_path / "stg_teams.csv").exists()
    assert (tmp_path / "stg_positions.csv").exists()
    assert (tmp_path / "stg_fixtures.csv").exists()
    assert (tmp_path / "stg_fixtures_enriched.csv").exists()
    assert (tmp_path / "stg_players_enriched.csv").exists()

def test_run_transformation_stops_when_fixture_validation_fails(monkeypatch, tmp_path):
    players_df = pd.DataFrame({"id": [1]})
    teams_df = pd.DataFrame({"id": [1]})
    positions_df = pd.DataFrame({"id": [1]})
    fixtures_df = pd.DataFrame({"id": [100]})

    monkeypatch.setattr(transform_module, "load_latest_json",
                        lambda name: {"elements": []} if name == "bootstrap_static" else [])

    monkeypatch.setattr(transform_module, "transform_players", lambda data: players_df)
    monkeypatch.setattr(transform_module, "transform_teams", lambda data: teams_df)
    monkeypatch.setattr(transform_module, "transform_positions", lambda data: positions_df)
    monkeypatch.setattr(transform_module, "transform_fixtures", lambda data: fixtures_df)

    def raise_validation_error(*args):
        raise ValueError("Invalid fixture data")

    monkeypatch.setattr(transform_module, "validate_fixtures", raise_validation_error)
    monkeypatch.setattr(transform_module, "PROCESSED_DATA_DIR", tmp_path)

    import pytest

    with pytest.raises(ValueError, match="Invalid fixture data"):
        transform_module.run_transformation()

    assert not (tmp_path / "stg_fixtures.csv").exists()
