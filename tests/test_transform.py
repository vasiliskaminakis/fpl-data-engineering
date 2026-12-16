from fpl_pipeline.transform import (
    transform_players,
    validate_data,
    transform_fixtures,
    validate_fixtures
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
