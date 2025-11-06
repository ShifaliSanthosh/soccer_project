from neo4j import GraphDatabase
import os
from utils.logger import get_logger

URL = "bolt://localhost:7687"
USERNAME = "neo4j"
PASSWORD = "admin1234"

def run_queries(file_path, logger):
    try:
        driver = GraphDatabase.driver(URL, auth=(USERNAME, PASSWORD))

        with driver.session() as session:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    queries = f.read().split(';')
                    logger.info(f"Total queries found: {len(queries)}")

                    for query in queries:
                        query = query.strip()
                        if query:
                            try:
                                # Run each query inside a transaction
                                with session.begin_transaction() as tx:
                                    tx.run(query)
                                logger.debug(f"Executing query: {query}")
                                logger.info("Successfully executed query.")
                            except Exception as e:
                                logger.error(f"Failed to execute query: {query}")
                                logger.exception(f"Error executing query: {query}")
            except Exception as e:
                logger.error(f"Failed to read query file: {e}")
    except Exception as e:
        logger.error(f"Failed to connect to Neo4j: {e}")
    finally:
        if 'driver' in locals():
            driver.close()