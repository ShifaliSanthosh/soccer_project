import pandas as pd
from datetime import date
from II_transformation_loading.select_filter import SelectFilter
import os
import re

TEAM_CLEANED_CSV    = "Team cleaned.csv"
TEAMS_CLEANED_CSV   = "Teams cleaned.csv"
PLAYERS_CLEANED_CSV = "Players cleaned.csv"
PLAYER_CLEANED_CSV  = "Player cleaned.csv"

COL_PLAYER_API_ID     = "player_api_id"
COL_TEAM_API_ID       = "team_api_id"
COL_DATE              = "date"
COL_HOME_TEAM_API_ID  = "home_team_api_id"
COL_AWAY_TEAM_API_ID  = "away_team_api_id"
COL_HOME_TEAM_GOAL    = "home_team_goal"
COL_AWAY_TEAM_GOAL    = "away_team_goal"
COL_MATCH_API_ID      = "match_api_id"

ALIASES = {
    "PLAYER_ID":      (COL_PLAYER_API_ID,),
    "TEAM_ID":        (COL_TEAM_API_ID,),
    "DATE":           (COL_DATE,),
    "HOME_TEAM_ID":   (COL_HOME_TEAM_API_ID,),
    "AWAY_TEAM_ID":   (COL_AWAY_TEAM_API_ID,),
    "GOAL_HOME":      (COL_HOME_TEAM_GOAL,),
    "GOAL_AWAY":      (COL_AWAY_TEAM_GOAL,),
    "MATCH_ID":       (COL_MATCH_API_ID,),
}

GOAL_ALIAS_SETS = [
    (COL_HOME_TEAM_GOAL, COL_AWAY_TEAM_GOAL),
]

HOME_AWAY_ALIAS_SETS = [
    (COL_HOME_TEAM_API_ID, COL_AWAY_TEAM_API_ID),
    ("home_team", "away_team"),
]

RATING_KEYS = (
    "overall_rating", "potential", "crossing", "finishing", "stamina",
    "head_accuracy", "free_kick_accuracy", "dribbling", "ball_control", "agility", "balance"
)

ID_ALIAS_SETS = [
    {COL_MATCH_API_ID, COL_HOME_TEAM_API_ID, COL_AWAY_TEAM_API_ID},
    {COL_PLAYER_API_ID},
    {COL_TEAM_API_ID},
]

def find_col(df, *names):
    for n in names:
        if n in df.columns:
            return n
    return None

def col(df: pd.DataFrame, key: str):
    return find_col(df, *ALIASES.get(key, ()))

def to_num(df: pd.DataFrame, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

class DataCleaner:
    def __init__(self, logger):
        self.logger = logger
        self.filter = SelectFilter()
        self.duplicates_count = 0

    def _log(self, level, msg):
        fn = getattr(self.logger, level, None)
        if fn:
            fn(msg)

    @staticmethod
    def _read_csv(paths):
        for p in paths:
            if os.path.exists(p):
                return pd.read_csv(p), p
        return None, None

    def _cascade_single(self, df: pd.DataFrame, ref: pd.DataFrame, df_key: str, ref_key: str, source_name: str, label_for_log: str):
        df_col  = col(df, df_key)
        ref_col = col(ref, ref_key)
        if not df_col or not ref_col:
            return df

        before_rows, before_unique = len(df), df[df_col].nunique()
        to_num(df, [df_col])
        to_num(ref, [ref_col])

        valid = ref[[ref_col]].dropna().drop_duplicates().rename(columns={ref_col: df_col})
        out = df.merge(valid, on=df_col, how="inner")

        after_rows, after_unique = len(out), out[df_col].nunique()
        self._log("info", f"Cascade {label_for_log} using {os.path.basename(source_name)}: rows {before_rows}->{after_rows}, unique {df_col} {before_unique}->{after_unique}")
        return out

    def _cascade_match(self, df: pd.DataFrame, ref: pd.DataFrame, source_name: str):
        home = col(df, "HOME_TEAM_ID")
        away = col(df, "AWAY_TEAM_ID")
        ref_team_id = col(ref, "TEAM_ID")
        if not home or not away or not ref_team_id:
            self._log("info", f"Cascade Match skipped: columns not found (home={home}, away={away}, ref_team_id={ref_team_id})")
            return df

        before_rows = len(df)
        to_num(df, [home, away])
        to_num(ref, [ref_team_id])

        valid = ref[[ref_team_id]].dropna().drop_duplicates()

        out = df.merge(valid.rename(columns={ref_team_id: home}), on=home, how="inner")
        out = out.merge(valid.rename(columns={ref_team_id: away}), on=away, how="inner")

        self._log("info", f"Cascade Match using {os.path.basename(source_name)}: rows {before_rows}->{len(out)}")
        return out

    def _cascade(self, df: pd.DataFrame, table: str):
        try:
            base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "cleaned"))

            if table == "Team_Attributes":
                ref, path = self._read_csv([os.path.join(base, TEAM_CLEANED_CSV)])
                return self._cascade_single(df, ref, "TEAM_ID", "TEAM_ID", path, "Team_Attributes") if ref is not None else df

            if table == "Player_Attributes":
                ref, path = self._read_csv([os.path.join(base, PLAYERS_CLEANED_CSV), os.path.join(base, PLAYER_CLEANED_CSV)])
                return self._cascade_single(df, ref, "PLAYER_ID", "PLAYER_ID", path, "Player_Attributes") if ref is not None else df

            if table == "Match":
                ref, path = self._read_csv([os.path.join(base, TEAM_CLEANED_CSV), os.path.join(base, TEAMS_CLEANED_CSV)])
                return self._cascade_match(df, ref, path) if ref is not None else df

            return df
        except Exception as e:
            self._log("warning", f"Cascade step skipped: {e}")
            return df

    def clean_data(self, df, table):
        try:
            df = self.select_filter_columns(df, table)
            df = self.nulls_and_duplicates(df)                # refactored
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
            df = self.reduce_player_attributes_near_duplicates(df, window_days=180)
            df = self._cascade(df, table)
            self.rename_columns(df)
            return df
        except Exception as e:
            self._log("error", f"Error cleaning data of {table}: {e}")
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

    # 3 - 4. remove duplicates & impute nulls (refactored; snake_case only)
    def nulls_and_duplicates(self, df):
        self.duplicates_count = df.duplicated().sum()
        if getattr(self.logger, "info", None):
            self.logger.info(f"Found {self.duplicates_count} duplicate rows")
        df = df.drop_duplicates()

        def _impute_numeric(series: pd.Series) -> pd.Series:
            s = pd.to_numeric(series, errors="coerce")
            if pd.api.types.is_integer_dtype(s):
                s = s.astype("Int64")
            med = s.median(skipna=True)
            if pd.notnull(med):
                s = s.fillna(int(round(med)) if s.dtype.name == "Int64" else med)
            return s

        for c in df.columns:
            s = df[c]
            if s.dtype == "object":
                df[c] = s.fillna("unknown")
            else:
                df[c] = _impute_numeric(s)
        return df

    # 6. format dates, remove nulls, & remove future dates (snake_case)
    @staticmethod
    def format_dates(df):
        if COL_DATE in df.columns:
            df[COL_DATE] = pd.to_datetime(df[COL_DATE], errors='coerce')
            df = df[df[COL_DATE].notnull() & (df[COL_DATE] <= pd.Timestamp(date.today()))]
        return df

    # 7. negative goal values (snake_case)
    @staticmethod
    def validate_goals(df):
        goal_cols = None
        for g1, g2 in GOAL_ALIAS_SETS:
            if {g1, g2}.issubset(df.columns):
                goal_cols = (g1, g2)
                break
        if goal_cols:
            df[goal_cols[0]] = pd.to_numeric(df[goal_cols[0]], errors='coerce')
            df[goal_cols[1]] = pd.to_numeric(df[goal_cols[1]], errors='coerce')
            df = df[(df[goal_cols[0]] >= 0) & (df[goal_cols[1]] >= 0)]
        return df

    # 8. match_score formatting (snake_case)
    @staticmethod
    def create_match_score(df):
        for g1, g2 in GOAL_ALIAS_SETS:
            if {g1, g2}.issubset(df.columns):
                df["match_score"] = df[g1].astype(str) + "-" + df[g2].astype(str)
                break
        return df

    # 9. remove rows if home and away teams are same (snake_case)
    @staticmethod
    def remove_same_team_rows(df):
        for h, a in HOME_AWAY_ALIAS_SETS:
            if {h, a}.issubset(df.columns):
                df = df[df[h] != df[a]]
                break
        return df

    # 10. invalid value filtering (snake_case)
    @staticmethod
    def filter_invalid_values(df):
        for col in df.columns:
            if any(key in col for key in RATING_KEYS):
                df[col] = pd.to_numeric(df[col], errors='coerce')
                df = df[(df[col] >= 0) & (df[col] <= 100)]
        if "height" in df.columns:
            df["height"] = pd.to_numeric(df["height"], errors='coerce')
            df = df[(df["height"] > 0) & (df["height"] <= 250)]
        if "weight" in df.columns:
            df["weight"] = pd.to_numeric(df["weight"], errors='coerce')
            df = df[(df["weight"] > 0) & (df["weight"] <= 200)]
        return df

    # 11. weight conversion from pounds to kgs (snake_case)
    @staticmethod
    def convert_weight(df):
        if "weight" in df.columns:
            df["weight"] = pd.to_numeric(df["weight"], errors='coerce')
            df["weight"] = (df["weight"] * 0.453592).round(2)
        return df

    # 12. age from birthday (snake_case)
    @staticmethod
    def calculate_age(df):
        if "birthday" in df.columns:
            df["birthday"] = pd.to_datetime(df["birthday"], errors='coerce')
            df["age"] = date.today().year - df["birthday"].dt.year
        return df

    # 13. space between joined words (pascal case -> mostly no-op in snake_case)
    @staticmethod
    def split_pascal_case_columns(df):
        df.columns = [re.sub(r'(?<!^)([A-Z])', r' \1', col) for col in df.columns]
        return df

    # 14. capitalise the names (snake_case)
    @staticmethod
    def capitalize_names(df):
        if "name" in df.columns:
            df["name"] = df["name"].str.title()
        return df

    # 15. merge team long name and short name (snake_case)
    @staticmethod
    def merge_team_names(df):
        if {"team_long_name", "team_short_name"}.issubset(df.columns):
            df["team_name"] = (
                df["team_long_name"].fillna("").str.strip()
                + " (" + df["team_short_name"].fillna("").str.strip() + ")"
            )
        return df

    # 16. validate & filter ids (snake_case; fixed | operator)
    @staticmethod
    def validate_and_filter_ids(df):
        id_cols = [c for c in df.columns if ("id" in c.lower())]
        for c in id_cols:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        if id_cols:
            # Keep rows where each id column is either NaN or > 0
            for c in id_cols:
                df = df[df[c].isna() | (df[c] > 0)]
        for ks in ID_ALIAS_SETS:
            ks_present = ks.intersection(df.columns)
            if ks_present:
                df = df.dropna(subset=list(ks_present))
        return df

    # 17. reduce near-duplicate player_attributes (snake_case; refactored)
    @staticmethod
    def reduce_player_attributes_near_duplicates(df, window_days=180):
        date_col    = COL_DATE
        overall_col = "overall_rating"
        player_col  = COL_PLAYER_API_ID

        if not all(col in df.columns for col in [date_col, overall_col, player_col]):
            return df

        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df = df[df[date_col].notna()]

        df[overall_col] = pd.to_numeric(df[overall_col], errors="coerce")
        df = df[df[overall_col].notna()]

        df = df.sort_values([player_col, date_col, overall_col])

        min_date_per_player = df.groupby(player_col)[date_col].transform("min")
        delta_days = (df[date_col] - min_date_per_player).dt.days
        df["window_key"] = (delta_days // int(window_days)).astype(int)

        df_reduced = df.drop_duplicates(subset=[player_col, "window_key"], keep="last")
        df_reduced = df_reduced.drop(columns=["window_key"])
        return df_reduced

    # 18. FINAL: rename columns (underscore removal & title-case) — LAST STEP
    @staticmethod
    def rename_columns(df):
        df.columns = [
            col.replace("_", " ").title()
               .replace("Id", "ID")
               .replace("Api", "API")
               .replace("Fifa", "FIFA")
            for col in df.columns
        ]
