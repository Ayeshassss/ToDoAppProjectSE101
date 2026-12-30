import sys
from pathlib import Path
from datetime import date, datetime
from unittest.mock import MagicMock, patch

import pytest
from flask_login import UserMixin

# Add the src directory to Python's import path.
PROJECT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from app import app
from db import finish_task_in_db
from todo import upcoming


class MockUser(UserMixin):
    """A minimal authenticated user for route tests."""

    def __init__(self, user_id="1"):
        self.id = str(user_id)


@pytest.fixture
def client():
    # Save the original Flask configuration.
    original_config = app.config.copy()

    # Keep track of authentication patches created during the test.
    auth_patchers = []

    try:
        # Apply testing configuration.
        app.config.update(
            {
                "TESTING": True,
                "WTF_CSRF_ENABLED": False,
                "SECRET_KEY": "test-secret-key",
            }
        )

        with app.test_client() as test_client:
            test_client._auth_patchers = auth_patchers
            yield test_client

    finally:
        # Stop all authentication patches, even if the test fails.
        for patcher in reversed(auth_patchers):
            patcher.stop()

        # Restore the original Flask configuration.
        app.config.clear()
        app.config.update(original_config)


def login(client, user_id="1"):
    """Force Flask-Login's current_user proxy to return MockUser."""

    patcher = patch(
        "flask_login.utils._get_user",
        return_value=MockUser(user_id),
    )

    patcher.start()

    if not hasattr(client, "_auth_patchers"):
        client._auth_patchers = []

    client._auth_patchers.append(patcher)

# ==========================================
# 1. Authentication & Access Control Tests
# ==========================================

def test_u_up_01_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code in (302, 401)


def test_u_up_02_manage_tasks_requires_login(client):
    response = client.get("/manage-tasks")
    assert response.status_code in (302, 401)

@patch("app.upcoming")
@patch("app.render_template")
def test_u_up_03_manage_tasks_does_not_fetch_upcoming_tasks(
    mock_render,
    mock_upcoming,
    client
):
    mock_render.return_value = "Rendered manage.html"

    login(client, "1")

    response = client.get("/manage-tasks")

    assert response.status_code == 200

    mock_upcoming.assert_not_called()

# ==========================================
# 2. Dashboard
# ==========================================

@patch("app.upcoming")
def test_u_up_04_dashboard_renders_empty_upcoming_tasks(mock_upcoming, client):
    mock_upcoming.return_value = []
    login(client, "1")

    response = client.get("/dashboard")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "No tasks overdue or due in the upcoming week!" in html
    mock_upcoming.assert_called_once_with("1")


@patch("app.upcoming")
def test_u_up_05_dashboard_renders_populated_upcoming_tasks(mock_upcoming, client):
    mock_upcoming.return_value = [
        {
            "state": "Overdue",
            "item": "Finish quarterly report",
            "status": "in progress",
            "tags": "work,urgent",
            "started": datetime(2026, 11, 10, 9, 0),
            "due": datetime(2026, 11, 14, 17, 0),
        }
    ]
    login(client, "1")

    response = client.get("/dashboard")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Overdue" in html
    assert "Finish quarterly report" in html
    assert "in progress" in html
    assert "work,urgent" in html
    assert "2026-11-10" in html
    assert "2026-11-14" in html

    # Verify that the actual Finish form contains the task identifier.
    assert 'action="/finish-task"' in html

    assert (
        'name="item" value="Finish quarterly report"'
        in html
    )

    # Verify that the form includes CSRF protection.
    assert 'name="csrf_token"' in html

    # Verify the correct redirect url
    assert (
        'href="/manage-tasks/Finish%20quarterly%20report"'
        in html
    )


@patch("app.upcoming")
def test_u_up_06_dashboard_handles_missing_start_date(mock_upcoming, client):
    mock_upcoming.return_value = [
        {
            "state": "Upcoming",
            "item": "Unstarted task",
            "status": "not started",
            "tags": "",
            "started": None,
            "due": datetime(2026, 11, 18, 12, 0),
        }
    ]
    login(client, "1")

    response = client.get("/dashboard")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Unstarted task" in html
    assert "2026-11-18" in html


def test_u_up_07_dashboard_displays_flashed_messages(client):
    login(client, "1")

    with client.session_transaction() as session:
        session["_flashes"] = [
            ("message", "Task marked as finished!")
        ]

    with patch("app.upcoming", return_value=[]):
        response = client.get("/dashboard")
        html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Task marked as finished!" in html


# ==========================================
# 3. Manage Tasks Prefill Tests
# ==========================================

@patch("app.render_template")
@patch("app.upcoming", return_value=[])
def test_u_up_08_manage_tasks_prefills_form_from_query_params(mock_upcoming, mock_render, client):
    mock_render.return_value = "Rendered manage.html"
    login(client, "1")

    response = client.get(
        "/manage-tasks",
        query_string={
            "item": "Write unit tests",
            "tags": "dev,testing",
            "status": "in progress",
            "start": "2026-11-15",
            "due": "2026-11-20",
        },
    )

    assert response.status_code == 200
    mock_render.assert_called_once()

    _, kwargs = mock_render.call_args
    update_form = kwargs["update_task_form"]

    assert update_form.task_update.data == "Write unit tests"
    assert update_form.tags_update.data == "dev,testing"
    assert update_form.status_update.data == "in_progress"
    assert update_form.start_update.data == date(2026, 11, 15)
    assert update_form.due_update.data == date(2026, 11, 20)


@patch("app.render_template")
@patch("app.upcoming", return_value=[])
def test_u_up_09_manage_tasks_prefill_with_empty_dates(mock_upcoming, mock_render, client):
    mock_render.return_value = "Rendered manage.html"
    login(client, "1")

    response = client.get(
        "/manage-tasks",
        query_string={
            "item": "Open-ended task",
            "tags": "",
            "status": "not started",
            "start": "",
            "due": "",
        },
    )

    assert response.status_code == 200
    _, kwargs = mock_render.call_args
    update_form = kwargs["update_task_form"]

    assert update_form.task_update.data == "Open-ended task"
    assert update_form.status_update.data == "not_started"
    assert update_form.start_update.data is None
    assert update_form.due_update.data is None


def test_u_up_10_manage_tasks_invalid_date_format_is_handled(client):
    login(client, "1")

    response = client.get(
        "/manage-tasks?item=Test+Task&start=15-11-2026"
    )

    assert response.status_code == 200
    assert b"Invalid start date format" in response.data

def test_u_up_11_manage_tasks_invalid_due_date_is_handled(client):
    login(client, "1")

    response = client.get(
        "/manage-tasks?item=Test+Task&due=15-11-2026"
    )

    assert response.status_code == 200
    assert b"Invalid due date format" in response.data

# ==========================================
# 4. finish_task() Database Logic Tests
# ==========================================

@patch("db.get_connection")
def test_u_up_12_finish_task_success_returns_true(mock_get_connection):
    mock_connection = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.rowcount = 1
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
    mock_get_connection.return_value = mock_connection

    result = finish_task_in_db(
        user_id=1,
        task_item="Submit assignment",
    )

    assert result is True
    mock_cursor.execute.assert_called_once()

    sql_query, params = mock_cursor.execute.call_args[0]

    assert "UPDATE ToDoData" in sql_query
    assert "SET status = 'finished', done = NOW()" in sql_query
    normalized_query = " ".join(sql_query.split())
    assert "WHERE user_id = %s AND item = %s" in normalized_query
    assert "AND done IS NULL" in normalized_query
    assert "AND done IS NULL" in sql_query
    assert params == (1, "Submit assignment")
    mock_connection.commit.assert_called_once()
    mock_connection.close.assert_called_once()


@patch("db.get_connection")
def test_u_up_13_finish_task_not_found_returns_false(mock_get_connection):
    mock_connection = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.rowcount = 0
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
    mock_get_connection.return_value = mock_connection

    result = finish_task_in_db(
        user_id=1,
        task_item="Nonexistent task",
    )

    assert result is False
    mock_connection.commit.assert_called_once()
    mock_connection.close.assert_called_once()


@patch("db.get_connection")
def test_u_up_14_finish_task_closes_connection_on_db_error(mock_get_connection):
    mock_connection = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.execute.side_effect = RuntimeError("DB connection lost")
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
    mock_get_connection.return_value = mock_connection

    with pytest.raises(RuntimeError, match="DB connection lost"):
        finish_task_in_db(
            user_id=1,
            task_item="Buy milk",
        )

    mock_connection.commit.assert_not_called()
    mock_connection.close.assert_called_once()

@patch("db.get_connection")
def test_u_up_15_finish_task_already_finished_returns_false(mock_get_connection):
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    # No rows updated because the task is already finished.
    mock_cursor.rowcount = 0

    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
    mock_get_connection.return_value = mock_connection

    result = finish_task_in_db(
        user_id=1,
        task_item="Already finished task"
    )

    assert result is False

    sql_query, params = mock_cursor.execute.call_args[0]

    assert "AND done IS NULL" in sql_query
    assert params == (1, "Already finished task")

    mock_connection.commit.assert_called_once()
    mock_connection.close.assert_called_once()

# ==========================================
# 5. upcoming() Filtering & Sorting Tests
# ==========================================

@patch("todo.datetime")
@patch("todo.fetch_all_tasks")
def test_u_up_16_upcoming_filters_and_labels_overdue_vs_upcoming(
    mock_fetch, mock_datetime
):
    fixed_now = datetime(2026, 11, 15, 10, 0, 0)
    mock_datetime.now.return_value = fixed_now

    mock_fetch.return_value = [
        # Overdue task: due yesterday, so it should be included as Overdue.
        {
            "item": "Overdue task",
            "started": datetime(2026, 11, 10),
            "due": datetime(2026, 11, 14, 17, 0),
            "done": None,
            "status": "in progress",
            "tags": "work,urgent",
        },
        # Due today: included as Today.
        {
            "item": "Today task",
            "started": datetime(2026, 11, 15, 8, 0),
            "due": datetime(2026, 11, 15, 23, 0),
            "done": None,
            "status": "in progress",
            "tags": "today",
        },
        # Due tomorrow: included as Tomorrow.
            {
                "item": "Tomorrow task",
                "started": datetime(2026, 11, 15, 8, 0),
                "due": datetime(2026, 11, 16, 23, 0),
                "done": None,
                "status": "in progress",
                "tags": "tomorrow",
            },
        # Due on the six-day boundary: included as Upcoming.
        {
            "item": "Boundary task",
            "started": None,
            "due": datetime(2026, 11, 21, 23, 59),
            "done": None,
            "status": "not started",
            "tags": None,
        },
        # Due in seven days: excluded.
        {
            "item": "Next week task",
            "started": None,
            "due": datetime(2026, 11, 22, 9, 0),
            "done": None,
            "status": "not started",
            "tags": "personal",
        },
        # Already finished: excluded even though it is due soon.
        {
            "item": "Completed task",
            "started": datetime(2026, 11, 12),
            "due": datetime(2026, 11, 16, 12, 0),
            "done": datetime(2026, 11, 15, 9, 0),
            "status": "finished",
            "tags": "work",
        },
        # No due date: excluded.
        {
            "item": "Someday task",
            "started": None,
            "due": None,
            "done": None,
            "status": "not started",
            "tags": "",
        },
    ]

    result = upcoming(user_id=1)

    mock_fetch.assert_called_once_with(1)
    assert len(result) == 4

    assert result[0] == {
        "state": "Overdue",
        "item": "Overdue task",
        "status": "in progress",
        "tags": "work,urgent",
        "started": datetime(2026, 11, 10),
        "due": datetime(2026, 11, 14, 17, 0),
    }

    assert result[1] == {
        "state": "Today",
        "item": "Today task",
        "status": "in progress",
        "tags": "today",
        "started": datetime(2026, 11, 15, 8, 0),
        "due": datetime(2026, 11, 15, 23, 0),
    }

    assert result[2] == {
        "state": "Tomorrow",
        "item": "Tomorrow task",
        "status": "in progress",
        "tags": "tomorrow",
        "started": datetime(2026, 11, 15, 8, 0),
        "due": datetime(2026, 11, 16, 23, 0),
    }

    assert result[3] == {
        "state": "Upcoming",
        "item": "Boundary task",
        "status": "not started",
        "tags": "",
        "started": None,
        "due": datetime(2026, 11, 21, 23, 59),
    }


@patch("todo.datetime")
@patch("todo.fetch_all_tasks")
def test_u_up_17_upcoming_sorts_by_due_date_then_item_name(
    mock_fetch, mock_datetime
):
    fixed_now = datetime(2026, 11, 15, 10, 0, 0)
    mock_datetime.now.return_value = fixed_now
    same_due = datetime(2026, 11, 18, 12, 0)

    mock_fetch.return_value = [
        {
            "item": "Zebra task",
            "started": None,
            "due": same_due,
            "done": None,
            "status": "not started",
            "tags": "",
        },
        {
            "item": "Alpha task",
            "started": None,
            "due": same_due,
            "done": None,
            "status": "not started",
            "tags": "",
        },
        {
            "item": "Earlier task",
            "started": None,
            "due": datetime(2026, 11, 16, 12, 0),
            "done": None,
            "status": "not started",
            "tags": "",
        },
    ]

    result = upcoming(user_id=1)

    assert [row["item"] for row in result] == [
        "Earlier task",
        "Alpha task",
        "Zebra task",
    ]


@patch("todo.fetch_all_tasks", return_value=[])
def test_u_up_18_upcoming_returns_empty_list_when_no_tasks(mock_fetch):
    assert upcoming(user_id=1) == []
    mock_fetch.assert_called_once_with(1)

# ==========================================
# 6. CSRF Protection Tests
# ==========================================

def test_u_up_19_finish_task_rejects_missing_csrf_token(client, monkeypatch):
    login(client, "1")

    monkeypatch.setattr(
        "app.finish_task_in_db",
        lambda user_id, item: pytest.fail(
            "Database update should not occur without a CSRF token."
        )
    )

    response = client.post(
        "/finish-task",
        data={"item": "Test Task"}
    )

    assert response.status_code == 302


def test_u_up_20_finish_task_rejects_invalid_csrf_token(client, monkeypatch):
    login(client, "1")

    monkeypatch.setattr(
        "app.finish_task_in_db",
        lambda user_id, item: pytest.fail(
            "Database update should not occur with an invalid CSRF token."
        )
    )

    response = client.post(
        "/finish-task",
        data={
            "item": "Test Task",
            "csrf_token": "invalid-token"
        }
    )

    assert response.status_code == 302
