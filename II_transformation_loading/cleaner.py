import pandas as pd
from datetime import date
from II_transformation_loading.select_filter import SelectFilter

class DataCleaner:
    def __init__(self, logger):
        self.logger = logger
        self.filter = SelectFilter()

    def clean_data(self, df, table_name):
        try:
            # 1. select-exclude columns
            select_cols = self.filter.get_columns(table_name, df.columns)
            df = df[[c for c in select_cols if c in df.columns]]

            # 2. dropping rows if id isn't present
            df = df[df[select_cols[0]].notnull()]

            # 3. remove duplicate rows
            df = df.drop_duplicates(subset=select_cols)

            # 4. replace nulls with 0
            for col_name in df.columns:
                if df[col_name].dtype == 'object':
                    df[col_name] = df[col_name].fillna("unknown")
                elif pd.api.types.is_integer_dtype(df[col_name]):
                    df[col_name] = df[col_name].fillna(0)

            # 5. drop if more than one column is null
            df = df.dropna(thresh=len(df.columns) - 3)  # thresh sets min no of non-null values

            # 6. format dates, remove nulls, & remove future dates
            if "date" in df.columns or "birthday" in df.columns:
                if "date" in df.columns:
                    df["date"] = pd.to_datetime(df["date"], errors='coerce')
                    df = df[df["date"].notnull()]
                    df = df[df["date"] <= pd.Timestamp(date.today())]

            # 7. negative goal values
            if "home_team_goal" in df.columns and "away_team_goal" in df.columns:
                df = df[(df["home_team_goal"] >= 0) & (df["away_team_goal"] >= 0)]

            # 8. match_score formatting
            if "home_team_goal" in df.columns and "away_team_goal" in df.columns:
                df["match_score"] = df["home_team_goal"].astype(str) + "-" + df["away_team_goal"].astype(str)

            # 9. remove rows if home and away teams are same
            if "home_team" in df.columns and "away_team" in df.columns:
                df = df[df["home_team"] != df["away_team"]]

            # 10. invalid value filtering
            range_x = ["overall_rating", "potential", "crossing", "finishing", "stamina",
                       "head_accuracy", "free_kick_accuracy", "dribbling", "ball_control", "agility", "balance"]
            for col_name in df.columns:
                for key in range_x:
                    if key in col_name:
                        df = df[(df[col_name] >= 0) & (df[col_name] <= 100)]

            # 11. weight conversion from pounds to kgs
            if "weight" in df.columns:
                df["weight"] = round(df["weight"].astype(float) * 0.453592, 2)

            # 12. age from birthday (new column)
            if "birthday" in df.columns:
                df["birthday"] = pd.to_datetime(df["birthday"], errors='coerce')
                df["age"] = date.today().year - df["birthday"].dt.year

            # 13. capitalise the names
            if "name" in df.columns:
                df["name"] = df["name"].str.title()

            # 14. merging team long name and short name
            if "team_long_name" in df.columns and "team_short_name" in df.columns:
                df["Team Name"] = df["team_long_name"].fillna("").str.strip() + " (" + df["team_short_name"].fillna(
                    "").str.strip() + ")"

            # 15. renaming the column names without underscore
            df.columns = [
                col_name.replace("_", " ").title().replace("Id", "ID").replace("Api", "API").replace("Fifa", "FIFA")
                for col_name in df.columns]

            # 16. only 3 recent entries in Player_Attributes since the data is huge (184K rows)
            if table_name == "Player_Attributes" and "Player API ID" in df.columns and "Date" in df.columns:
                self.logger.info(f"Before filtering Player_Attributes: {len(df)} rows")
                self.logger.info(f"Unique Player API IDs: {df['Player API ID'].nunique()}")
                df["Date"] = pd.to_datetime(df["Date"], errors='coerce')
                df.sort_values(by=["Player API ID", "Date"], ascending=[True, False], inplace=True)
                df = df.groupby("Player API ID").head(3).reset_index(drop=True)
                self.logger.info(f"After filtering Player_Attributes: {len(df)} rows")

            return df

        except Exception as e:
            self.logger.error(f"Error cleaning data of {table_name}: {e}")
            return None