from extractor import DataExtractor
import os

def main():
    db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "raw", "database.sqlite"))
    output = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "saved"))
    log_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs"))

    extractor = DataExtractor(db_path, output, log_dir)
    extractor.connect()
    extractor.extract_tables()
    extractor.close()

if __name__ == "__main__":
    main()