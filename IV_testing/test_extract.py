import sys, os, pandas as pd
from unittest.mock import patch, MagicMock
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from I_extraction.extractor import DataExtractor

def has_log(calls,text): return any(text in str(a) for c in calls for a in c)

@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.sqlite3.connect")
def test_connect(mock_connect,mock_logger,tmp_path):
    logger=MagicMock();mock_logger.return_value=logger;mock_connect.return_value=MagicMock()
    ex=DataExtractor("db",str(tmp_path),"logs");ex.connect()
    assert ex.conn and has_log(logger.info.call_args_list,"Database connection established")

@patch("I_extraction.extractor.get_logger")
@patch("I_extraction.extractor.sqlite3.connect",side_effect=Exception("fail"))
def test_connect_fail(mock_connect,mock_logger,tmp_path):
    logger=MagicMock();mock_logger.return_value=logger
    ex=DataExtractor("db",str(tmp_path),"logs");ex.connect()
    assert ex.conn is None and has_log(logger.error.call_args_list,"Failed to connect")

@patch("I_extraction.extractor.get_logger")
def test_get_tables_and_extract(mock_logger,tmp_path):
    logger=MagicMock();mock_logger.return_value=logger
    ex=DataExtractor("db",str(tmp_path),"logs");ex.conn=MagicMock()
    cur=ex.conn.cursor.return_value;cur.fetchall.return_value=[("t1",)]
    assert ex.get_tables()==["t1"]
    with patch("I_extraction.extractor.pd.read_sql",return_value=pd.DataFrame({"c":[1]})):
        ex.extract_tables();assert (tmp_path/"t1.csv").exists()

@patch("I_extraction.extractor.get_logger")
def test_extract_fail_and_close(mock_logger,tmp_path):
    logger=MagicMock();mock_logger.return_value=logger
    ex=DataExtractor("db",str(tmp_path),"logs");ex.conn=MagicMock();ex.get_tables=lambda:["t1"]
    with patch("I_extraction.extractor.pd.read_sql",side_effect=Exception("err")):
        ex.extract_tables();assert has_log(logger.error.call_args_list,"Failed to extract table")
    ex.close();ex.conn.close.assert_called_once()
