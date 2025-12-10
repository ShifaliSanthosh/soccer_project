from unittest.mock import patch, MagicMock
from II_transformation_loading import cypher_queries as cq

def test_generate_queries_creates_file(tmp_path):
    logger = MagicMock()
    base_pkg = tmp_path / "pkg"
    cleaned_dir = base_pkg / "data" / "cleaned"
    cleaned_dir.mkdir(parents=True)

    (cleaned_dir / "Country cleaned.csv").write_text(
        "ID,Name\n1,Spain\n", encoding="utf-8"
    )

    with patch("II_transformation_loading.cypher_queries.os.path.dirname",
               side_effect=lambda _p: str(base_pkg / "mod")), \
         patch("II_transformation_loading.cypher_queries.os.path.abspath",
               side_effect=lambda p: p):
        cq.generate_queries(logger)

    out_file = base_pkg / "data" / "queries.cql"
    assert out_file.exists()
    assert out_file.read_text(encoding="utf-8").strip() != ""
