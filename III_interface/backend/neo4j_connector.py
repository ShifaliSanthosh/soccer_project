from neo4j import GraphDatabase
from utils.logger import get_logger
from .queries import QUERIES
import os, yaml
from dotenv import load_dotenv

load_dotenv()

def get_neo4j_config() -> str:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    cfg_path = os.path.join(project_root, "config.yaml")
    with open(cfg_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)["neo4j"]["url"]

URL= get_neo4j_config()
USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD")

logger = get_logger("neo4j_connect", log_file="neo4j_queries.log", log_dir="logs")

class Neo4jConnector:
    def __init__(self):
        self.driver = GraphDatabase.driver(URL, auth=(USERNAME, PASSWORD))
        logger.info(f"Neo4j driver initialized for {URL}.")

    def close(self):
        self.driver.close()

    def run_query(self, query_key, parameters= None):
        query = QUERIES.get(query_key)
        if not query:
            logger.error("Query '{}' not found.".format(query_key))
            return []
        logger.info(f"Running query: [{query}] with parameters: {parameters}")
        with self.driver.session() as session:
            try:
                result = session.run(query, parameters or {})
                data = [record.data() for record in result]
                logger.info(f"Query [{query_key}] returned {len(data)} records")
                return data
            except Exception as e:
                logger.exception(f"Query [{query_key}] failed with exception: {e}")
                return []

    def get_summary(self):
        result = self.run_query("summary")
        if not result:
            return None
        return [record["team_summary"] for record in result]

    def get_all_teams(self, page: int = 1, page_size: int = 10):
        skip = (page -1) * page_size
        return self.run_query("all_teams", {"skip": skip, "limit": page_size})

    def get_team_by_id(self, team_api_id):
        result = self.run_query("team_by_api_id", {"team_api_id": team_api_id})
        if not result:
            return None
        record = result[0]  # single row
        return {
            "team": record["t"],
            "team_attributes": record["team_attributes"]
        }

    def get_all_players(self, page: int = 1, page_size: int = 10):
        skip = (page -1) * page_size
        return self.run_query("all_players", {"skip": skip, "limit": page_size})

    def get_player_by_name(self, player_name):
        result = self.run_query("player_by_name", {"player_name": player_name})
        if not result:
            return None
        record = result[0]
        return {
            "player": record["p"],
            "player_attributes": record["player_attributes"]
        }

    def get_all_countries_with_leagues(self):
        result = self.run_query("countries_with_leagues", {})
        return [
            {
                "id": str(record["result"].get("id", "")),
                "country": record["result"]["country"],
                "league": record["result"]["league"]
            }
            for record in result
        ]

    def get_all_matches(self, page: int = 1, page_size: int = 10):
        skip = (page - 1) * page_size
        return self.run_query("all_matches", {"skip": skip, "limit": page_size})

    def get_match_with_team_names(self, match_id: int):
        return self.run_query("match_with_team_names", {"match_id": match_id})