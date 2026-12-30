import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import MagicMock

import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as app_module  # noqa: E402
import db  # noqa: E402

HOSTILE_NAME = "</script><script>alert(1)</script>"
HOSTILE_TAG = "<b>x</b>"


def saved_task(**changes):
    task = {
        "item": "TEST-essay",
        "started": datetime(2026, 11, 10),
        "due": datetime(2026, 11, 20),
        "done": None,
        "status": "in progress",
        "tags": "school,math",
    }
    task.update(changes)
    return task


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(app_module.app.config, "TESTING", True)
    monkeypatch.setitem(app_module.app.config, "WTF_CSRF_ENABLED", False)
    return app_module.app.test_client()


def log_in_as(client, monkeypatch, user_id=2):
    """Log in as user_id without touching the database."""
    monkeypatch.setattr(
        app_module.login_manager,
        "_user_callback",
        lambda uid: app_module.DatabaseUser(int(uid), "tester", "hash"),
    )
    with client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def mock_page_data(monkeypatch, tasks=None, tags=None):
    """Replace the user's tasks and tags so no database is used."""
    fetch_tasks = MagicMock(return_value=tasks if tasks is not None else [saved_task()])
    fetch_tags = MagicMock(return_value=tags if tags is not None else ["math", "school"])
    monkeypatch.setattr(app_module, "fetch_all_tasks", fetch_tasks)
    monkeypatch.setattr(app_module, "fetch_user_tags", fetch_tags)
    return fetch_tasks, fetch_tags


def mock_save(monkeypatch, result=True):
    save = MagicMock(return_value=result)
    monkeypatch.setattr(app_module, "save_task_for_user", save)
    return save


def update_form(**changes):
    data = {
        "task_update": "TEST-essay",
        "tags_update": "school, math",
        "status_update": "in_progress",
        "start_update": "2026-11-10",
        "due_update": "2026-11-20",
        "finished_update": "",
    }
    data.update(changes)
    return data


def input_attributes(html, name):
    """Return the attributes of the first <input> with this name."""
    class Finder(HTMLParser):
        found = None

        def handle_starttag(self, tag, attrs):
            values = dict(attrs)
            if tag == "input" and values.get("name") == name and self.found is None:
                self.found = values

    finder = Finder()
    finder.feed(html)
    return finder.found


# ---------- Issues found in review (now fixed) ----------

@pytest.mark.parametrize("url", ["/manage-tasks", "/manage-tasks/TEST-essay"],
                         ids=["manage-page", "edit-page"])
def test_u_upd_27_update_without_due_date_says_due_date_is_required(client, monkeypatch, url):
    """An empty due date should say it is required, like the add form does."""
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch)
    save = mock_save(monkeypatch)

    response = client.post(url, data=update_form(due_update=""))

    assert "Due date is required." in response.get_data(as_text=True)
    save.assert_not_called()


def test_u_upd_28_update_error_message_is_shown_once(client, monkeypatch):
    """Each form error should appear once on the page, not twice."""
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch)
    mock_save(monkeypatch)

    response = client.post("/manage-tasks", data=update_form(task_update=""))

    assert response.get_data(as_text=True).count("Task name is required.") == 1


def test_u_upd_29_edit_page_task_name_is_read_only(client, monkeypatch):
    """On a task's own edit page the name can't be changed, so the box users type in is read-only."""
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch)

    html = client.get("/manage-tasks/TEST-essay").get_data(as_text=True)

    search = input_attributes(html, "task_search")
    hidden = input_attributes(html, "task_update")
    assert search is not None and hidden is not None
    assert "readonly" in search
    assert search.get("value") == "TEST-essay"
    assert hidden.get("value") == "TEST-essay"


def test_u_upd_30_manage_page_task_name_is_editable(client, monkeypatch):
    """On plain Manage Tasks users must be able to choose which task to update."""
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch)

    html = client.get("/manage-tasks").get_data(as_text=True)

    search = input_attributes(html, "task_search")
    assert search is not None
    assert "readonly" not in search


# ---------- Expected to pass ----------

def test_u_upd_31_update_rejects_a_badly_formatted_due_date(client, monkeypatch):
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch)
    save = mock_save(monkeypatch)

    response = client.post("/manage-tasks", data=update_form(due_update="20/11/2026"))

    assert "Dates must be in YYYY-MM-DD format." in response.get_data(as_text=True)
    save.assert_not_called()


def test_u_upd_32_update_requires_a_task_name(client, monkeypatch):
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch)
    save = mock_save(monkeypatch)

    response = client.post("/manage-tasks", data=update_form(task_update=""))

    assert "Task name is required." in response.get_data(as_text=True)
    save.assert_not_called()


def test_u_upd_33_update_rejects_a_name_longer_than_255_characters(client, monkeypatch):
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch)
    save = mock_save(monkeypatch)

    response = client.post("/manage-tasks", data=update_form(task_update="x" * 256))

    assert "Field cannot be longer than 255 characters." in response.get_data(as_text=True)
    save.assert_not_called()


def test_u_upd_34_reopening_a_finished_task_clears_the_done_date(client, monkeypatch):
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch,
                   tasks=[saved_task(status="finished", done=datetime(2026, 11, 18))])
    save = mock_save(monkeypatch)

    client.post("/manage-tasks/TEST-essay", data=update_form(status_update="in_progress"))

    save.assert_called_once()
    assert save.call_args.kwargs["status"] == "in progress"
    assert save.call_args.kwargs["done"] is None


def test_u_upd_35_manage_page_update_requires_login(client):
    response = client.post("/manage-tasks", data=update_form())

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_u_upd_36_autocomplete_uses_only_the_current_users_tasks_and_tags(client, monkeypatch):
    log_in_as(client, monkeypatch, user_id=2)
    fetch_tasks, fetch_tags = mock_page_data(monkeypatch)

    client.get("/manage-tasks")

    fetch_tasks.assert_called_with(2)
    fetch_tags.assert_called_with(2)


def test_u_upd_37_autocomplete_data_escapes_task_names_and_tags(client, monkeypatch):
    """Q5: a hostile task name or tag must not break out of the JSON script block."""
    log_in_as(client, monkeypatch)
    mock_page_data(monkeypatch, tasks=[saved_task(item=HOSTILE_NAME)], tags=[HOSTILE_TAG])

    html = client.get("/manage-tasks").get_data(as_text=True)

    assert HOSTILE_NAME not in html
    assert HOSTILE_TAG not in html


# ---------- db.fetch_user_tags ----------

def test_u_upd_38_fetch_user_tags_only_returns_this_users_tags(monkeypatch):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = [{"name": "math"}, {"name": "school"}]
    monkeypatch.setattr(db, "get_connection", lambda: connection)

    assert db.fetch_user_tags(3) == ["math", "school"]

    sql, params = cursor.execute.call_args.args
    assert "WHERE user_id = %s" in " ".join(sql.split())
    assert params == (3,)
    connection.close.assert_called_once()
