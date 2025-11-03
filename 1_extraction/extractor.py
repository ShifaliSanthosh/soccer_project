import sqlite3
import pandas as pd
import os
import logging

class DataExtractor:
    def __init__(self, db_path, output):
        self.db_path = db_path
        self.output = output
        self.conn = None

        logging.basicConfig(filename = os.path.join(output, "extraction_log"), level =logging.INFO, format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

    def connect(self):
        try:
            self.conn = sqlite3.connect(self.db_path)
            logging.info("Database connection established")
        except Exception as e:
            logging.error(f"Failed to connect: {e}")

    def get_tables(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            # use of for loop: to give output as strings and not as tuples (immutable)
            # sqlite_master: each row has just one column -> table_name
            logging.info(f"Tables found: {len(tables)}")
            return tables
        except Exception as e:
            logging.error(f"Failed to get tables: {e}")
            return []

    def extract_tables(self):
        tables = self.get_tables()
        for table in tables:
            try:
                df = pd.read_sql(f"SELECT * FROM {table}", con=self.conn)
                each_output = os.path.join(self.output, f"{table}.csv")
                logging.info(f"Extracting and Saving table: {table}")
            except Exception as e:
                logging.error(f"Failed to extract table: {e}")

    def close(self):
        if self.conn:
            self.conn.close()
            logging.info("Database connection closed")
