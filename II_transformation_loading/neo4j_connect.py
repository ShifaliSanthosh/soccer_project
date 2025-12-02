from neo4j import GraphDatabase
from typing import cast, LiteralString
import yaml
import os
from dotenv import load_dotenv

load_dotenv()

def get_neo4j_config():
    with open(os.path.join(os.path.dirname(__file__), "..", "config.yaml"), "r") as f:
        cfg = yaml.safe_load(f)
    return cfg["neo4j"]["url"], cfg["neo4j"]["database"]


URL, DATABASE = get_neo4j_config()
USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD")

def run_queries(file_path, logger):
    global driver
    try:
        driver = GraphDatabase.driver(URL, auth=(USERNAME, PASSWORD))

        with driver.session() as session:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    queries = f.read().split(';')
                    logger.info(f"Total queries found: {len(queries)}")

                    for idx, query in enumerate(queries, start=1):
                        query = query.strip()
                        if query:
                            logger.info(f"Executing query {idx}/{len(queries)}: {query[:100]}...")
                            try:
                                with session.begin_transaction() as tx:
                                    result = tx.run(cast(LiteralString,query))
                                    summary = result.consume()

                                logger.info(f"Query {idx} executed successfully.")
                                logger.info(f"Nodes created: {summary.counters.nodes_created}, "
                                            f"Relationships created: {summary.counters.relationships_created}, "
                                            f"Properties set: {summary.counters.properties_set}")
                            except Exception as e:
                                logger.error(f"Failed to execute query {idx}: {query[:100]}...")
                                logger.exception(f"Error: {str(e)}")
            except Exception as e:
                logger.error(f"Failed to read query file: {e}")
    except Exception as e:
        logger.error(f"Failed to connect to Neo4j: {e}")
    finally:
        if 'driver' in locals():
            driver.close()