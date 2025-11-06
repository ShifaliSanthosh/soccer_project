import os
from utils.logger import get_logger
from cypher_queries import generate_queries

def main():
    log_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs"))
    logger = get_logger("query-generation", log_file="queries_log.log", log_dir=log_dir)

    logger.info("Starting query generation process")
    generate_queries(logger)
    logger.info("Query generation completed")


if __name__ == "__main__":
    main()
