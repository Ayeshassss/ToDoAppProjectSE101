# Unit tests for deleting a task on the Manage Tasks page (issue 28)
#
# No database is used. Each layer is tested on its own, with the layer below it mocked:
#   todo.delete                  -> db._delete_task is mocked
#   db._delete_task              -> the connection and cursor are mocked
#   deleteTaskForm               -> no database involved at all
#   the /delete route            -> todo's delete() and the user lookup are mocked

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pymysql
import pytest
from werkzeug.datastructures import MultiDict

# Add the src directory to Python's import path.
PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as flask_app
import db
import todo


# --------------------------------------------------
# Fixtures and helper functions
# --------------------------------------------------

@pytest.fixture(autouse=True)
def configure_testing():
    flask_app.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=False,
    )


@pytest.fixture
def client():
    with flask_app.app.test_client() as client:
        yield client


@pytest.fixture
def delete_mock(monkeypatch):
    """Replace the delete() that the /delete route calls, so nothing touches a database."""
    mock = MagicMock()
    monkeypatch.setattr(flask_app, "delete", mock)
    return mock


def log_in(client, monkeypatch, user_id=1):
    """Pretend user `user_id` is logged in (the user lookup is mocked)."""
    connection = MagicMock()
    connection.cursor.return_value.fetchone.return_value = {
        "id": user_id, "username": "testuser", "password_hash": "hash",
    }
    monkeypatch.setattr(flask_app, "get_connection", lambda: connection)

    with client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def make_form(**fields):
    """Build the delete-task form from submitted fields, returning (form, is_valid)."""
    with flask_app.app.test_request_context(method="POST"):
        form = flask_app.deleteTaskForm(formdata=MultiDict(fields), meta={"csrf": False})
        return form, form.validate()


def mock_db(monkeypatch, rowcount=1):
    """Mock the connection used by db._delete_task. Returns (connection, cursor)."""
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.rowcount = rowcount
    monkeypatch.setattr(db, "get_connection", lambda: connection)
    return connection, cursor


# --------------------------------------------------
# todo.delete
# --------------------------------------------------

def test_u_del_01_delete_passes_the_user_and_name_to_the_database_layer(monkeypatch):
    remove = MagicMock(return_value=True)
    monkeypatch.setattr(todo, "_delete_task", remove)

    assert todo.delete(7, "Essay") is None

    remove.assert_called_once_with(7, "Essay")


def test_u_del_02_delete_turns_a_missing_task_into_a_message_pointing_to_add(monkeypatch):
    monkeypatch.setattr(todo, "_delete_task", MagicMock(return_value=False))

    with pytest.raises(ValueError) as error:
        todo.delete(1, "Homework")

    assert "'Homework' does not exist" in str(error.value)
    assert "add" in str(error.value)


# --------------------------------------------------
# db._delete_task (mocked connection)
# --------------------------------------------------

def test_u_del_03_delete_task_removes_only_that_users_task_with_bound_parameters(monkeypatch):
    connection, cursor = mock_db(monkeypatch, rowcount=1)
    hostile = "x'); DROP TABLE ToDoData;--"

    assert db._delete_task(5, hostile) is True

    cursor.execute.assert_called_once()
    sql, params = cursor.execute.call_args.args
    assert "DELETE FROM ToDoData" in sql
    assert "user_id = %s" in sql and "item = %s" in sql  # never by name alone
    assert params == (5, hostile)

    # The value travels as a parameter and never inside the SQL text (SQL injection, Q5).
    assert "DROP TABLE" not in sql

    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()
    connection.close.assert_called_once()


def test_u_del_04_delete_task_reports_false_when_the_user_has_no_such_task(monkeypatch):
    connection, cursor = mock_db(monkeypatch, rowcount=0)

    assert db._delete_task(5, "Essay") is False

    connection.close.assert_called_once()


def test_u_del_05_delete_task_rolls_back_and_closes_when_the_statement_fails(monkeypatch):
    connection, cursor = mock_db(monkeypatch)
    cursor.execute.side_effect = pymysql.err.OperationalError(2013, "Lost connection")

    with pytest.raises(pymysql.err.OperationalError):
        db._delete_task(5, "Essay")

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()


# --------------------------------------------------
# deleteTaskForm validation (no database)
# --------------------------------------------------

def test_u_del_06_form_accepts_a_task_name():
    form, valid = make_form(task_delete="Homework")

    assert valid
    assert form.task_delete.data == "Homework"


def test_u_del_07_form_names_the_missing_task_name():
    for fields in [{}, {"task_delete": ""}, {"task_delete": "     "}]:
        form, valid = make_form(**fields)
        assert not valid
        assert "Task name is required." in form.task_delete.errors


def test_u_del_08_form_limits_the_name_to_255_characters():
    _, valid = make_form(task_delete="x" * 255)
    assert valid

    form, valid = make_form(task_delete="x" * 256)
    assert not valid and form.task_delete.errors


# --------------------------------------------------
# /delete route (delete() and the user lookup are mocked)
# --------------------------------------------------

def test_u_del_09_route_deletes_the_task_for_the_logged_in_user_and_redirects(
    client, monkeypatch, delete_mock
):
    log_in(client, monkeypatch, user_id=42)

    response = client.post("/delete", data={"task_delete": "  Essay  "})

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/manage-tasks")
    delete_mock.assert_called_once_with(42, "Essay")
    with client.session_transaction() as session:
        assert ("message", "Task deleted successfully!") in session["_flashes"]


def test_u_del_10_route_shows_the_does_not_exist_message_on_the_page(client, monkeypatch, delete_mock):
    log_in(client, monkeypatch)
    delete_mock.side_effect = ValueError(
        "The task 'Homework' does not exist. You can create it using add instead.")

    response = client.post("/delete", data={"task_delete": "Homework"})

    assert response.status_code == 200  # shown again, not redirected
    assert b"does not exist" in response.data


def test_u_del_11_route_shows_a_database_error_message_instead_of_crashing(
    client, monkeypatch, delete_mock
):
    log_in(client, monkeypatch)
    delete_mock.side_effect = pymysql.err.OperationalError(2003, "Can't connect to MySQL server")

    response = client.post("/delete", data={"task_delete": "Homework"})

    assert response.status_code == 200  # a message, not a stack trace
    assert b"Database error encountered. Nothing was deleted" in response.data


def test_u_del_12_route_does_not_call_delete_for_a_blank_name(client, monkeypatch, delete_mock):
    log_in(client, monkeypatch)

    response = client.post("/delete", data={"task_delete": "   "})

    delete_mock.assert_not_called()
    assert response.status_code == 200
    assert b"Task name is required." in response.data


def test_u_del_13_route_shows_markup_in_a_message_as_text(client, monkeypatch, delete_mock):
    log_in(client, monkeypatch)
    delete_mock.side_effect = ValueError("The task '<script>alert(1)</script>' does not exist.")

    response = client.post("/delete", data={"task_delete": "<script>alert(1)</script>"})

    assert b"<script>alert(1)</script>" not in response.data
    assert b"&lt;script&gt;" in response.data


def test_u_del_14_route_is_refused_when_logged_out(client, delete_mock):
    response = client.post("/delete", data={"task_delete": "Homework"})

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
    delete_mock.assert_not_called()


def test_u_del_15_page_delete_form_posts_to_the_delete_route(client, monkeypatch):
    log_in(client, monkeypatch)

    page = client.get("/manage-tasks").data

    assert b'action="/delete"' in page