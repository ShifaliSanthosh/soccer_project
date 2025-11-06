import os
from utils.logger import get_logger
from II_transformation_loading.neo4j_connect import run_queries

def main():
    log_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs"))
    logger = get_logger("neo4j_connect", log_file="neo4j_load.log", log_dir=log_dir)

    query_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "queries.cql"))

    logger.info("Starting Neo4j query execution")
    run_queries(query_file, logger)
    logger.info("Finished Neo4j query execution")

if __name__ == "__main__":
    main()