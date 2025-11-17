import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
import pytest
import sqlite3
from unittest.mock import patch, MagicMock
from I_extraction.extractor import DataExtractor

# Helper for partial log match
def log_contains(calls, text):
    return any(text in str(call) for call in calls)

# ---- Test: Successful connection ----
@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.os.makedirs")
@patch("I_extraction.extractor.sqlite3.connect")
def test_connect_success(mock_connect, mock_makedirs, mock_logger):
    logger = MagicMock()
    mock_logger.return_value = logger
    mock_connect.return_value = MagicMock()

    extractor = DataExtractor("test.db", "output", "logs")
    extractor.connect()

    assert extractor.conn is not None
    assert log_contains(logger.info.call_args_list, "Database connection established")

# ---- Test: Failed connection ----
@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.os.makedirs")
@patch("I_extraction.extractor.sqlite3.connect", side_effect=Exception("Connection error"))
def test_connect_failure(mock_connect, mock_makedirs, mock_logger):
    logger = MagicMock()
    mock_logger.return_value = logger

    extractor = DataExtractor("bad.db", "output", "logs")
    extractor.connect()

    assert extractor.conn is None
    assert log_contains(logger.error.call_args_list, "Failed to connect")

# ---- Test: Get tables success ----
@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.os.makedirs")
def test_get_tables_success(mock_makedirs, mock_logger):
    logger = MagicMock()
    mock_logger.return_value = logger

    extractor = DataExtractor("test.db", "output", "logs")
    extractor.conn = MagicMock()
    cursor = extractor.conn.cursor.return_value
    cursor.fetchall.return_value = [("table1",), ("table2",)]

    tables = extractor.get_tables()

    assert tables == ["table1", "table2"]
    assert log_contains(logger.info.call_args_list, "Tables found: 2")

# ---- Test: Get tables failure ----
@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.os.makedirs")
def test_get_tables_failure(mock_makedirs, mock_logger):
    logger = MagicMock()
    mock_logger.return_value = logger

    extractor = DataExtractor("test.db", "output", "logs")
    extractor.conn = MagicMock()
    extractor.conn.cursor.side_effect = Exception("Cursor error")

    tables = extractor.get_tables()

    assert tables == []
    assert log_contains(logger.error.call_args_list, "Failed to get tables")

# ---- Test: Extract tables success ----
@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.pd.read_sql")
def test_extract_tables_success(mock_read_sql, mock_logger, tmp_path):
    logger = MagicMock()
    mock_logger.return_value = logger

    output_dir = tmp_path / "output"
    extractor = DataExtractor("test.db", str(output_dir), "logs")
    extractor.conn = MagicMock()
    extractor.get_tables = MagicMock(return_value=["table1"])

    df = pd.DataFrame({"col": [1, 2]})
    mock_read_sql.return_value = df

    extractor.extract_tables()

    saved_file = output_dir / "table1.csv"
    assert saved_file.exists(), f"Expected file {saved_file} to exist"
    assert log_contains(logger.info.call_args_list, "Extracting and Saving table: table1")

# ---- Test: Extract tables failure ----
@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.os.makedirs")
@patch("I_extraction.extractor.pd.read_sql", side_effect=Exception("Read error"))
def test_extract_tables_failure(mock_read_sql, mock_makedirs, mock_logger):
    logger = MagicMock()
    mock_logger.return_value = logger

    extractor = DataExtractor("test.db", "output", "logs")
    extractor.conn = MagicMock()
    extractor.get_tables = MagicMock(return_value=["table1"])

    extractor.extract_tables()

    assert log_contains(logger.error.call_args_list, "Failed to extract table")

# ---- Test: Close connection ----
@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.os.makedirs")
def test_close_connection(mock_makedirs, mock_logger):
    logger = MagicMock()
    mock_logger.return_value = logger

    extractor = DataExtractor("test.db", "output", "logs")
    extractor.conn = MagicMock()

    extractor.close()

    extractor.conn.close.assert_called_once()
    assert log_contains(logger.info.call_args_list, "Database connection closed")