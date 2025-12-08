import pandas as pd
from datetime import date
from II_transformation_loading.select_filter import SelectFilter
import re
import os

PLAYER_API_ID = "Player API ID"
DATE_COL = "Date"

class DataCleaner:
    def __init__(self, logger):
        self.logger = logger
        self.filter = SelectFilter()
        self.duplicates_count = 0

    def clean_data(self, df, table_name):
        try:
            df = self.select_filter_columns(df, table_name)
            df = self.nulls_and_duplicates(df)
            df = self.format_dates(df)
            df = self.validate_goals(df)
            df = self.create_match_score(df)
            df = self.remove_same_team_rows(df)
            df = self.filter_invalid_values(df)
            df = self.convert_weight(df)
            df = self.calculate_age(df)
            df = self.split_pascal_case_columns(df)
            df = self.capitalize_names(df)
            df = self.merge_team_names(df)
            df = self.validate_and_filter_ids(df)
            df = self.rename_columns(df)
            df = self.reduce_player_attributes_near_duplicates(df, window_days = 180)

            import os

            # --- cascade deletes using already-saved cleaned CSVs ---
            try:
                cleaned_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "cleaned"))

                if table_name == "Team_Attributes":
                    teams_path = os.path.join(cleaned_dir, "Team cleaned.csv")
                    if os.path.exists(teams_path):
                        ref_teams = pd.read_csv(teams_path)

                        if "Team API ID" in df.columns and "Team API ID" in ref_teams.columns:
                            # diagnostics
                            before_rows = len(df)
                            before_unique = df["Team API ID"].nunique()

                            # enforce numeric
                            df["Team API ID"] = pd.to_numeric(df["Team API ID"], errors="coerce")
                            ref_teams["Team API ID"] = pd.to_numeric(ref_teams["Team API ID"], errors="coerce")

                            # inner-join to keep only rows with valid team ids
                            df = df.merge(
                                ref_teams[["Team API ID"]].dropna().drop_duplicates(),
                                on="Team API ID",
                                how="inner"
                            )

                            after_rows = len(df)
                            after_unique = df["Team API ID"].nunique()

                            if getattr(self.logger, "info", None):
                                self.logger.info(
                                    f"Cascade Team_Attributes using Team cleaned.csv: rows {before_rows}->{after_rows}, "
                                    f"unique Team API ID {before_unique}->{after_unique}"
                                )

                elif table_name == "Player_Attributes":
                    players_path = os.path.join(cleaned_dir, "Players cleaned.csv")
                    if not os.path.exists(players_path):
                        players_path = os.path.join(cleaned_dir, "Player cleaned.csv")
                    if players_path and os.path.exists(players_path):
                        ref_players = pd.read_csv(players_path)

                        if "Player API ID" in df.columns and "Player API ID" in ref_players.columns:
                            before_rows = len(df)
                            before_unique = df["Player API ID"].nunique()

                            df["Player API ID"] = pd.to_numeric(df["Player API ID"], errors="coerce")
                            ref_players["Player API ID"] = pd.to_numeric(ref_players["Player API ID"], errors="coerce")

                            df = df.merge(
                                ref_players[["Player API ID"]].dropna().drop_duplicates(),
                                on="Player API ID",
                                how="inner"
                            )

                            after_rows = len(df)
                            after_unique = df["Player API ID"].nunique()

                            if getattr(self.logger, "info", None):
                                self.logger.info(
                                    f"Cascade Player_Attributes using {os.path.basename(players_path)}: rows {before_rows}->{after_rows}, "
                                    f"unique Player API ID {before_unique}->{after_unique}"
                                )

                elif table_name == "Match":
                    teams_path = os.path.join(cleaned_dir, "Team cleaned.csv")
                    if not os.path.exists(teams_path):
                        teams_path = os.path.join(cleaned_dir, "Teams cleaned.csv")
                    if teams_path and os.path.exists(teams_path):
                        ref_teams = pd.read_csv(teams_path)

                        home_col = "Home Team API ID"
                        away_col = "Away Team API ID"
                        team_id_col = "Team API ID"

                        if {home_col, away_col}.issubset(df.columns) and team_id_col in ref_teams.columns:
                            before_rows = len(df)

                            # numeric
                            df[home_col] = pd.to_numeric(df[home_col], errors="coerce")
                            df[away_col] = pd.to_numeric(df[away_col], errors="coerce")
                            ref_teams[team_id_col] = pd.to_numeric(ref_teams[team_id_col], errors="coerce")

                            valid_team_ids = ref_teams[[team_id_col]].dropna().drop_duplicates()

                            # inner-join twice: ensure both home & away exist in teams
                            df = df.merge(valid_team_ids.rename(columns={team_id_col: home_col}), on=home_col,
                                          how="inner")
                            df = df.merge(valid_team_ids.rename(columns={team_id_col: away_col}), on=away_col,
                                          how="inner")

                            after_rows = len(df)

                            if getattr(self.logger, "info", None):
                                self.logger.info(
                                    f"Cascade Match by Team cleaned.csv: rows {before_rows}->{after_rows}"
                                )

            except Exception as e:
                if getattr(self.logger, "warning", None):
                    self.logger.warning(f"Cascade step skipped: {e}")
            # --- end cascade block ---
            return df
        except Exception as e:
            self.logger.error(f"Error cleaning data of {table_name}: {e}")
            return None

    # 1 - 2. select-exclude columns & dropping rows if id isn't present
    def select_filter_columns(self, df, table_name):
        select_cols = self.filter.get_columns(table_name, df.columns)
        cols_present = [c for c in select_cols if c in df.columns]
        if cols_present:
            df = df[cols_present]
        id_like_cols = [c for c in df.columns if "_id" in c.lower()]
        if id_like_cols:
            df = df.dropna(subset=id_like_cols)
        return df

    # 3 - 4.  remove duplicated & replace nulls with 0/unknowns
    def nulls_and_duplicates(self, df):
        self.duplicates_count = df.duplicated().sum()

        # safe logger guard instead of broad try/except
        if getattr(self.logger, "info", None):
            self.logger.info(f"Found {self.duplicates_count} duplicate rows")

        df = df.drop_duplicates()

        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].fillna("unknown")
            elif pd.api.types.is_integer_dtype(df[col]) or pd.api.types.is_float_dtype(df[col]):
                # make numeric safely
                df[col] = pd.to_numeric(df[col], errors='coerce')

                # if originally integer-like, switch to nullable Int64
                if df[col].dtype.kind in ["i", "u"]:
                    df[col] = df[col].astype("Int64")

                # median imputation if there is a usable median
                median_val = df[col].median(skipna=True)
                if pd.notnull(median_val):
                    if df[col].dtype.name == "Int64":
                        df[col] = df[col].fillna(int(round(median_val)))
                    else:
                        df[col] = df[col].fillna(median_val)
        return df

    # 6. format dates, remove nulls, & remove future dates
    @staticmethod
    def format_dates(df):
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors='coerce')
            df = df[df["date"].notnull() & (df["date"] <= pd.Timestamp(date.today()))]
        return df

    # 7. negative goal values
    @staticmethod
    def validate_goals(df):
        goal_cols = None
        if {"home_team_goal", "away_team_goal"}.issubset(df.columns):
            goal_cols = ("home_team_goal", "away_team_goal")
        elif {"Home Team Goal", "Away Team Goal"}.issubset(df.columns):
            goal_cols = ("Home Team Goal", "Away Team Goal")

        if goal_cols:
            df[goal_cols[0]] = pd.to_numeric(df[goal_cols[0]], errors='coerce')
            df[goal_cols[1]] = pd.to_numeric(df[goal_cols[1]], errors='coerce')
            df = df[(df[goal_cols[0]] >= 0) & (df[goal_cols[1]] >= 0)]
        return df

    # 8. match_score formatting
    @staticmethod
    def create_match_score(df):
        if {"home_team_goal", "away_team_goal"}.issubset(df.columns):
            df["match_score"] = df["home_team_goal"].astype(str) + "-" + df["away_team_goal"].astype(str)
        elif {"Home Team Goal", "Away Team Goal"}.issubset(df.columns):
            df["Match Score"] = df["Home Team Goal"].astype(str) + "-" + df["Away Team Goal"].astype(str)
        return df

    # 9. remove rows if home and away teams are same
    @staticmethod
    def remove_same_team_rows(df):
        if {"home_team", "away_team"}.issubset(df.columns):
            df = df[df["home_team"] != df["away_team"]]
        elif {"home_team_api_id", "away_team_api_id"}.issubset(df.columns):
            df = df[df["home_team_api_id"] != df["away_team_api_id"]]
        elif {"Home Team API ID", "Away Team API ID"}.issubset(df.columns):
            df = df[df["Home Team API ID"] != df["Away Team API ID"]]
        return df

    # 10. invalid value filtering
    @staticmethod
    def filter_invalid_values(df):
        range_x = ["overall_rating", "potential", "crossing", "finishing", "stamina",
                   "head_accuracy", "free_kick_accuracy", "dribbling", "ball_control", "agility", "balance"]
        for col in df.columns:
            if any(key in col for key in range_x):
                df[col] = pd.to_numeric(df[col], errors='coerce')
                df = df[(df[col] >= 0) & (df[col] <= 100)]

        if "height" in df.columns:
            df["height"] = pd.to_numeric(df["height"], errors='coerce')
            df = df[(df["height"] > 0) & (df["height"] <= 250)]

        if "weight" in df.columns:
            df["weight"] = pd.to_numeric(df["weight"], errors='coerce')
            df = df[(df["weight"] > 0) & (df["weight"] <= 200)]

        return df

    # 11. weight conversion from pounds to kgs
    @staticmethod
    def convert_weight(df):
        if "weight" in df.columns:
            df["weight"] = pd.to_numeric(df["weight"], errors='coerce')
            df["weight"] = (df["weight"] * 0.453592).round(2)
        return df

    # 12. age from birthday (new column)
    @staticmethod
    def calculate_age(df):
        if "birthday" in df.columns:
            df["birthday"] = pd.to_datetime(df["birthday"], errors='coerce')
            df["age"] = date.today().year - df["birthday"].dt.year
        return df

    # 13. space between joined words (pascal case)
    @staticmethod
    def split_pascal_case_columns(df):
        new_cols = []
        for col in df.columns:
            col = re.sub(r'(?<!^)([A-Z])', r' \1', col)
            new_cols.append(col)
        df.columns = new_cols
        return df

    # 14. capitalise the names
    @staticmethod
    def capitalize_names(df):
        if "name" in df.columns:
            df["name"] = df["name"].str.title()
        return df

    # 15. merging team long name and short name
    @staticmethod
    def merge_team_names(df):
        if {"team_long_name", "team_short_name"}.issubset(df.columns):
            df["Team Name"] = df["team_long_name"].fillna("").str.strip() + " (" + df["team_short_name"].fillna(
                "").str.strip() + ")"
        return df

    # 16. renaming the column names without underscore
    @staticmethod
    def rename_columns(df):
        df.columns = [col.replace("_", " ").title().replace("Id", "ID").replace("Api", "API").replace("Fifa", "FIFA")
                      for col in df.columns]
        return df

    @staticmethod
    def validate_and_filter_ids(df):
        id_cols = [c for c in df.columns if ("id" in c.lower())]
        for c in id_cols:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        if id_cols:
            for c in id_cols:
                df = df[df[c].isna() | (df[c] > 0)]
        key_sets = [
            {"match_api_id", "home_team_api_id", "away_team_api_id"},
            {"Match API ID", "Home Team API ID", "Away Team API ID"},
            {"player_api_id"},
            {"Player API ID"},
            {"team_api_id"},
            {"Team API ID"},
        ]
        for ks in key_sets:
            ks_present = ks.intersection(df.columns)
            if ks_present:
                df = df.dropna(subset=list(ks_present))
        return df

    @staticmethod
    def reduce_player_attributes_near_duplicates(df, window_days=180):
        date_col = "Date" if "Date" in df.columns else ("date" if "date" in df.columns else None)
        overall_col = "Overall Rating" if "Overall Rating" in df.columns else (
            "overall_rating" if "overall_rating" in df.columns else None)
        player_col = "Player API ID" if "Player API ID" in df.columns else (
            "player_api_id" if "player_api_id" in df.columns else None)
        if not all([date_col, overall_col, player_col]):
            return df

        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df = df[df[date_col].notna()]
        df[overall_col] = pd.to_numeric(df[overall_col], errors="coerce")
        df = df[df[overall_col].notna()]

        df = df.sort_values([player_col, date_col, overall_col])

        min_date_per_player = df.groupby(player_col)[date_col].transform("min")
        delta_days = (df[date_col] - min_date_per_player).dt.days
        df["WindowKey"] = (delta_days // int(window_days)).astype(int)

        df_reduced = df.drop_duplicates(subset=[player_col, "WindowKey"], keep="last")
        df_reduced = df_reduced.drop(columns=["WindowKey"])
        return df_reduced