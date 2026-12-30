# Integration tests for issue 20: the Today section of the Dashboard (US7, UC5).
#
# Tasks are put straight into the real MySQL database, the pages are requested through Flask's
# test client, and the Today table is read out of the returned HTML. Nothing is mocked, except
# in T-TOD-38, which replaces the connection to imitate a database outage.
#
# Safety: these tests run on the shared team database, like test_update_integration.py.
# They never create, drop or change tables. Each test creates two temporary users
# (today20_owner_..., today20_other_...) and deletes only those users afterwards; their tasks and
# tags go with them through ON DELETE CASCADE. No other user's data is read or changed.
#
# Test IDs match the Today section of docs/test_plan.md (T-TOD-33 to T-TOD-39).
#
# Run with:  python -m pytest tests/test_today_integration.py -v

import os
import sys
import time
import uuid
from datetime import date, datetime, time as clock, timedelta
from html.parser import HTMLParser
from pathlib import Path

import pymysql
import pytest

REQUIRED_SETTINGS = (
    "SE101_DB_HOST", "SE101_DB_PORT", "SE101_DB_USER", "SE101_DB_PASSWORD",
    "SE101_DB_NAME", "SE101_DB_CA", "FLASK_SECRET_KEY",
)

_missing = [name for name in REQUIRED_SETTINGS if not os.environ.get(name)]
if _missing:
    pytest.skip("Today integration tests need these set in the shell: " + ", ".join(_missing),
                allow_module_level=True)

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as flask_app  # noqa: E402
import db  # noqa: E402


# --------------------------------------------------
# Dates
# --------------------------------------------------

def at(days_from_today, hour=9, minute=0):
    """A datetime relative to today, e.g. at(0, 23, 59) is today at 23:59."""
    return datetime.combine(date.today() + timedelta(days=days_from_today), clock(hour, minute))


# --------------------------------------------------
# Database helpers
# --------------------------------------------------

def query(sql, params=()):
    connection = db.get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
        connection.commit()
        return list(rows)
    finally:
        connection.close()


def execute(sql, params=()):
    connection = db.get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            last_id = cursor.lastrowid
        connection.commit()
        return last_id
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def seed_task(user_id, item, due, started=None, status="not started", done=None, tags=()):
    """Put a task straight into the database, so these tests don't depend on the add form."""
    execute("INSERT INTO ToDoData (user_id, item, started, due, done, status) "
            "VALUES (%s, %s, %s, %s, %s, %s)", (user_id, item, started, due, done, status))
    for name in tags:
        execute("INSERT IGNORE INTO Tags (user_id, name) VALUES (%s, %s)", (user_id, name))
        execute("INSERT INTO TaskTags (user_id, item, tag_id) "
                "SELECT %s, %s, id FROM Tags WHERE user_id = %s AND name = %s",
                (user_id, item, user_id, name))


def seed_many(user_id, items_and_dues):
    """Insert many unfinished tasks over one connection (used by the 100-task test)."""
    connection = db.get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO ToDoData (user_id, item, started, due, done, status) "
                "VALUES (%s, %s, NULL, %s, NULL, 'not started')",
                [(user_id, item, due) for item, due in items_and_dues])
        connection.commit()
    finally:
        connection.close()


def task_of(user_id, item):
    rows = query("SELECT item, started, due, done, status FROM ToDoData "
                 "WHERE user_id = %s AND item = %s", (user_id, item))
    return rows[0] if rows else None


def tasks_of(user_id):
    return query("SELECT item, started, due, done, status FROM ToDoData "
                 "WHERE user_id = %s ORDER BY item", (user_id,))


# --------------------------------------------------
# Fixtures
# --------------------------------------------------

@pytest.fixture(scope="session")
def database_ready():
    """Check the connection and the current schema. Never creates, drops or changes tables."""
    actual = query("SELECT DATABASE() AS name")[0]["name"]
    assert actual == os.environ["SE101_DB_NAME"]
    for table in ("Users", "ToDoData", "Tags", "TaskTags"):
        assert query("SHOW TABLES LIKE %s", (table,)), f"Missing table: {table}"
    assert query("SHOW COLUMNS FROM ToDoData LIKE 'status'"), "ToDoData is still the old schema"


@pytest.fixture
def users(database_ready):
    """Two temporary users for one test. Only these users are deleted afterwards."""
    suffix = uuid.uuid4().hex[:12]
    ids = []
    try:
        for label in ("owner", "other"):
            ids.append(execute("INSERT INTO Users (username, password_hash) VALUES (%s, %s)",
                               (f"today20_{label}_{suffix}", "integration-test-only")))
        yield ids
    finally:
        for user_id in ids:
            execute("DELETE FROM Users WHERE id = %s", (user_id,))


@pytest.fixture
def user(users):
    return users[0]


@pytest.fixture
def other_user(users):
    return users[1]


@pytest.fixture(autouse=True)
def configure_testing(monkeypatch):
    """Turn on testing for this test only; monkeypatch puts the old settings back afterwards."""
    monkeypatch.setitem(flask_app.app.config, "TESTING", True)
    monkeypatch.setitem(flask_app.app.config, "WTF_CSRF_ENABLED", False)


def signed_in(user_id):
    """A test client that is signed in as user_id."""
    test_client = flask_app.app.test_client()
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True
    return test_client


@pytest.fixture
def client(user):
    return signed_in(user)


# --------------------------------------------------
# Reading the Today table
# --------------------------------------------------

class TodayTable(HTMLParser):
    """Reads the rows of the Today table: each cell's text, the links, and the Finished form."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self._in_table = False
        self._row = None
        self._cell = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table" and "today-table" in (a.get("class") or "").split():
            self._in_table = True
            return
        if not self._in_table:
            return
        if tag == "tr":
            self._row = {"cells": [], "links": [], "form_action": None, "inputs": {}}
        elif self._row is None:
            return
        elif tag == "td":
            self._cell = []
        elif tag == "a":
            self._row["links"].append(a.get("href"))
        elif tag == "form":
            self._row["form_action"] = a.get("action")
        elif tag == "input" and a.get("name"):
            self._row["inputs"][a["name"]] = a.get("value") or ""

    def handle_endtag(self, tag):
        if not self._in_table:
            return
        if tag == "td" and self._cell is not None:
            self._row["cells"].append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._row["cells"]:  # the header row has <th> cells only
                self.rows.append(self._row)
            self._row = None
        elif tag == "table":
            self._in_table = False

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def raw(response):
    return response.get_data(as_text=True)


def today_part_of_dashboard(text):
    """Only the Today section of the Dashboard, so Tomorrow and Upcoming Week are left out."""
    assert 'id="today-tasks"' in text and 'id="tomorrow"' in text
    return text.split('id="today-tasks"', 1)[1].split('id="tomorrow"', 1)[0]


def read_rows(text):
    reader = TodayTable()
    reader.feed(text)
    reader.close()
    return reader.rows


def dashboard_rows(response):
    assert response.status_code == 200
    return read_rows(today_part_of_dashboard(raw(response)))


def fragment_rows(response):
    assert response.status_code == 200
    return read_rows(raw(response))


def names(rows):
    return [row["cells"][0] for row in rows]


# --------------------------------------------------
# T-TOD-33: the filter, its boundaries, and the two code paths
# --------------------------------------------------

def test_t_tod_33_today_shows_exactly_the_unfinished_tasks_due_today(client, user):
    """T-TOD-33 (US7-A1, UC5 main flow and postcondition): the Dashboard's Today section and the
    /dashboard/today page both show exactly the unfinished tasks due today, in the same order,
    and viewing them changes nothing in the database."""
    seed_task(user, "Lab report", due=at(0, 8, 0))
    seed_task(user, "Essay", due=at(0, 8, 0), status="in progress")
    seed_task(user, "Reading", due=at(0, 23, 59))
    seed_task(user, "Overdue task", due=at(-1, 23, 59))
    seed_task(user, "Tomorrow task", due=at(1, 0, 0))
    seed_task(user, "No due date", due=None)
    seed_task(user, "Finished today", due=at(0, 9, 0), status="finished", done=datetime.now())
    before = tasks_of(user)

    on_dashboard = names(dashboard_rows(client.get("/dashboard")))
    on_today_page = names(fragment_rows(client.get("/dashboard/today")))

    # Due time first, then name (the order the code uses; US7 does not state one).
    assert on_dashboard == ["Essay", "Lab report", "Reading"]
    assert on_today_page == on_dashboard
    assert tasks_of(user) == before


# --------------------------------------------------
# T-TOD-34: two users
# --------------------------------------------------

def test_t_tod_34_each_user_sees_only_their_own_tasks_due_today(user, other_user):
    """T-TOD-34 (US2-A2, Q4, UC5 postcondition): two users each have a task due today called
    'Homework'; each sees only their own, with their own tags and status."""
    seed_task(user, "Homework", due=at(0, 10), tags=("school",))
    seed_task(other_user, "Homework", due=at(0, 10), status="in progress", tags=("work",))
    seed_task(other_user, "Secret plan", due=at(0, 11))

    for viewer, expected_rows, hidden in (
        (user, [["Homework", "school", "Not Started"]], "Secret plan"),
        (other_user, [["Homework", "work", "In Progress"], ["Secret plan", "No tags", "Not Started"]],
         None),
    ):
        browser = signed_in(viewer)
        dashboard = browser.get("/dashboard")
        today_page = browser.get("/dashboard/today")

        for rows in (dashboard_rows(dashboard), fragment_rows(today_page)):
            assert [row["cells"][:3] for row in rows] == expected_rows
        if hidden:
            assert hidden not in raw(dashboard)
            assert hidden not in raw(today_page)


# --------------------------------------------------
# T-TOD-35: finishing a task from Today
# --------------------------------------------------

def test_t_tod_35_finished_button_on_today_updates_the_database_and_the_list(client, user, monkeypatch):
    """T-TOD-35 (US7-A2, US15-A1, UC5 Al3, UC9 Al1, Q3): with CSRF protection on, the Finished
    form read off the Today section marks the task finished and the page the user is sent back
    to no longer lists it. A post without the token changes nothing."""
    monkeypatch.setitem(flask_app.app.config, "WTF_CSRF_ENABLED", True)
    seed_task(user, "Essay", due=at(0, 10))
    seed_task(user, "Keep", due=at(0, 11))

    rows = dashboard_rows(client.get("/dashboard"))
    essay = next(row for row in rows if row["cells"][0] == "Essay")
    assert essay["form_action"] == "/finish-task"
    assert essay["inputs"]["item"] == "Essay"
    assert essay["inputs"]["csrf_token"]

    response = client.post(essay["form_action"], data=essay["inputs"], follow_redirects=True)

    assert response.request.path == "/dashboard"
    assert "as finished" in raw(response)
    assert names(dashboard_rows(response)) == ["Keep"]
    assert names(fragment_rows(client.get("/dashboard/today"))) == ["Keep"]
    row = task_of(user, "Essay")
    assert row["status"] == "finished"
    # The database fills in the time with its own clock, which may be in another time zone
    # (timezone awareness is out of scope), so only check that it was set just now.
    assert row["done"] is not None
    assert abs(row["done"] - datetime.now()) < timedelta(days=1)

    forged = client.post("/finish-task", data={"item": "Keep"})

    assert forged.status_code in (302, 400)
    keep = task_of(user, "Keep")
    assert keep["status"] == "not started"
    assert keep["done"] is None


# --------------------------------------------------
# T-TOD-36: logged-out visitor
# --------------------------------------------------

def test_t_tod_36_logged_out_visitors_are_sent_to_login(user):
    """T-TOD-36 (US2-A3, Q3, UC5 Al4): a visitor who is not logged in is redirected to login
    from both the Dashboard and the Today page, and sees none of the user's tasks."""
    seed_task(user, "Essay", due=at(0, 10))
    visitor = flask_app.app.test_client()

    for url in ("/dashboard", "/dashboard/today"):
        response = visitor.get(url)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]
        assert "Essay" not in raw(response)


# --------------------------------------------------
# T-TOD-37: hostile input
# --------------------------------------------------

def test_t_tod_37_markup_and_quotes_in_names_and_tags_are_shown_as_text(client, user):
    """T-TOD-37 (Q5): a task due today named with markup, and one with quotes, are shown as
    escaped text; the markup is never sent as real HTML, and nothing else changes."""
    script = "<script>alert(1)</script>"
    quoted = "O'Brien's \"quoted\" task"
    seed_task(user, script, due=at(0, 10), tags=("<b>x</b>",))
    seed_task(user, quoted, due=at(0, 11))

    for response, rows_of in ((client.get("/dashboard"), dashboard_rows),
                              (client.get("/dashboard/today"), fragment_rows)):
        text = raw(response)
        assert script not in text
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in text
        assert "<b>x</b>" not in text
        assert "&lt;b&gt;x&lt;/b&gt;" in text
        assert names(rows_of(response)) == [script, quoted]

    assert sorted(row["item"] for row in tasks_of(user)) == sorted([script, quoted])


# --------------------------------------------------
# T-TOD-38: database outage
# --------------------------------------------------

@pytest.mark.xfail(strict=True, reason=(
    "Defect, UC5 E1 not implemented: /dashboard and /dashboard/today have no database error "
    "handling, so a lost connection gives a server error page instead of a clear message. "
    "Remove this marker once the routes catch the error."))
def test_t_tod_38_database_outage_shows_a_clear_message(client, user, monkeypatch):
    """T-TOD-38 (UC5 E1, Q11): if the database cannot be reached while loading the Dashboard or
    the Today page, the user gets a clear message, no stack trace, and the page does not
    pretend there is nothing due."""
    seed_task(user, "Essay", due=at(0, 10))
    monkeypatch.setitem(flask_app.app.config, "PROPAGATE_EXCEPTIONS", False)

    def unreachable():
        raise pymysql.err.OperationalError(2003, "Can't connect to MySQL server")

    # Only the task queries lose the connection; signing in still works. The patch is undone
    # before the fixtures clean up, so the temporary users are still deleted.
    with monkeypatch.context() as patch:
        patch.setattr(db, "get_connection", unreachable)
        responses = [client.get("/dashboard"), client.get("/dashboard/today")]

    for response in responses:
        text = raw(response)
        assert response.status_code == 200
        assert "database" in text.lower()
        assert "Traceback" not in text
        assert "No unfinished tasks due today." not in text


# --------------------------------------------------
# T-TOD-39: 100 tasks due today
# --------------------------------------------------

def test_t_tod_39_dashboard_with_100_tasks_due_today_loads_in_under_3_seconds(client, user):
    """T-TOD-39 (Q6): with 100 tasks due today, at least 7 of 10 Dashboard loads take under
    3 seconds. Times include the round trips to the database, so they depend on the network."""
    seed_many(user, [(f"Task {n:03d}", at(0, 9) + timedelta(minutes=n)) for n in range(100)])

    assert len(dashboard_rows(client.get("/dashboard"))) == 100

    durations = []
    for _ in range(10):
        start = time.perf_counter()
        response = client.get("/dashboard")
        durations.append(time.perf_counter() - start)
        assert response.status_code == 200

    fast = sum(1 for seconds in durations if seconds < 3.0)
    assert fast >= 7, f"Only {fast} of 10 loads were under 3 seconds: {durations}"
