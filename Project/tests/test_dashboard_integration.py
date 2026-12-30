
"""Mock-only tests for the combined Issue #19 / Issue #20 Dashboard."""

import os
import sys

from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from flask_login import UserMixin


PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "src"),
)

os.environ.setdefault(
    "FLASK_SECRET_KEY",
    "dashboard-regression-test",
)

os.environ.setdefault(
    "SE101_DB_CA",
    str(PROJECT_ROOT / "ca.pem"),
)


import app as flask_app
import db
import todo


class FakeDashboardUser(UserMixin):
    def __init__(self, user_id="71"):
        self.id = str(user_id)


@pytest.fixture
def client():
    original_config = flask_app.app.config.copy()

    flask_app.app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="dashboard-regression-test",
    )

    try:
        with patch(
            "flask_login.utils._get_user",
            return_value=FakeDashboardUser(),
        ):
            with flask_app.app.test_client() as test_client:
                yield test_client

    finally:
        flask_app.app.config.clear()
        flask_app.app.config.update(original_config)


@pytest.fixture
def task_today():
    return {
        "item": "Issue 20 test task",
        "status": "in progress",
        "tags": "school",
        "started": datetime(2026, 11, 18),
        "due": datetime(2026, 11, 18, 23),
        "done": None,
        "state": "Today",
    }

def mock_owned_task(monkeypatch, item="Essay"):
    """Make the task appear to belong to the logged-in user."""
    task = {
        "item": item,
        "status": "in progress",
        "tags": "school",
        "started": None,
        "due": datetime(2026, 11, 19),
        "done": None,
    }

    fetch = MagicMock(return_value=[task])
    monkeypatch.setattr(flask_app, "fetch_all_tasks", fetch)
    return fetch

def test_u_dash_01_today_for_user_excludes_finished_and_other_dates():
    fixed_today = datetime(2026, 11, 18, 12)

    rows = [
        {
            "item": "Today",
            "due": fixed_today,
            "started": None,
            "done": None,
            "status": "not started",
            "tags": "school",
        },
        {
            "item": "Finished",
            "due": fixed_today,
            "started": None,
            "done": None,
            "status": "finished",
            "tags": "school",
        },
        {
            "item": "Completed",
            "due": fixed_today,
            "started": None,
            "done": fixed_today,
            "status": "in progress",
            "tags": "school",
        },
        {
            "item": "Tomorrow",
            "due": fixed_today + timedelta(days=1),
            "started": None,
            "done": None,
            "status": "not started",
            "tags": None,
        },
    ]

    with (
        patch.object(
            todo,
            "fetch_all_tasks",
            return_value=rows,
        ) as fetch,
        patch.object(todo, "datetime") as clock,
    ):
        clock.now.return_value = fixed_today
        results = todo.today_for_user(71)

    assert [row["item"] for row in results] == ["Today"]
    fetch.assert_called_once_with(71)


def test_u_dash_02_dashboard_shows_both_tables(client, task_today):
    with (
        patch.object(
            flask_app,
            "today_for_user",
            return_value=[task_today],
        ),
        patch.object(
            flask_app,
            "upcoming",
            return_value=[task_today],
        ),
    ):
        response = client.get("/dashboard")

    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Tasks For Today" in page
    assert "Task Forecast: Your Upcoming Week" in page
    assert "Issue 20 test task" in page
    assert 'id="today-tasks"' in page
    assert "refreshTodayTasks" in page

    assert page.count('action="/finish-task"') == 2


def test_u_dash_03_today_fragment_can_refresh_without_full_page(
    client,
    task_today,
):
    with patch.object(
        flask_app,
        "today_for_user",
        return_value=[task_today],
    ):
        response = client.get("/dashboard/today")

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert "Issue 20 test task" in html
    assert "Task Item/Name" in html
    assert "Task Forecast" not in html


def test_u_dash_04_edit_get_prefills_task_from_database(
    client,
    task_today,
):
    with (
        patch.object(
            flask_app,
            "fetch_all_tasks",
            return_value=[task_today],
        ),
        patch.object(
            flask_app,
            "render_template",
            return_value="ok",
        ) as render,
    ):
        response = client.get(
            "/manage-tasks/Issue%2020%20test%20task"
        )

    assert response.status_code == 200

    form = render.call_args.kwargs["update_task_form"]

    assert form.task_update.data == "Issue 20 test task"
    assert form.tags_update.data == "school"
    assert form.status_update.data == "in_progress"
    assert form.due_update.data.isoformat() == "2026-11-18"


def test_u_dash_05_edit_post_saves_unfinished_task_without_finished_date(
    client, monkeypatch
):
    mock_owned_task(monkeypatch)
    with patch.object(
        flask_app,
        "save_task_for_user",
        return_value=True,
    ) as save:
        response = client.post(
            "/manage-tasks/Essay",
            data={
                "task_update": "Essay",
                "tags_update": "school, urgent",
                "status_update": "in_progress",
                "start_update": "",
                "due_update": "2026-11-19",
                "finished_update": "",
            },
        )

    assert response.status_code == 302

    kwargs = save.call_args.kwargs

    assert kwargs["user_id"] == 71
    assert kwargs["item"] == "Essay"
    assert kwargs["started"] is None
    assert kwargs["status"] == "in progress"
    assert kwargs["done"] is None
    assert kwargs["tag_names"] == ["school", "urgent"]


def test_u_dash_06_edit_post_can_finish_with_blank_date(client, monkeypatch):
    mock_owned_task(monkeypatch)
    with patch.object(
        flask_app,
        "save_task_for_user",
        return_value=True,
    ) as save:
        response = client.post(
            "/manage-tasks/Essay",
            data={
                "task_update": "Essay",
                "tags_update": "school",
                "status_update": "finished",
                "start_update": "",
                "due_update": "2026-11-19",
                "finished_update": "",
            },
        )

    assert response.status_code == 302

    kwargs = save.call_args.kwargs

    assert kwargs["user_id"] == 71
    assert kwargs["item"] == "Essay"
    assert kwargs["status"] == "finished"
    assert kwargs["done"] is None


def test_u_dash_07_edit_rejects_another_users_task(client):
    with patch.object(
        flask_app,
        "fetch_all_tasks",
        return_value=[],
    ):
        response = client.get(
            "/manage-tasks/Someone%20elses%20task"
        )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/manage-tasks")


def test_u_dash_08_finish_uses_shared_endpoint(client):
    with (
        patch.object(flask_app, "validate_csrf") as check_csrf,
        patch.object(
            flask_app,
            "finish_task_in_db",
            return_value=True,
        ) as finish,
    ):
        response = client.post(
            "/finish-task",
            data={"item": "Essay", "csrf_token": "test-token"},
        )
        check_csrf.assert_called_once_with("test-token")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")

    finish.assert_called_once_with("71", "Essay")


def test_u_dash_09_update_database_is_user_scoped_and_transactional():
    connection = MagicMock()

    cursor = (
        connection.cursor.return_value
        .__enter__.return_value
    )

    cursor.fetchone.return_value = {
        "item": "Essay",
    }

    with patch.object(
        db,
        "get_connection",
        return_value=connection,
    ):
        result = db.save_task_for_user(
            71,
            "Essay",
            None,
            datetime(2026, 11, 19),
            "in progress",
            None,
            ["school"],
        )

    assert result is True

    queries = [
        call.args[0]
        for call in cursor.execute.call_args_list
    ]

    assert "WHERE user_id = %s AND item = %s" in queries[0]
    assert "UPDATE ToDoData" in queries[1]
    assert "DELETE FROM TaskTags" in queries[2]

    connection.commit.assert_called_once()
