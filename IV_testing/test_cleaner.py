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
