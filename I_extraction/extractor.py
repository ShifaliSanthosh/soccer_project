import sqlite3
import pandas as pd
import os
from utils.logger import get_logger  #centralising the logging function

class DataExtractor:
    def __init__(self, db_path, output, log_dir):
        self.db_path = db_path
        self.output = output
        self.conn = None

        self.logger = get_logger("Extractor", log_file = "extraction_log.log", log_dir = log_dir)
        os.makedirs(output, exist_ok=True)

    def connect(self):
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.logger.info("Database connection established")
        except Exception as e:
            self.logger.error(f"Failed to connect: {e}")

    def get_tables(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            # use of for loop: to give output as strings and not as tuples (immutable)
            # sqlite_master: each row has just one column -> table_name
            self.logger.info(f"Tables found: {len(tables)}")
            return tables
        except Exception as e:
            self.logger.error(f"Failed to get tables: {e}")
            return []

    def extract_tables(self):
        tables = self.get_tables()
        for table in tables:
            try:
                df = pd.read_sql(f"SELECT * FROM {table}", con=self.conn)
                each_output = os.path.join(self.output, f"{table}.csv")
                df.to_csv(each_output, index=False)
                self.logger.info(f"Extracting and Saving table: {table}")
            except Exception as e:
                self.logger.error(f"Failed to extract table: {e}")

    def close(self):
        if self.conn:
            self.conn.close()
            self.logger.info("Database connection closed")