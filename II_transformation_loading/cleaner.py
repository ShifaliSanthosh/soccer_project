from pyspark.sql.types import *
from pyspark.sql.functions import col, to_date, concat_ws, sum, lit, when
from datetime import date, datetime
from II_transformation_loading import select_filter
from II_transformation_loading.select_filter import SelectFilter
from utils.logger import get_logger

class DataCleaner:
    def __init__(self, spark, logger):
        self.spark = spark
        self.logger = logger
        self.filter = SelectFilter()

    def clean_data(self, df, table_name):
        try:
            # 1. for the select-exclude columns
            select_cols = self.filter.get_columns(table_name, df.columns)
            df = df.select(*[c for c in select_cols if c in df.columns])

            # 2. dropping rows if id isn't present
            df = df.filter(col(select_cols[0]).isNotNull())

            # 3. remove duplicate rows
            df = df.dropDuplicates(select_cols)

            # 4. replace nulls with unknown or 0
            for field in df.schema.fields:
                if isinstance(field.dataType, StringType):
                    df = df.withColumn(field.name,
                                       when(col(field.name).isNull(), lit("unknown")).otherwise(col(field.name)))
                elif isinstance(field.dataType, IntegerType):
                    df = df.withColumn(field.name, when(col(field.name).isNull(), lit(0)).otherwise(col(field.name)))

            # 5. drop if more than one column is null
            df = df.na.drop(thresh=len(df.columns) - 1) #thresh sets min no of non-null values

            # 6. format dates, remove nulls, & remove future dates
            if "date" in df.columns:
                df = df.withColumn("date", to_date(col("date")))
                df = df.filter(col("date").isNotNull())
                df = df.filter(col("date")  <= date.today())

            # 7. negative goal values or
            df = df.filter((col("home_team_goal") >= 0) & (col("away_team_goal") >=0))

            # 8. match_score formatting
            df= df.withColumn("match_score", concat_ws("-", col("home_team_goal"), col("away_team_goal")))

            # 9. remove rows if home and away teams are same
            df = df.filter(col("home_team") != col("away_team"))

            # 10. invalid value filtering
            range_x = ["rating", "potential", "stamina"]

            for col_name in df.columns:
                for key in range_x:
                    if key in col_name:
                        df = df.filter((col(col_name) >= 0) & (col(col_name) <= 100))
            return df

        except Exception as e:
            self.logger.error(f"Error cleaning data of {table_name}: {e}")
            return None




