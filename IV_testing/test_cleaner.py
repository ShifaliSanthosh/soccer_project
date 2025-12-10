import os
import sys
import types
import logging
from datetime import date, timedelta

import pandas as pd
import pytest
from unittest.mock import MagicMock

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sf = types.ModuleType("II_transformation_loading.select_filter")
sf.SelectFilter = type("SelectFilter", (), {"get_columns": lambda self, table, cols: list(cols)})
sys.modules["II_transformation_loading.select_filter"] = sf

from II_transformation_loading.cleaner import DataCleaner, to_num


class TestLogger:
    def __init__(self):
        self._log = logging.getLogger("CleanerTests")
        if not self._log.handlers:
            logging.basicConfig(level=logging.INFO)
    def info(self, *a, **k): self._log.info(*a, **k)
    def warning(self, *a, **k): self._log.warning(*a, **k)
    def error(self, *a, **k): self._log.error(*a, **k)


@pytest.fixture(scope="module")
def cleaner():
    return DataCleaner(TestLogger())


def test_clean_pipeline(cleaner):
    df = pd.DataFrame({
        "id": [1, None],
        "home_team_goal": [1, -1],
        "away_team_goal": [2, -1],
        "date": [str(date.today()), "2099-01-01"],
        "weight": [150, None],
        "name": ["john", None],
    })
    out = cleaner.clean_data(df, "Match")
    assert {"Match Score", "Home Team Goal", "Away Team Goal", "Date", "Name", "Weight"}.issubset(out.columns)


def test_individual_steps(cleaner):
    df_dates = pd.DataFrame({"date": [str(date.today()), str(date.today() + timedelta(days=1))]})
    assert len(cleaner.format_dates(df_dates)) == 1
    df_score = pd.DataFrame({"home_team_goal": [1], "away_team_goal": [2]})
    assert "match_score" in cleaner.create_match_score(df_score).columns
    df_teams = pd.DataFrame({"home_team_api_id": [1, 2], "away_team_api_id": [1, 3]})
    assert len(cleaner.remove_same_team_rows(df_teams)) == 1
    df_ranges = pd.DataFrame({"overall_rating": [50, 120], "height": [180, 500], "weight": [75, 300]})
    out_ranges = cleaner.filter_invalid_values(df_ranges)
    assert len(out_ranges) == 1 and out_ranges.iloc[0]["overall_rating"] == 50
    df_w = pd.DataFrame({"weight": [150]})
    assert cleaner.convert_weight(df_w)["weight"].iloc[0] == pytest.approx(68.04, 1e-2)
    df_age = pd.DataFrame({"birthday": [str(date.today())]})
    assert "age" in cleaner.calculate_age(df_age).columns
    df_cols = pd.DataFrame({"PlayerName": ["A"]})
    assert "Player Name" in cleaner.split_pascal_case_columns(df_cols).columns
    df_names = pd.DataFrame({"name": ["john", None]})
    names = cleaner.capitalize_names(df_names)
    assert names["name"].iloc[0] == "John" and pd.isna(names["name"].iloc[1])
    df_team = pd.DataFrame({"team_long_name": ["L"], "team_short_name": ["S"]})
    assert cleaner.merge_team_names(df_team)["team_name"].iloc[0] == "L (S)"
    df_ids = pd.DataFrame({"id": [1, -1, None], "match_api_id": [10, None, 12]})
    ids = cleaner.validate_and_filter_ids(df_ids)
    assert (ids["id"].isna() | (ids["id"] > 0)).all() and ids["match_api_id"].notna().all()
    base = date(2020, 1, 1)
    df_attr = pd.DataFrame({
        "date": [str(base), str(base + timedelta(days=200))],
        "overall_rating": [60, 70],
        "player_api_id": [999, 999],
    })
    assert len(cleaner.reduce_player_attributes_near_duplicates(df_attr)) == 2


def test_to_num():
    df = pd.DataFrame({"team_api_id": ["1", "x", None], "other": ["3", "4", "5"]})
    to_num(df, ["team_api_id", "missing"])
    assert pd.api.types.is_numeric_dtype(df["team_api_id"])
    assert pd.isna(df["team_api_id"].iloc[1]) and pd.isna(df["team_api_id"].iloc[2])


def test_cascade_single_logs_and_merge():
    mock_logger = MagicMock()
    c = DataCleaner(mock_logger)
    df = pd.DataFrame({"team_api_id": [1, 2, 3], "val": ["a", "b", "c"]})
    ref = pd.DataFrame({"team_api_id": [2, 3, None, 3]})
    out = c._cascade_single(df, ref, "TEAM_ID", "TEAM_ID", os.path.join("path", "teams.csv"), "Team_Attributes")
    assert list(out["team_api_id"]) == [2, 3]
    assert any("Cascade Team_Attributes using teams.csv" in str(a) for a, _ in mock_logger.info.call_args_list)


def test_cascade_match_logs_and_merge():
    mock_logger = MagicMock()
    c = DataCleaner(mock_logger)
    df = pd.DataFrame({"home_team_api_id": [1, 9, 1], "away_team_api_id": [2, 2, 5], "val": ["h1", "h9", "h1b"]})
    ref = pd.DataFrame({"team_api_id": [1, 2]})
    out = c._cascade_match(df, ref, os.path.join("path", "teams.csv"))
    assert list(out["val"]) == ["h1"]
    assert any("Cascade Match using teams.csv" in str(a) for a, _ in mock_logger.info.call_args_list)


def test_reduce_player_attributes_early_return(cleaner):
    df = pd.DataFrame({"date": [str(date(2020, 1, 1))], "player_api_id": [111]})
    out = cleaner.reduce_player_attributes_near_duplicates(df)
    assert isinstance(out, pd.DataFrame)
    assert len(out) == 1

