import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from unittest.mock import MagicMock

import pymysql
import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as app_module  # noqa: E402
import db  # noqa: E402
import todo  # noqa: E402


def at(days_from_today, hour=9):
    """A datetime relative to today, e.g. at(0) is today at 9:00."""
    return datetime.combine(date.today() + timedelta(days=days_from_today), time(hour))


def row(item, due, done=None, status="not started", started=None, tags=""):
    """A task row shaped like what fetch_all_tasks returns."""
    return {"item": item, "started": started, "due": due, "done": done,
            "status": status, "tags": tags}


def upcoming_row(item, state, due):
    """A row shaped like what upcoming() returns."""
    return {"state": state, "item": item, "status": "not started",
            "tags": "", "started": None, "due": due}


def saved_task(**changes):
    task = row("TEST-essay", datetime(2026, 11, 20), status="in progress",
               started=datetime(2026, 11, 10), tags="school,math")
    task.update(changes)
    return task


def fake_connection(monkeypatch):
    """Replace db.get_connection with a fake connection; return it and its cursor."""
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    monkeypatch.setattr(db, "get_connection", lambda: connection)
    return connection, cursor


def sql(cursor, index):
    return " ".join(cursor.execute.call_args_list[index].args[0].split())


def params(cursor, index):
    return cursor.execute.call_args_list[index].args[1]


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


def flashed_messages(client):
    with client.session_transaction() as session:
        return [message for _, message in session.get("_flashes", [])]


def page_text(response):
    """The page with whitespace collapsed, so multi-line tags compare easily."""
    return " ".join(response.get_data(as_text=True).split())


def today_section(response):
    """Only the HTML of the Today section on the dashboard."""
    html = response.get_data(as_text=True)
    return html.split('id="today-tasks"')[1].split('id="tomorrow"')[0]


def mock_save(monkeypatch, result=True):
    save = MagicMock(return_value=result)
    monkeypatch.setattr(app_module, "save_task_for_user", save)
    return save


def edit_form(**changes):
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


# ---------- todo.today_for_user ----------

def test_u_today_01_today_for_user_keeps_only_unfinished_tasks_due_today(monkeypatch):
    fetch = MagicMock(return_value=[
        row("TEST-today", at(0)),
        row("TEST-tomorrow", at(1)),
        row("TEST-yesterday", at(-1)),
        row("TEST-no-due", None),
        row("TEST-done", at(0), done=at(0, 8), status="finished"),
        row("TEST-finished-no-date", at(0), status="finished"),
    ])
    monkeypatch.setattr(todo, "fetch_all_tasks", fetch)

    result = todo.today_for_user(7)

    assert [task["item"] for task in result] == ["TEST-today"]
    fetch.assert_called_once_with(7)


def test_u_today_02_today_for_user_sorts_by_due_time_then_name(monkeypatch):
    monkeypatch.setattr(todo, "fetch_all_tasks", lambda user_id: [
        row("TEST-b", at(0, 15)),
        row("TEST-z", at(0, 9)),
        row("TEST-a", at(0, 9)),
    ])
    assert [t["item"] for t in todo.today_for_user(7)] == ["TEST-a", "TEST-z", "TEST-b"]


def test_u_today_03_today_for_user_returns_empty_list_when_nothing_is_due_today(monkeypatch):
    monkeypatch.setattr(todo, "fetch_all_tasks", lambda user_id: [row("TEST-later", at(3))])
    assert todo.today_for_user(7) == []


# ---------- db.save_task_for_user ----------

def test_u_today_04_save_task_rejects_invalid_status(monkeypatch):
    connect = MagicMock()
    monkeypatch.setattr(db, "get_connection", connect)
    with pytest.raises(ValueError, match="Invalid status"):
        db.save_task_for_user(3, "TEST-essay", None, date(2026, 11, 20), "done", None, [])
    connect.assert_not_called()


def test_u_today_05_save_task_rejects_tag_longer_than_25_characters(monkeypatch):
    connect = MagicMock()
    monkeypatch.setattr(db, "get_connection", connect)
    with pytest.raises(ValueError, match="25 characters"):
        db.save_task_for_user(3, "TEST-essay", None, date(2026, 11, 20),
                              "not started", None, ["x" * 26])
    connect.assert_not_called()


def test_u_today_06_save_task_returns_false_when_user_does_not_own_the_task(monkeypatch):
    connection, cursor = fake_connection(monkeypatch)
    cursor.fetchone.return_value = None

    assert db.save_task_for_user(3, "TEST-missing", None, date(2026, 11, 20),
                                 "not started", None, ["school"]) is False

    assert "FOR UPDATE" in sql(cursor, 0)
    assert "WHERE user_id = %s AND item = %s" in sql(cursor, 0)
    assert params(cursor, 0) == (3, "TEST-missing")
    assert cursor.execute.call_count == 1
    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()


def test_u_today_07_save_task_clears_done_date_unless_finished(monkeypatch):
    connection, cursor = fake_connection(monkeypatch)
    cursor.fetchone.return_value = {"item": "TEST-essay"}

    db.save_task_for_user(3, "TEST-essay", date(2026, 11, 10), date(2026, 11, 20),
                          "in progress", datetime(2026, 11, 15), [])

    assert params(cursor, 1) == (date(2026, 11, 10), date(2026, 11, 20),
                                 "in progress", None, 3, "TEST-essay")


def test_u_today_08_save_task_fills_done_date_when_finished_without_one(monkeypatch):
    connection, cursor = fake_connection(monkeypatch)
    cursor.fetchone.return_value = {"item": "TEST-essay"}

    db.save_task_for_user(3, "TEST-essay", None, date(2026, 11, 20), "finished", None, [])

    saved = params(cursor, 1)
    assert saved[2] == "finished"
    assert isinstance(saved[3], datetime)


def test_u_today_09_save_task_keeps_the_chosen_done_date_when_finished(monkeypatch):
    connection, cursor = fake_connection(monkeypatch)
    cursor.fetchone.return_value = {"item": "TEST-essay"}

    db.save_task_for_user(3, "TEST-essay", None, date(2026, 11, 20), "finished",
                          datetime(2026, 11, 18), [])

    assert params(cursor, 1)[3] == datetime(2026, 11, 18)


def test_u_today_10_save_task_replaces_the_tasks_tags(monkeypatch):
    connection, cursor = fake_connection(monkeypatch)
    cursor.fetchone.return_value = {"item": "TEST-essay"}

    assert db.save_task_for_user(3, "TEST-essay", None, date(2026, 11, 20),
                                 "not started", None, ["school", "math"]) is True

    assert cursor.execute.call_count == 7  # check, update, clear links, then 2 per tag
    assert "DELETE FROM TaskTags" in sql(cursor, 2)
    assert params(cursor, 2) == (3, "TEST-essay")
    assert params(cursor, 3) == (3, "school")
    assert params(cursor, 4) == (3, "TEST-essay", 3, "school")
    assert params(cursor, 5) == (3, "math")
    assert params(cursor, 6) == (3, "TEST-essay", 3, "math")
    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_u_today_11_save_task_rolls_back_and_closes_on_error(monkeypatch):
    connection, cursor = fake_connection(monkeypatch)
    cursor.execute.side_effect = Exception("db error")

    with pytest.raises(Exception, match="db error"):
        db.save_task_for_user(3, "TEST-essay", None, date(2026, 11, 20),
                              "not started", None, [])

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()


# ---------- Dashboard and Today section ----------

def test_u_today_13_today_fragment_requires_login(client):
    response = client.get("/dashboard/today")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


@pytest.mark.smoke
def test_u_today_14_dashboard_today_section_shows_only_tasks_due_today(client, monkeypatch):
    log_in_as(client, monkeypatch)
    upcoming = MagicMock(return_value=[
        upcoming_row("TEST-overdue", "Overdue", at(-2)),
        upcoming_row("TEST-today", "Today", at(0)),
        upcoming_row("TEST-later", "Upcoming", at(3)),
    ])
    monkeypatch.setattr(app_module, "upcoming", upcoming)
    today_query = MagicMock()
    monkeypatch.setattr(app_module, "today_for_user", today_query)

    response = client.get("/dashboard")

    assert response.status_code == 200
    section = today_section(response)
    assert "TEST-today" in section
    assert "TEST-overdue" not in section
    assert "TEST-later" not in section
    upcoming.assert_called_once_with("2")
    today_query.assert_not_called()  # Today reuses the Upcoming query


def test_u_today_15_dashboard_today_section_empty_message(client, monkeypatch):
    log_in_as(client, monkeypatch)
    monkeypatch.setattr(app_module, "upcoming", MagicMock(return_value=[
        upcoming_row("TEST-later", "Upcoming", at(3)),
    ]))

    response = client.get("/dashboard")

    assert "No unfinished tasks due today." in today_section(response)


def test_u_today_16_today_fragment_returns_current_users_tasks(client, monkeypatch):
    log_in_as(client, monkeypatch, user_id=2)
    today_query = MagicMock(return_value=[row("TEST-reading", at(0))])
    monkeypatch.setattr(app_module, "today_for_user", today_query)

    response = client.get("/dashboard/today")

    assert response.status_code == 200
    assert "TEST-reading" in response.get_data(as_text=True)
    today_query.assert_called_once_with(2)


def test_u_today_17_today_row_has_edit_link_and_finish_form(client, monkeypatch):
    log_in_as(client, monkeypatch)
    monkeypatch.setattr(app_module, "today_for_user",
                        MagicMock(return_value=[row("TEST-essay", at(0))]))

    page = page_text(client.get("/dashboard/today"))

    assert 'href="/manage-tasks/TEST-essay"' in page
    assert 'action="/finish-task"' in page
    assert 'name="item" value="TEST-essay"' in page
    assert 'name="csrf_token"' in page
    assert "No tags" in page


# ---------- Edit route: loading the form ----------

def test_u_today_18_edit_requires_login(client):
    response = client.get("/manage-tasks/TEST-essay")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_u_today_19_edit_redirects_when_task_does_not_belong_to_user(client, monkeypatch):
    log_in_as(client, monkeypatch, user_id=2)

    fetch = MagicMock(return_value=[saved_task(item="TEST-other")])
    monkeypatch.setattr(app_module, "fetch_all_tasks", fetch)

    response = client.get("/manage-tasks/TEST-missing")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/manage-tasks")
    fetch.assert_called_once_with(2)


def test_u_today_20_edit_form_is_prefilled_and_posts_back_to_the_edit_route(client, monkeypatch):
    log_in_as(client, monkeypatch)
    monkeypatch.setattr(
        app_module,
        "fetch_all_tasks",
        MagicMock(return_value=[saved_task()])
    )

    response = client.get("/manage-tasks/TEST-essay")

    assert response.status_code == 200
    page = page_text(response)
    assert 'value="TEST-essay"' in page
    assert 'name="task_update"' in page
    assert 'value="school,math"' in page
    assert 'value="2026-11-10"' in page
    assert 'value="2026-11-20"' in page
    assert 'action="/manage-tasks/TEST-essay"' in page

def test_u_today_21_edit_form_loads_a_task_without_a_start_date(client, monkeypatch):
    log_in_as(client, monkeypatch)
    monkeypatch.setattr(app_module, "fetch_all_tasks",
                        MagicMock(return_value=[saved_task(started=None)]))

    response = client.get("/manage-tasks/TEST-essay")

    assert response.status_code == 200


def test_u_today_22_upcoming_edit_link_also_posts_to_the_edit_route(client, monkeypatch):
    log_in_as(client, monkeypatch)

    response = client.get("/manage-tasks?item=TEST-essay&due=2026-11-20")

    assert 'action="/manage-tasks/TEST-essay"' in page_text(response)


# ---------- Edit route: saving ----------

def test_u_today_23_edit_saves_changes_and_returns_to_the_dashboard(client, monkeypatch):
    log_in_as(client, monkeypatch, user_id=2)
    mock_owned_task(monkeypatch)
    save = mock_save(monkeypatch)

    response = client.post("/manage-tasks/TEST-essay", data=edit_form())

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/manage-tasks")
    save.assert_called_once_with(
        user_id=2,
        item="TEST-essay",
        started=date(2026, 11, 10),
        due=date(2026, 11, 20),
        status="in progress",
        done=None,
        tag_names=["school", "math"],
    )
    assert "Task updated successfully!" in flashed_messages(client)

def mock_owned_task(monkeypatch, item="TEST-essay"):
    """Make the task appear to belong to the logged-in user."""
    fetch = MagicMock(return_value=[saved_task(item=item)])
    monkeypatch.setattr(app_module, "fetch_all_tasks", fetch)
    return fetch

def test_u_today_24_edit_allows_a_task_without_a_start_date(client, monkeypatch):
    """Regression test: a task with no start date could not be edited before the fix."""
    log_in_as(client, monkeypatch)
    mock_owned_task(monkeypatch)
    save = mock_save(monkeypatch)

    client.post("/manage-tasks/TEST-essay", data=edit_form(start_update=""))

    save.assert_called_once()
    assert save.call_args.kwargs["started"] is None


def test_u_today_25_edit_finished_with_a_date_saves_that_date(client, monkeypatch):
    log_in_as(client, monkeypatch)
    mock_owned_task(monkeypatch)
    save = mock_save(monkeypatch)

    client.post("/manage-tasks/TEST-essay",
                data=edit_form(status_update="finished", finished_update="2026-11-18"))

    assert save.call_args.kwargs["status"] == "finished"
    assert save.call_args.kwargs["done"] == datetime(2026, 11, 18)


def test_u_today_26_edit_finished_without_a_date_lets_the_database_fill_it_in(client, monkeypatch):
    log_in_as(client, monkeypatch)
    mock_owned_task(monkeypatch)
    save = mock_save(monkeypatch)

    client.post("/manage-tasks/TEST-essay", data=edit_form(status_update="finished"))

    save.assert_called_once()
    assert save.call_args.kwargs["status"] == "finished"
    assert save.call_args.kwargs["done"] is None


@pytest.mark.parametrize(
    "changes, message",
    [
        ({"task_update": "TEST-renamed"}, "Task name cannot be changed here."),
        ({"start_update": "2026-11-25"}, "The due date cannot be before the start date."),
        ({"due_update": ""}, "Due date is required."),
        ({"tags_update": "x" * 26}, "Each tag can be at most 25 characters."),
    ],
    ids=["rename", "due-before-start", "no-due-date", "long-tag"],
)
def test_u_today_27_edit_rejects_invalid_changes(client, monkeypatch, changes, message):
    log_in_as(client, monkeypatch)
    mock_owned_task(monkeypatch)
    save = mock_save(monkeypatch)
    response = client.post("/manage-tasks/TEST-essay", data=edit_form(**changes))
    assert response.status_code == 200
    assert message in response.get_data(as_text=True)
    save.assert_not_called()


def test_u_today_28_edit_redirects_when_save_fails(client, monkeypatch):
    log_in_as(client, monkeypatch)
    mock_owned_task(monkeypatch)
    mock_save(monkeypatch, result=False)

    response = client.post("/manage-tasks/TEST-essay", data=edit_form())

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/manage-tasks")

def test_u_today_29_edit_shows_a_message_when_the_database_fails(client, monkeypatch):
    log_in_as(client, monkeypatch)
    mock_owned_task(monkeypatch)
    save = mock_save(monkeypatch)
    save.side_effect = pymysql.err.OperationalError(2003, "Can't connect")

    response = client.post("/manage-tasks/TEST-essay", data=edit_form())

    assert response.status_code == 200
    assert "Database error. Nothing was saved." in response.get_data(as_text=True)
