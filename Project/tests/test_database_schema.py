import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app  # noqa: E402

SCHEMA_PATH = PROJECT_DIR / "schema.sql"


def normalize(sql):
    """Collapse whitespace so SQL can be compared regardless of formatting."""
    return " ".join(sql.split()).rstrip(";").strip()


def run_initialize_database():
    """Run initialize_database() on a fake connection and return what it executed."""
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    with patch("app.get_connection", return_value=connection):
        app.initialize_database()
    statements = [normalize(c.args[0]) for c in cursor.execute.call_args_list]
    return connection, statements


def test_u_01_creates_users_table_before_tododata():
    _, statements = run_initialize_database()
    assert len(statements) == 4
    assert statements[0].startswith("CREATE TABLE IF NOT EXISTS Users")
    assert statements[1].startswith("CREATE TABLE IF NOT EXISTS ToDoData")


def test_u_02_users_table_columns():
    _, statements = run_initialize_database()
    users_sql = statements[0]
    assert "id INT AUTO_INCREMENT PRIMARY KEY" in users_sql
    assert "username VARCHAR(50) NOT NULL UNIQUE" in users_sql
    assert "password_hash VARCHAR(255) NOT NULL" in users_sql


def test_u_03_tododata_is_linked_to_users():
    _, statements = run_initialize_database()
    todo_sql = statements[1]
    assert "user_id INT NOT NULL" in todo_sql
    assert "PRIMARY KEY (user_id, item)" in todo_sql
    assert "FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE" in todo_sql


def test_u_04_commits_and_closes_connection():
    connection, _ = run_initialize_database()
    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_u_05_closes_connection_even_if_query_fails():
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.execute.side_effect = Exception("db error")
    with patch("app.get_connection", return_value=connection):
        with pytest.raises(Exception, match="db error"):
            app.initialize_database()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()


def test_u_06_schema_sql_matches_initialize_database():
    _, statements = run_initialize_database()
    schema_statements = [
        normalize(part) for part in SCHEMA_PATH.read_text().split(";") if part.strip()
    ]
    assert statements == schema_statements
