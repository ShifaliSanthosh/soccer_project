import pandas as pd
from datetime import date
from II_transformation_loading.select_filter import SelectFilter
import re

PLAYER_API_ID = "Player API ID"
DATE_COL = "Date"

class DataCleaner:
    def __init__(self, logger):
        self.logger = logger
        self.filter = SelectFilter()

    def clean_data(self, df, table_name):
        try:
            df = self._select_and_filter_columns(df, table_name)
            df = self._drop_rows_with_many_nulls(df)
            df = self._handle_nulls_and_duplicates(df)
            df = self._format_dates(df)
            df = self._validate_goals(df)
            df = self._create_match_score(df)
            df = self._remove_same_team_rows(df)
            df = self._filter_invalid_values(df)
            df = self._convert_weight(df)
            df = self._calculate_age(df)
            df = self.split_pascal_case_columns(df)
            df = self._capitalize_names(df)
            df = self._merge_team_names(df)
            df = self._rename_columns(df)
            df = self._filter_player_attributes(df, table_name)
            return df
        except Exception as e:
            self.logger.error(f"Error cleaning data of {table_name}: {e}")
            return None

    # 1 - 2. select-exclude columns & dropping rows if id isn't present
    def _select_and_filter_columns(self, df, table_name):
        select_cols = self.filter.get_columns(table_name, df.columns)
        df = df[[c for c in select_cols if c in df.columns]]
        return df[df[select_cols[0]].notnull()]

    # 3 - 4.  remove duplicated & replace nulls with 0/unknowns
    def _handle_nulls_and_duplicates(self, df):
        df = df.drop_duplicates()
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].fillna("unknown")
            elif pd.api.types.is_integer_dtype(df[col]):
                df[col] = df[col].fillna(0)
        return df

    # 5. drop if more than one column is null
    def _drop_rows_with_many_nulls(self, df):
        return df.dropna(thresh=len(df.columns) - 3)

    # 6. format dates, remove nulls, & remove future dates
    def _format_dates(self, df):
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors='coerce')
            df = df[df["date"].notnull() & (df["date"] <= pd.Timestamp(date.today()))]
        return df

    # 7. negative goal values
    def _validate_goals(self, df):
        if {"home_team_goal", "away_team_goal"}.issubset(df.columns):
            df = df[(df["home_team_goal"] >= 0) & (df["away_team_goal"] >= 0)]
        return df

    # 8. match_score formatting
    def _create_match_score(self, df):
        if {"home_team_goal", "away_team_goal"}.issubset(df.columns):
            df["match_score"] = df["home_team_goal"].astype(str) + "-" + df["away_team_goal"].astype(str)
        return df

    # 9. remove rows if home and away teams are same
    def _remove_same_team_rows(self, df):
        if {"home_team", "away_team"}.issubset(df.columns):
            df = df[df["home_team"] != df["away_team"]]
        return df

    # 10. invalid value filtering
    def _filter_invalid_values(self, df):
        range_x = ["overall_rating", "potential", "crossing", "finishing", "stamina",
                   "head_accuracy", "free_kick_accuracy", "dribbling", "ball_control", "agility", "balance"]
        for col in df.columns:
            if any(key in col for key in range_x):
                df = df[(df[col] >= 0) & (df[col] <= 100)]
        return df

    # 11. weight conversion from pounds to kgs
    def _convert_weight(self, df):
        if "weight" in df.columns:
            df["weight"] = round(df["weight"].astype(float) * 0.453592, 2)
        return df

    # 12. age from birthday (new column)
    def _calculate_age(self, df):
        if "birthday" in df.columns:
            df["birthday"] = pd.to_datetime(df["birthday"], errors='coerce')
            df["age"] = date.today().year - df["birthday"].dt.year
        return df

    #13. space between joined words (pascal case)
    def split_pascal_case_columns(self, df):
        new_cols = []
        for col in df.columns:
            col = re.sub(r'(?<!^)([A-Z])', r' \1', col)
            new_cols.append(col)
        df.columns = new_cols
        return df

    # 14. capitalise the names
    def _capitalize_names(self, df):
        if "name" in df.columns:
            df["name"] = df["name"].str.title()
        return df

    # 15. merging team long name and short name
    def _merge_team_names(self, df):
        if {"team_long_name", "team_short_name"}.issubset(df.columns):
            df["Team Name"] = df["team_long_name"].fillna("").str.strip() + " (" + df["team_short_name"].fillna("").str.strip() + ")"
        return df

    # 16. renaming the column names without underscore
    def _rename_columns(self, df):
        df.columns = [col.replace("_", " ").title().replace("Id", "ID").replace("Api", "API").replace("Fifa", "FIFA")
                      for col in df.columns]
        return df

    # 16. only 5 recent entries in Player_Attributes since the data is huge (184K rows)
    def _filter_player_attributes(self, df, table_name):
        if table_name == "Player_Attributes" and PLAYER_API_ID in df.columns and DATE_COL in df.columns:
            self.logger.info(f"Before filtering Player_Attributes: {len(df)} rows")
            self.logger.info(f"Unique Player API IDs: {df[PLAYER_API_ID].nunique()}")
            df[DATE_COL] = pd.to_datetime(df[DATE_COL], errors='coerce')
            df.sort_values(by=[PLAYER_API_ID, DATE_COL], ascending=[True, False], inplace=True)
            df = df.groupby(PLAYER_API_ID).head(5).reset_index(drop=True)
            self.logger.info(f"After filtering Player_Attributes: {len(df)} rows")
        return df
