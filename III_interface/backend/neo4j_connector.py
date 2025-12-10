from neo4j import GraphDatabase
from utils.logger import get_logger
from .queries import QUERIES
import os
import yaml
from dotenv import load_dotenv
from typing import Any, Dict, List, Optional
load_dotenv()
def get_neo4j_config() -> str:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    cfg_path = os.path.join(project_root, "config.yaml")
    with open(cfg_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)["neo4j"]["url"]
URL = get_neo4j_config()
USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD")
logger = get_logger("neo4j_connect", log_file="neo4j_queries.log", log_dir="logs")
class Neo4jConnector:
    def __init__(self) -> None:
        self.driver = GraphDatabase.driver(URL, auth=(USERNAME, PASSWORD))
        logger.info(f"Neo4j driver initialized for {URL}.")
    def close(self) -> None:
        self.driver.close()
    def run_query(self, query_key: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        query = QUERIES.get(query_key)
        if not query:
            logger.error(f"Query '{query_key}' not found.")
            return []
        logger.info(f"Running query key='{query_key}' with parameters: {parameters}")
        with self.driver.session() as session:
            try:
                result = session.run(query, parameters or {})
                data = [record.data() for record in result]
                logger.info(f"Query [{query_key}] returned {len(data)} records")
                return data
            except Exception as e:
                logger.exception(f"Query [{query_key}] failed with exception: {e}")
                return []
    def get_summary(self) -> Optional[List[Dict[str, Any]]]:
        result = self.run_query("summary")
        if not result:
            return None
        return [record.get("team_summary") for record in result if "team_summary" in record]
    def get_all_teams(self, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        skip = (page - 1) * page_size
        return self.run_query("all_teams", {"skip": skip, "limit": page_size})
    def get_all_players(self, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        skip = (page - 1) * page_size
        return self.run_query("all_players", {"skip": skip, "limit": page_size})
    def get_player_by_name(self, player_name: str) -> Optional[Dict[str, Any]]:
        result = self.run_query("player_by_name", {"player_name": player_name})
        if not result:
            return None
        record = result[0]
        return {
            "player": record.get("p"),
            "player_attributes": record.get("player_attributes", []),
        }
    def get_all_countries_with_leagues(self) -> List[Dict[str, Any]]:
        result = self.run_query("countries_with_leagues", {})
        return [
            {
                "id": str(record["result"].get("id", "")),
                "country": record["result"]["country"],
                "league": record["result"]["league"],
            }
            for record in result
        ]
    def get_all_matches(self, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        skip = (page - 1) * page_size
        return self.run_query("all_matches", {"skip": skip, "limit": page_size})
    def get_team_by_name(self, team_name: str) -> Optional[Dict[str, Any]]:
        result = self.run_query("team_by_name", {"team_name": team_name})
        if not result:
            return None
        row = result[0]
        return {
            "team": row.get("t"),
            "team_attributes": row.get("team_attributes", []),
        }
    def get_match_by_teams_with_details(self, home_team: str, away_team: str) -> List[Dict[str, Any]]:
        result = self.run_query(
            "match_by_teams_with_details",
            {"home_team": home_team, "away_team": away_team}
        )
        if not result:
            return []
        return [r["result"] for r in result]