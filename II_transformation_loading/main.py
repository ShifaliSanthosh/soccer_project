import os
import pandas as pd
from utils.logger import get_logger
from cleaner import DataCleaner

def main():
    log_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs"))
    saved_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "saved"))
    cleaned_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "cleaned"))
    parquet_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "parquet"))

    os.makedirs(cleaned_folder, exist_ok=True)
    os.makedirs(parquet_folder, exist_ok=True)

    logger = get_logger("cleaning_log", log_file="cleaning_log.log", log_dir=log_dir)
    cleaner = DataCleaner(logger)

    for filename in os.listdir(saved_folder):
        if filename.endswith(".csv"):
            try:
                table_name = os.path.splitext(filename)[0]
                file_path = os.path.join(saved_folder, filename)

                df = pd.read_csv(file_path)
                logger.info(f"Read file: {filename} with {len(df)} rows")

                cleaned_df = cleaner.clean_data(df, table_name)
                if cleaned_df is None:
                    logger.error(f"Cleaning failed for {filename}")
                    continue

                cleaned_csv_path = os.path.join(cleaned_folder, table_name + " cleaned.csv")
                cleaned_df.to_csv(cleaned_csv_path, index=False)
                logger.info(f"Saved cleaned CSV: {cleaned_csv_path}")

                parquet_path = os.path.join(parquet_folder, table_name + " processed.parquet")
                cleaned_df.to_parquet(parquet_path, index=False)
                logger.info(f"Saved Parquet: {parquet_path}")

            except Exception as e:
                logger.error(f"Error processing {filename}: {e}")

if __name__ == "__main__":
    main()