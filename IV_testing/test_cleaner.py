import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
from datetime import date
from II_transformation_loading.cleaner import DataCleaner
import logging

class DummyLogger:
    def __init__(self):
        self.logger = logging.getLogger("DummyLogger")
        logging.basicConfig(level=logging.INFO)

    def info(self, msg):
        self.logger.info(msg)

    def error(self, msg):
        self.logger.error(msg)

# ---- Existing Test ----
def test_clean_data_basic():
    logger = DummyLogger()
    cleaner = DataCleaner(logger)
    df = pd.DataFrame({
        "id": [1, 2, None],
        "home_team_goal": [1, -1, 2],
        "away_team_goal": [2, 3, -1],
        "date": [str(date.today()), "2099-01-01", None],
        "weight": [150, None, 200],
        "name": ["john", None, "doe"]
    })
    cleaned = cleaner.clean_data(df, "Match")
    assert cleaned is not None
    assert "Match Score" in cleaned.columns
    assert all(cleaned["Home Team Goal"] >= 0)
    assert all(cleaned["Away Team Goal"] >= 0)
    assert all(cleaned["Weight"] > 0)
    assert all(cleaned["Name"].str.istitle())

def test_clean_player_attributes_filtering():
    logger = DummyLogger()
    cleaner = DataCleaner(logger)

    df = pd.DataFrame({
        "Player API ID": [1, 1, 1, 2, 2, 2, 3, 3],
        "Date": [
            "2020-01-01", "2020-02-01", "2020-03-01",
            "2020-01-01", "2020-02-01", "2020-03-01",
            "2020-01-01", "2020-02-01"
        ],
        "Attribute": [10, 20, 30, 40, 50, 60, 70, 80]
    })

    cleaned = cleaner.clean_data(df, "Player_Attributes")

    assert cleaned is not None
    assert len(cleaned) == 8
    assert "Player API ID" in cleaned.columns
    assert "Date" in cleaned.columns

def test_clean_player_attributes_exception(monkeypatch):
    logger = DummyLogger()
    cleaner = DataCleaner(logger)

    df = pd.DataFrame({
        "Player API ID": [1, 2],
        "Date": ["invalid-date", None]
    })

    def raise_error(*args, **kwargs):
        raise ValueError("Forced error")

    monkeypatch.setattr(pd, "to_datetime", raise_error)

    result = cleaner.clean_data(df, "Player_Attributes")

    assert result is None