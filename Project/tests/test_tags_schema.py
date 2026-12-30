"""Unit tests for the tags and status part of the schema (mocked connection).

These only check the SQL text and the order of calls. They cannot prove that
MySQL enforces the rules; that is the tester's integration tests.
Save as Project/tests/test_tags_schema.py (same helpers as test_database_schema.py).
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app  # noqa: E402


def normalize(sql):
    """Collapse whitespace so SQL can be compared regardless of formatting."""
    return " ".join(sql.split()).rstrip(";").strip()


def run_initialize_database():
    """Run initialize_database() on a fake connection and return what it executed."""
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    with patch("app.get_connection", return_value=connection):
        app.initialize_database()
    return [normalize(c.args[0]) for c in cursor.execute.call_args_list]


def table_sql(name):
    for statement in run_initialize_database():
        if statement.startswith(f"CREATE TABLE IF NOT EXISTS {name} "):
            return statement
    raise AssertionError(f"no CREATE TABLE statement for {name}")


def test_u_tag_01_tag_tables_created_after_users_and_tasks():
    names = [s.split()[5] for s in run_initialize_database()]
    assert names == ["Users", "ToDoData", "Tags", "TaskTags"]


def test_u_tag_02_tags_table_columns_and_owner():
    sql = table_sql("Tags")
    assert "id INT AUTO_INCREMENT PRIMARY KEY" in sql
    assert "user_id INT NOT NULL" in sql
    assert "name VARCHAR(50) NOT NULL" in sql


def test_u_tag_03_tag_name_is_unique_per_user():
    assert "UNIQUE (user_id, name)" in table_sql("Tags")


def test_u_tag_04_tags_are_deleted_with_their_user():
    sql = table_sql("Tags")
    assert "FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE" in sql


def test_u_tag_05_tags_expose_id_and_owner_pair_for_the_link_table():
    assert "UNIQUE (id, user_id)" in table_sql("Tags")


def test_u_tag_06_link_table_points_at_task_and_tag():
    sql = table_sql("TaskTags")
    assert "PRIMARY KEY (user_id, item, tag_id)" in sql
    assert "FOREIGN KEY (user_id, item) REFERENCES ToDoData(user_id, item) ON DELETE CASCADE" in sql


def test_u_tag_07_link_table_ties_tag_to_same_owner_as_task():
    sql = table_sql("TaskTags")
    assert "FOREIGN KEY (tag_id, user_id) REFERENCES Tags(id, user_id) ON DELETE CASCADE" in sql


def test_u_tag_08_task_status_column_values_and_default():
    sql = table_sql("ToDoData")
    assert (
        "status ENUM('not started', 'in progress', 'finished') "
        "NOT NULL DEFAULT 'not started'" in sql
    )


def test_u_tag_09_task_table_keeps_finished_date_and_drops_type():
    sql = table_sql("ToDoData")
    assert "done DATETIME" in sql
    assert " type " not in sql