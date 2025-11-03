from extractor import DataExtractor

def main():
    db_path = "data/raw/database.sqlite"
    output = "data/saved"

    extractor = DataExtractor(db_path, output)
    extractor.connect()
    extractor.extract_tables()
    extractor.close()

if __name__ == "__main__":
    main()