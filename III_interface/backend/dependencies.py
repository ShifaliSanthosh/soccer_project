from III_interface.backend.neo4j_connector import Neo4jConnector
from utils.logger import get_logger

db = Neo4jConnector()

def get_logger_for(name: str):
    return get_logger(name, log_file=f"{name}.log", log_dir="logs")