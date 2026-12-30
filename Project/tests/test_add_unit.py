# Unit tests for US5 Add task (UC3)
#
# No database is used. Each layer is tested on its own, with the layer below it mocked:
#   todo.parse_tags / todo.add   -> db._insert_task is mocked
#   db._insert_task              -> the connection and cursor are mocked
#   addTaskForm                  -> no database involved at all
#   the /add route               -> todo's add() and the user lookup are mocked

import sys
from datetime import date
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
def add_mock(monkeypatch):
    """Replace the add() that the /add route calls, so nothing touches a database."""
    mock = MagicMock()
    monkeypatch.setattr(flask_app, "add", mock)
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
    """Build the add-task form from submitted fields, returning (form, is_valid)."""
    with flask_app.app.test_request_context(method="POST"):
        form = flask_app.addTaskForm(formdata=MultiDict(fields), meta={"csrf": False})
        return form, form.validate()


def mock_db(monkeypatch):
    """Mock the connection used by db._insert_task. Returns (connection, cursor)."""
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    monkeypatch.setattr(db, "get_connection", lambda: connection)
    return connection, cursor


# --------------------------------------------------
# todo.parse_tags and todo.add
# --------------------------------------------------

def test_u_add_01_parse_tags_trims_drops_blanks_and_repeats():
    assert todo.parse_tags(" work ,home,, ,  school ") == ["work", "home", "school"]
    assert todo.parse_tags("Work, work, WORK, home") == ["Work", "home"]
    for empty in ["", "   ", ",,,", None]:
        assert todo.parse_tags(empty) == []


def test_u_add_02_add_passes_every_value_to_the_insert(monkeypatch):
    insert = MagicMock()
    monkeypatch.setattr(todo, "_insert_task", insert)

    todo.add(7, "Essay", date(2026, 11, 20), date(2026, 12, 1), "in progress", ["school"])

    insert.assert_called_once_with(
        7, "Essay", date(2026, 11, 20), date(2026, 12, 1), "in progress", ["school"]
    )


def test_u_add_03_add_turns_a_duplicate_key_error_into_a_message_pointing_to_update(monkeypatch):
    monkeypatch.setattr(todo, "_insert_task", MagicMock(
        side_effect=pymysql.err.IntegrityError(1062, "Duplicate entry")))

    with pytest.raises(ValueError) as error:
        todo.add(1, "Homework", None, date(2026, 12, 1), "not started", [])

    assert "'Homework' already exists" in str(error.value)
    assert "update" in str(error.value)

    # Any other integrity error (here: no such user) is not disguised as a duplicate.
    monkeypatch.setattr(todo, "_insert_task", MagicMock(
        side_effect=pymysql.err.IntegrityError(1452, "Cannot add or update a child row")))

    with pytest.raises(pymysql.err.IntegrityError):
        todo.add(1, "Homework", None, date(2026, 12, 1), "not started", [])


# --------------------------------------------------
# db._insert_task (mocked connection)
# --------------------------------------------------

def test_u_add_04_insert_task_runs_task_then_tag_statements_with_bound_parameters(monkeypatch):
    connection, cursor = mock_db(monkeypatch)
    hostile = "x'); DROP TABLE ToDoData;--"

    db._insert_task(5, hostile, None, date(2026, 12, 1), "not started", ["school", "urgent"])

    calls = [(c.args[0], c.args[1]) for c in cursor.execute.call_args_list]
    assert len(calls) == 5  # the task, then a Tags insert and a TaskTags insert per tag

    assert "INSERT INTO ToDoData" in calls[0][0]
    assert calls[0][1] == (hostile, None, date(2026, 12, 1), "not started", 5)
    assert "INSERT INTO Tags" in calls[1][0] and calls[1][1] == (5, "school")
    assert "INSERT INTO TaskTags" in calls[2][0] and calls[2][1] == (5, hostile, 5, "school")
    assert "INSERT INTO Tags" in calls[3][0] and calls[3][1] == (5, "urgent")
    assert "INSERT INTO TaskTags" in calls[4][0] and calls[4][1] == (5, hostile, 5, "urgent")

    # Values travel as parameters and never inside the SQL text (SQL injection, Q5).
    assert all("DROP TABLE" not in sql for sql, _ in calls)

    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()
    connection.close.assert_called_once()


def test_u_add_05_insert_task_rolls_back_and_closes_when_a_statement_fails(monkeypatch):
    connection, cursor = mock_db(monkeypatch)
    # The task insert works, then the first tag insert fails.
    cursor.execute.side_effect = [None, pymysql.err.OperationalError(2013, "Lost connection")]

    with pytest.raises(pymysql.err.OperationalError):
        db._insert_task(5, "Essay", None, date(2026, 12, 1), "not started", ["school"])

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()  # nothing is saved, not even the task
    connection.close.assert_called_once()


# --------------------------------------------------
# addTaskForm validation (no database)
# --------------------------------------------------

def test_u_add_06_form_accepts_name_and_due_date_and_fills_the_defaults():
    form, valid = make_form(task_add="Homework", due_add="2026-12-01")

    assert valid
    assert form.due_add.data == date(2026, 12, 1)
    assert form.start_add.data is None
    assert form.status_add.data == "not started"


def test_u_add_07_form_names_the_missing_required_field():
    for fields, field, message in [
        ({"due_add": "2026-12-01"}, "task_add", "Task name is required."),
        ({"task_add": "     ", "due_add": "2026-12-01"}, "task_add", "Task name is required."),
        ({"task_add": "Homework"}, "due_add", "Due date is required."),
        ({"task_add": "Homework", "due_add": ""}, "due_add", "Due date is required."),
    ]:
        form, valid = make_form(**fields)
        assert not valid
        assert message in getattr(form, field).errors


def test_u_add_08_form_checks_the_date_format_and_that_due_is_not_before_start():
    for bad in ["25/12/2026", "12-25-2026", "2026-13-45", "2026/12/01", "tomorrow"]:
        form, valid = make_form(task_add="Homework", due_add=bad)
        assert not valid
        assert form.due_add.errors == ["Dates must be in YYYY-MM-DD format."]  # not "required"

    form, valid = make_form(task_add="Homework", start_add="25/12/2026", due_add="2026-12-01")
    assert form.start_add.errors == ["Dates must be in YYYY-MM-DD format."]

    form, valid = make_form(task_add="Essay", start_add="2026-12-05", due_add="2026-12-01")
    assert not valid
    assert "The due date cannot be before the start date." in form.due_add.errors

    _, valid = make_form(task_add="Essay", start_add="2026-12-01", due_add="2026-12-01")
    assert valid  # the same day is fine


def test_u_add_09_form_limits_status_name_length_and_tag_length():
    for status in ["finished", "done", ""]:
        form, valid = make_form(task_add="Homework", due_add="2026-12-01", status_add=status)
        assert not valid and form.status_add.errors

    form, valid = make_form(task_add="x" * 256, due_add="2026-12-01")
    assert not valid and form.task_add.errors

    form, valid = make_form(task_add="Homework", due_add="2026-12-01", tags_add="ok, " + "t" * 26)
    assert not valid
    assert "Each tag can be at most 25 characters." in form.tags_add.errors

    _, valid = make_form(task_add="Homework", due_add="2026-12-01", tags_add="t" * 25)
    assert valid


# --------------------------------------------------
# /add route (add() and the user lookup are mocked)
# --------------------------------------------------

def test_u_add_10_route_adds_the_task_for_the_logged_in_user_and_redirects(client, monkeypatch, add_mock):
    log_in(client, monkeypatch, user_id=42)

    response = client.post("/add", data={
        "task_add": "  Essay  ", "start_add": "2026-11-20", "due_add": "2026-12-01",
        "status_add": "in progress", "tags_add": "school, urgent, School",
    })

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/manage-tasks")
    add_mock.assert_called_once_with(
        42, "Essay", date(2026, 11, 20), date(2026, 12, 1), "in progress", ["school", "urgent"]
    )
    with client.session_transaction() as session:
        assert ("message", "Task added successfully!") in session["_flashes"]


def test_u_add_11_route_shows_the_duplicate_name_message_on_the_page(client, monkeypatch, add_mock):
    log_in(client, monkeypatch)
    add_mock.side_effect = ValueError(
        "The task 'Homework' already exists. You can update it using update instead.")

    response = client.post("/add", data={"task_add": "Homework", "due_add": "2026-12-01"})

    assert response.status_code == 200  # shown again, not redirected
    assert b"already exists" in response.data


def test_u_add_12_route_shows_a_database_error_message_instead_of_crashing(client, monkeypatch, add_mock):
    log_in(client, monkeypatch)
    add_mock.side_effect = pymysql.err.OperationalError(2003, "Can't connect to MySQL server")

    response = client.post("/add", data={"task_add": "Homework", "due_add": "2026-12-01"})

    assert response.status_code == 200  # a message, not a stack trace
    assert b"Database error encountered" in response.data


def test_u_add_13_route_does_not_call_add_for_invalid_input_and_escapes_what_it_echoes(
    client, monkeypatch, add_mock
):
    log_in(client, monkeypatch)
    assert b'action="/add"' in client.get("/manage-tasks").data  # the form posts here

    response = client.post("/add", data={
        "task_add": "<script>alert(1)</script>", "tags_add": "school", "due_add": "nonsense",
    })

    add_mock.assert_not_called()
    assert b"Dates must be in YYYY-MM-DD format." in response.data
    assert b'value="school"' in response.data  # what the user typed is kept
    assert b"<script>alert(1)</script>" not in response.data  # and shown escaped


def test_u_add_14_route_is_refused_when_logged_out_or_without_a_csrf_token(client, monkeypatch, add_mock):
    data = {"task_add": "Homework", "due_add": "2026-12-01"}

    response = client.post("/add", data=data)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

    log_in(client, monkeypatch)
    monkeypatch.setitem(flask_app.app.config, "WTF_CSRF_ENABLED", True)
    client.post("/add", data=data)

    add_mock.assert_not_called()
