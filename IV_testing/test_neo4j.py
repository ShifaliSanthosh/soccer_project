
import os
import io
import yaml
import logging
import tempfile
from unittest.mock import patch, MagicMock
import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CONFIG_PATH = os.path.join(PROJECT_ROOT, "config.yaml")

def _ensure_root_config():
    if not os.path.isfile(CONFIG_PATH):
        cfg = {"neo4j": {"url": "bolt://localhost:7687", "database": "neo4j"}}
        os.makedirs(PROJECT_ROOT, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            yaml.safe_dump(cfg, f)

_ensure_root_config()

from II_transformation_loading.neo4j_connect import run_queries, get_neo4j_config

@pytest.fixture
def logger():
    stream = io.StringIO()
    log = logging.getLogger("neo4j_test_logger")
    log.handlers.clear()
    log.setLevel(logging.INFO)
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))
    log.addHandler(handler)
    log._stream = stream
    return log

@pytest.fixture
def temp_queries_file():
    fd, path = tempfile.mkstemp(suffix=".cypher", text=True)
    os.close(fd)
    content = """
CREATE (n:TestNode {name: 'A'});
CREATE (m:TestNode {name: 'B'})-[:LINKS_TO]->(n);
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip())
    yield path
    try:
        os.remove(path)
    except FileNotFoundError:
        pass

def _make_mock_driver(success=True):
    mock_driver = MagicMock(name="driver")
    mock_session = MagicMock(name="session")
    mock_tx = MagicMock(name="tx")
    mock_result = MagicMock(name="result")
    mock_summary = MagicMock(name="summary")
    mock_counters = MagicMock(name="counters")
    mock_counters.nodes_created = 2
    mock_counters.relationships_created = 1
    mock_counters.properties_set = 2
    mock_summary.counters = mock_counters
    mock_result.consume.return_value = mock_summary
    if success:
        mock_tx.run.return_value = mock_result
    else:
        mock_tx.run.side_effect = Exception("Simulated query failure")
    mock_session.begin_transaction.return_value.__enter__.return_value = mock_tx
    mock_session.begin_transaction.return_value.__exit__.return_value = None
    mock_driver.session.return_value.__enter__.return_value = mock_session
    mock_driver.session.return_value.__exit__.return_value = None
    return mock_driver

@patch("II_transformation_loading.neo4j_connect.GraphDatabase")
def test_run_queries_success(mock_graphdb, temp_queries_file, logger, monkeypatch):
    monkeypatch.setenv("NEO4J_USERNAME", "neo4j")
    monkeypatch.setenv("NEO4J_PASSWORD", "password")
    mock_graphdb.driver.return_value = _make_mock_driver(success=True)
    run_queries(temp_queries_file, logger)
    mock_graphdb.driver.assert_called_once()
    url, db = get_neo4j_config()
    assert url.startswith("bolt://")
    assert db == "neo4j"
    logs = logger._stream.getvalue()
    assert "Total queries found" in logs
    assert "executed successfully" in logs
    assert "Nodes created: 2" in logs
    assert "Relationships created: 1" in logs
    assert "Properties set: 2" in logs

@patch("II_transformation_loading.neo4j_connect.GraphDatabase")
def test_connection_failure(mock_graphdb, temp_queries_file, logger, monkeypatch):
    monkeypatch.setenv("NEO4J_USERNAME", "neo4j")
    monkeypatch.setenv("NEO4J_PASSWORD", "password")
    mock_graphdb.driver.side_effect = Exception("Simulated connection failure")
    run_queries(temp_queries_file, logger)
    logs = logger._stream.getvalue()
    assert "Failed to connect to Neo4j" in logs
    assert "Simulated connection failure" in logs
