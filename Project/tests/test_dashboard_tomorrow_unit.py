"""US14 Tomorrow: unit and route tests (no real database needed)."""
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from unittest.mock import MagicMock

import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as app_module  # noqa: E402
import todo  # noqa: E402


def at(days_from_today, hour=9):
    return datetime.combine(date.today() + timedelta(days=days_from_today), time(hour))


def row(item, due, done=None, status="not started", started=None, tags=""):
    return {"item": item, "started": started, "due": due, "done": done,
            "status": status, "tags": tags}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(app_module.app.config, "TESTING", True)
    monkeypatch.setitem(app_module.app.config, "WTF_CSRF_ENABLED", False)
    return app_module.app.test_client()


def log_in_as(client, monkeypatch, user_id=2):
    monkeypatch.setattr(
        app_module.login_manager,
        "_user_callback",
        lambda uid: app_module.DatabaseUser(int(uid), "tester", "hash"),
    )
    with client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def tomorrow_section(response):
    html = response.get_data(as_text=True)
    return html.split('id="tomorrow-tasks"')[1].split('id="next-suggest"')[0]


# ---------- todo.tomorrow_for_user ----------

def test_u_tmrw_01_tomorrow_for_user_keeps_only_unfinished_tasks_due_tomorrow(monkeypatch):
    fetch = MagicMock(return_value=[
        row("TEST-tomorrow", at(1)),
        row("TEST-today", at(0)),
        row("TEST-day-after", at(2)),
        row("TEST-yesterday", at(-1)),
        row("TEST-no-due", None),
        row("TEST-done", at(1), done=at(0, 8), status="finished"),
        row("TEST-finished-no-date", at(1), status="finished"),
    ])
    monkeypatch.setattr(todo, "fetch_all_tasks", fetch)

    result = todo.tomorrow_for_user(7)

    assert [task["item"] for task in result] == ["TEST-tomorrow"]
    fetch.assert_called_once_with(7)


def test_u_tmrw_02_tomorrow_for_user_sorts_by_due_time_then_name(monkeypatch):
    monkeypatch.setattr(todo, "fetch_all_tasks", lambda user_id: [
        row("TEST-b", at(1, 15)),
        row("TEST-z", at(1, 9)),
        row("TEST-a", at(1, 9)),
    ])

    assert [t["item"] for t in todo.tomorrow_for_user(1)] == ["TEST-a", "TEST-z", "TEST-b"]


def test_u_tmrw_03_tomorrow_for_user_empty_when_nothing_due_tomorrow(monkeypatch):
    monkeypatch.setattr(todo, "fetch_all_tasks", lambda user_id: [row("TEST-today", at(0))])

    assert todo.tomorrow_for_user(1) == []


# ---------- /dashboard ----------

def test_u_tmrw_04_dashboard_shows_tomorrow_tasks(client, monkeypatch):
    log_in_as(client, monkeypatch)
    monkeypatch.setattr(app_module, "upcoming", lambda uid: [
        {"state": "Tomorrow", "item": "TEST-tomorrow", "status": "not started",
         "tags": "school", "started": None, "due": at(1)},
        {"state": "Today", "item": "TEST-today", "status": "not started",
         "tags": "", "started": None, "due": at(0)},
    ])
    monkeypatch.setattr(app_module, "next_for_user", lambda uid: None)
    monkeypatch.setattr(app_module, "today_for_user", lambda uid: [])

    html = tomorrow_section(client.get("/dashboard"))

    assert "TEST-tomorrow" in html
    assert "TEST-today" not in html
    assert "Finished" in html and "Edit" in html


def test_u_tmrw_05_dashboard_tomorrow_empty_state(client, monkeypatch):
    log_in_as(client, monkeypatch)
    monkeypatch.setattr(app_module, "upcoming", lambda uid: [])
    monkeypatch.setattr(app_module, "next_for_user", lambda uid: None)

    html = tomorrow_section(client.get("/dashboard"))

    assert "No unfinished tasks due tomorrow." in html


# ---------- /dashboard/tomorrow fragment ----------

def test_u_tmrw_06_tomorrow_fragment_lists_tasks_for_current_user(client, monkeypatch):
    log_in_as(client, monkeypatch, user_id=5)
    fetch = MagicMock(return_value=[row("TEST-tomorrow", at(1), tags="a,b")])
    monkeypatch.setattr(app_module, "tomorrow_for_user", fetch)

    response = client.get("/dashboard/tomorrow")

    assert response.status_code == 200
    assert "TEST-tomorrow" in response.get_data(as_text=True)
    fetch.assert_called_once_with(5)


def test_u_tmrw_07_tomorrow_fragment_empty_state(client, monkeypatch):
    log_in_as(client, monkeypatch)
    monkeypatch.setattr(app_module, "tomorrow_for_user", lambda uid: [])

    response = client.get("/dashboard/tomorrow")

    assert "No unfinished tasks due tomorrow." in response.get_data(as_text=True)


def test_u_tmrw_08_tomorrow_fragment_requires_login(client):
    response = client.get("/dashboard/tomorrow")

    assert response.status_code == 302


def test_u_tmrw_09_dashboard_polls_tomorrow_fragment(client, monkeypatch):
    log_in_as(client, monkeypatch)
    monkeypatch.setattr(app_module, "upcoming", lambda uid: [])
    monkeypatch.setattr(app_module, "next_for_user", lambda uid: None)

    html = client.get("/dashboard").get_data(as_text=True)

    assert "/dashboard/tomorrow" in html
    assert "refreshTomorrowTasks" in html
