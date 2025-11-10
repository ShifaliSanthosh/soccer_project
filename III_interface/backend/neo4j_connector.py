from neo4j import GraphDatabase
from utils.logger import get_logger
from queries import QUERIES

logger = get_logger("neo4j_connect", log_file="neo4j_queries.log", log_dir="logs")

class Neo4jConnector:
    def __init__(self):
        self.driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "admin1234"))
        logger.info("Neo4j driver initialized.")

    def close(self):
        self.driver.close()
        logger.info("Neo4j driver closed.")

    def get_league_by_id(self, ID: int):
        query = "MATCH (l:League {ID: $ID}) RETURN l"
        with self.driver.session() as session:
            result = session.run(query, ID=ID)
            return [dict(record["l"]) for record in result]

    def get_team_by_id(self, ID: int):
        query = "MATCH (t:Team {ID: $ID}) RETURN t"
        with self.driver.session() as session:
            result = session.run(query, ID=ID)
            return [dict(record["t"]) for record in result]