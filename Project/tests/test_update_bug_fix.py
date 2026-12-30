import sys
from pathlib import Path

import json
import re
from datetime import datetime


# Add the src directory to Python's import path.
PROJECT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


import pytest

import app as flask_app


# --------------------------------------------------
# Test data
# --------------------------------------------------

@pytest.fixture
def sample_tasks():
    return [
        {
            "item": "Complete Lab 3",
            "tags": "school, programming",
            "status": "in progress",
            "started": datetime(2026, 11, 20),
            "due": datetime(2026, 12, 5),
            "done": None,
        },
        {
            "item": "Study Chemistry",
            "tags": "",
            "status": "not started",
            "started": None,
            "due": datetime(2026, 12, 10),
            "done": None,
        },
        {
            "item": "Submit Assignment",
            "tags": "school",
            "status": "finished",
            "started": datetime(2026, 11, 1),
            "due": datetime(2026, 11, 15),
            "done": datetime(2026, 11, 14),
        },
    ]


# --------------------------------------------------
# prepare_update_task_data() unit tests
# --------------------------------------------------

def test_t_upd_data_01_converts_task_values_for_json(sample_tasks):
    """T-UPD-DATA-01: task values are converted into the format expected by the update form."""

    result = flask_app.prepare_update_task_data(sample_tasks)

    assert result["Complete Lab 3"] == {
        "tags": "school, programming",
        "status": "in_progress",
        "started": "2026-11-20",
        "due": "2026-12-05",
        "finished": "",
    }


def test_t_upd_data_02_converts_missing_dates_to_empty_strings(sample_tasks):
    """T-UPD-DATA-02: missing optional dates are represented by empty strings."""

    result = flask_app.prepare_update_task_data(sample_tasks)

    assert result["Study Chemistry"] == {
        "tags": "",
        "status": "not_started",
        "started": "",
        "due": "2026-12-10",
        "finished": "",
    }


def test_t_upd_data_03_includes_finished_date(sample_tasks):
    """T-UPD-DATA-03: a finished task's completion date is included."""

    result = flask_app.prepare_update_task_data(sample_tasks)

    assert result["Submit Assignment"]["status"] == "finished"
    assert result["Submit Assignment"]["finished"] == "2026-11-14"


def test_t_upd_data_04_keeps_tasks_separate(sample_tasks):
    """T-UPD-DATA-04: each task has its own values and is keyed by its name."""

    result = flask_app.prepare_update_task_data(sample_tasks)

    assert len(result) == 3
    assert set(result) == {
        "Complete Lab 3",
        "Study Chemistry",
        "Submit Assignment",
    }

    assert result["Complete Lab 3"]["tags"] == "school, programming"
    assert result["Study Chemistry"]["tags"] == ""


def test_t_upd_data_05_handles_empty_task_list():
    """T-UPD-DATA-05: an empty task list produces an empty mapping."""

    assert flask_app.prepare_update_task_data([]) == {}


# --------------------------------------------------
# Manage Tasks page tests
# --------------------------------------------------

@pytest.fixture
def logged_in_client(monkeypatch):
    """Create a logged-in test client without connecting to MySQL."""

    flask_app.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=False,
    )

    monkeypatch.setattr(
        flask_app.login_manager,
        "_user_callback",
        lambda user_id: flask_app.DatabaseUser(
            id=1,
            username="testuser",
            password_hash="not-a-real-hash",
        ),
    )

    with flask_app.app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"] = "1"
            session["_fresh"] = True

        yield client


def extract_update_task_data(html):
    """Extract the task mapping embedded in the manage.html JSON script."""

    match = re.search(
        r'<script id="update-task-data" type="application/json">'
        r'(.*?)</script>',
        html,
        re.DOTALL,
    )

    assert match is not None, "Update task data script was not rendered."

    return json.loads(match.group(1))


def test_t_upd_data_06_manage_page_receives_task_data(
    logged_in_client,
    sample_tasks,
    monkeypatch,
):
    """T-UPD-DATA-06: Manage Tasks renders the existing values for its task dropdown."""

    monkeypatch.setattr(
        flask_app,
        "fetch_all_tasks",
        lambda user_id: sample_tasks,
    )

    monkeypatch.setattr(
        flask_app,
        "get_user_tag_suggestions",
        lambda user_id: [],
    )

    response = logged_in_client.get("/manage-tasks")

    assert response.status_code == 200

    task_data = extract_update_task_data(
        response.get_data(as_text=True)
    )

    assert task_data == flask_app.prepare_update_task_data(sample_tasks)


def test_t_upd_data_07_manage_page_includes_all_dropdown_tasks(
    logged_in_client,
    sample_tasks,
    monkeypatch,
):
    """T-UPD-DATA-07: every available task has an entry in the embedded task data."""

    monkeypatch.setattr(
        flask_app,
        "fetch_all_tasks",
        lambda user_id: sample_tasks,
    )

    monkeypatch.setattr(
        flask_app,
        "get_user_tag_suggestions",
        lambda user_id: [],
    )

    response = logged_in_client.get("/manage-tasks")
    html = response.get_data(as_text=True)

    assert response.status_code == 200

    for task in sample_tasks:
        assert task["item"] in html

    task_data = extract_update_task_data(html)

    assert len(task_data) == len(sample_tasks)
