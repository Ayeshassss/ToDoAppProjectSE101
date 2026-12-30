# Integration tests for issue 27: update a task on the Manage Tasks page and on a task's Edit page.
#
# Forms are submitted through Flask's test client and the results are checked in the real
# MySQL database. Nothing is mocked.
#
# Safety: these tests run on the shared team database, like test_next_dashboard_integration.py.
# They never create, drop or change tables. Each test creates two temporary users
# (upd27_owner_..., upd27_other_...) and deletes only those users afterwards; their tasks and
# tags go with them through ON DELETE CASCADE. No other user's data is read or changed.
#
# Run with:  python -m pytest tests/test_update_integration.py -v

import html
import os
import re
import sys
import uuid
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

import pytest

REQUIRED_SETTINGS = (
    "SE101_DB_HOST", "SE101_DB_PORT", "SE101_DB_USER", "SE101_DB_PASSWORD",
    "SE101_DB_NAME", "SE101_DB_CA", "FLASK_SECRET_KEY",
)

_missing = [name for name in REQUIRED_SETTINGS if not os.environ.get(name)]
if _missing:
    pytest.skip("Update integration tests need these set in the shell: " + ", ".join(_missing),
                allow_module_level=True)

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as flask_app  # noqa: E402
import db  # noqa: E402

# Unusual but harmless names: if the SQL were not parameterized they would break the query,
# but they can never delete or change other data.
UNUSUAL_NAMES = ["O'Brien's \"quoted\" task", "<script>alert(1)</script>", "50% done; -- not a comment"]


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


def seed_task(user_id, item, due=datetime(2026, 11, 30), started=None,
              status="not started", done=None, tags=()):
    """Put a task straight into the database, so these tests don't depend on the add form."""
    execute("INSERT INTO ToDoData (user_id, item, started, due, done, status) "
            "VALUES (%s, %s, %s, %s, %s, %s)", (user_id, item, started, due, done, status))
    for name in tags:
        execute("INSERT IGNORE INTO Tags (user_id, name) VALUES (%s, %s)", (user_id, name))
        execute("INSERT INTO TaskTags (user_id, item, tag_id) "
                "SELECT %s, %s, id FROM Tags WHERE user_id = %s AND name = %s",
                (user_id, item, user_id, name))


def task_of(user_id, item):
    rows = query("SELECT item, started, due, done, status FROM ToDoData "
                 "WHERE user_id = %s AND item = %s", (user_id, item))
    return rows[0] if rows else None


def tasks_of(user_id):
    return query("SELECT item, started, due, done, status FROM ToDoData "
                 "WHERE user_id = %s ORDER BY item", (user_id,))


def tags_on(user_id, item):
    rows = query("SELECT t.name FROM TaskTags tt "
                 "JOIN Tags t ON t.id = tt.tag_id AND t.user_id = tt.user_id "
                 "WHERE tt.user_id = %s AND tt.item = %s ORDER BY t.name", (user_id, item))
    return [row["name"] for row in rows]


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
                               (f"upd27_{label}_{suffix}", "integration-test-only")))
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


@pytest.fixture
def client(user):
    """A test client that is signed in as `user`."""
    test_client = flask_app.app.test_client()
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user)
        session["_fresh"] = True
    return test_client


# --------------------------------------------------
# Form and page helpers
# --------------------------------------------------

def update_form(**overrides):
    """A valid update form for the task 'Essay'. Pass None for a field to leave it out of the post."""
    data = {"task_update": "Essay", "tags_update": "", "status_update": "not_started",
            "start_update": "", "due_update": "2026-12-01", "finished_update": ""}
    data.update(overrides)
    return {key: value for key, value in data.items() if value is not None}


def update_task(client, url="/manage-tasks", **overrides):
    return client.post(url, data=update_form(**overrides), follow_redirects=True)


def raw(response):
    return response.get_data(as_text=True)


def messages(response):
    """Every message the page shows: flashed ones and the form errors (both styles in manage.html)."""
    text = raw(response)
    found = []
    for block in re.findall(r'<div class\s*=\s*"flashfield">(.*?)</div>', text, re.S):
        found += re.findall(r"<p>(.*?)</p>", block, re.S)
    found += re.findall(r'<span class\s*=\s*"form_error">\[(.*?)\]</span>', text, re.S)
    found += re.findall(r'<div class\s*=\s*"form_error">(.*?)</div>', text, re.S)
    return [html.unescape(m).strip() for m in found]


def says(response, *words):
    """True if one message on the page contains every word (ignoring letter case)."""
    return any(all(w.lower() in m.lower() for w in words) for m in messages(response))


class FormReader(HTMLParser):
    """Reads the form inside <div id="...">: where it posts, its fields and its select choices."""

    def __init__(self, div_id):
        super().__init__()
        self.div_id = div_id
        self.depth = 0
        self.action = None
        self.inputs = {}
        self.options = {}
        self._select = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "div":
            if self.depth == 0 and a.get("id") == self.div_id:
                self.depth = 1
            elif self.depth > 0:
                self.depth += 1
            return
        if self.depth == 0:
            return
        if tag == "form":
            self.action = a.get("action")
        elif tag == "input" and a.get("name"):
            self.inputs[a["name"]] = a.get("value") or ""
        elif tag == "select":
            self._select = a.get("name")
            self.options[self._select] = []
        elif tag == "option" and self._select:
            self.options[self._select].append(a.get("value"))

    def handle_endtag(self, tag):
        if tag == "div" and self.depth > 0:
            self.depth -= 1
        if tag == "select":
            self._select = None


def read_form(response, div_id):
    reader = FormReader(div_id)
    reader.feed(raw(response))
    return reader


# --------------------------------------------------
# Updating a task: the main flow
# --------------------------------------------------

@pytest.mark.smoke
def test_t_upd_01_manage_page_updates_dates_and_status(client, user):
    """A valid update on Manage Tasks saves the new dates and status and shows a confirmation."""
    seed_task(user, "Essay")

    response = update_task(client, start_update="2026-11-20", due_update="2026-12-05",
                           status_update="in_progress")

    assert response.request.path == "/manage-tasks"
    assert says(response, "task updated")
    row = task_of(user, "Essay")
    assert row["started"] == datetime(2026, 11, 20)
    assert row["due"] == datetime(2026, 12, 5)
    assert row["status"] == "in progress"
    assert row["done"] is None
    assert len(tasks_of(user)) == 1


def test_t_upd_02_edit_page_updates_the_task(client, user):
    """A valid update on a task's Edit page saves it and returns to Manage Tasks."""
    seed_task(user, "Essay")

    response = update_task(client, url="/manage-tasks/Essay", due_update="2026-12-10")

    assert response.request.path == "/manage-tasks"
    assert says(response, "task updated")
    assert task_of(user, "Essay")["due"] == datetime(2026, 12, 10)


def test_t_upd_03_edit_page_is_filled_from_the_database(client, user):
    """The Edit page shows the saved values and posts back to the Edit route."""
    seed_task(user, "Essay", started=datetime(2026, 11, 20), due=datetime(2026, 12, 1),
              status="in progress", tags=("school", "work"))

    reader = read_form(client.get("/manage-tasks/Essay"), "update-task")

    assert reader.action == "/manage-tasks/Essay"
    assert reader.inputs["task_update"] == "Essay"
    assert reader.inputs["task_search"] == "Essay"
    assert reader.inputs["start_update"] == "2026-11-20"
    assert reader.inputs["due_update"] == "2026-12-01"
    assert sorted(t.strip() for t in reader.inputs["tags_update"].split(",")) == ["school", "work"]


def test_t_upd_04_submitting_the_edit_page_as_a_browser_would(client, user):
    """Wiring: read the real form off the Edit page, change the due date and post it where it points."""
    seed_task(user, "Essay", tags=("school",))
    reader = read_form(client.get("/manage-tasks/Essay"), "update-task")

    data = dict(reader.inputs)
    data.update(due_update="2026-12-15", status_update="in_progress")
    response = client.post(reader.action, data=data, follow_redirects=True)

    assert says(response, "task updated")
    row = task_of(user, "Essay")
    assert row["due"] == datetime(2026, 12, 15)
    assert row["status"] == "in progress"
    assert tags_on(user, "Essay") == ["school"]


# --------------------------------------------------
# Tags
# --------------------------------------------------

def test_t_upd_05_tags_are_replaced_and_existing_tags_reused(client, user):
    """The task's tags become exactly the new list, and an existing tag is not duplicated."""
    seed_task(user, "Essay", tags=("school", "work"))

    update_task(client, tags_update="work, home")

    assert tags_on(user, "Essay") == ["home", "work"]
    assert query("SELECT COUNT(*) AS n FROM Tags WHERE user_id = %s AND name = 'work'",
                 (user,))[0]["n"] == 1


def test_t_upd_06_clearing_the_tags_field_removes_the_tasks_tags(client, user):
    seed_task(user, "Essay", tags=("school",))

    update_task(client, tags_update="")

    assert tags_on(user, "Essay") == []


def test_t_upd_07_other_tasks_keep_their_tags(client, user):
    """Changing one task's tags leaves the user's other tasks alone."""
    seed_task(user, "Essay", tags=("school",))
    seed_task(user, "Lab", tags=("school", "lab"))

    update_task(client, tags_update="home")

    assert tags_on(user, "Essay") == ["home"]
    assert tags_on(user, "Lab") == ["lab", "school"]


# --------------------------------------------------
# Status and the finished date
# --------------------------------------------------

def test_t_upd_08_finished_without_a_date_records_the_current_time(client, user):
    seed_task(user, "Essay")
    before = datetime.now().replace(microsecond=0)

    update_task(client, status_update="finished")

    row = task_of(user, "Essay")
    assert row["status"] == "finished"
    assert row["done"] is not None
    assert row["done"] >= before


def test_t_upd_09_finished_with_a_date_saves_that_date(client, user):
    seed_task(user, "Essay")

    update_task(client, status_update="finished", finished_update="2026-11-18")

    row = task_of(user, "Essay")
    assert row["status"] == "finished"
    assert row["done"] == datetime(2026, 11, 18)


def test_t_upd_10_reopening_a_finished_task_clears_the_done_date(client, user):
    seed_task(user, "Essay", status="finished", done=datetime(2026, 11, 18))

    update_task(client, status_update="in_progress")

    row = task_of(user, "Essay")
    assert row["status"] == "in progress"
    assert row["done"] is None


# --------------------------------------------------
# Invalid input changes nothing
# --------------------------------------------------

@pytest.mark.parametrize("changes, words", [
    ({"due_update": ""}, ("due", "required")),
    ({"due_update": "01/12/2026"}, ("YYYY-MM-DD",)),
    ({"start_update": "2026-12-05", "due_update": "2026-12-01"}, ("due", "before", "start")),
    ({"tags_update": "ok, " + "t" * 26}, ("tag", "25")),
    ({"finished_update": "2026-11-18"}, ("status", "finished")),
], ids=["no-due-date", "bad-date-format", "due-before-start", "long-tag",
        "finished-date-without-finished-status"])
def test_t_upd_11_invalid_updates_change_nothing(client, user, changes, words):
    """Each invalid update shows a message, and the task and its tags stay as they were."""
    seed_task(user, "Essay", tags=("school",))

    response = update_task(client, **changes)

    assert response.status_code == 200
    assert says(response, *words)
    row = task_of(user, "Essay")
    assert row["due"] == datetime(2026, 11, 30)
    assert row["status"] == "not started"
    assert tags_on(user, "Essay") == ["school"]


# --------------------------------------------------
# Which task gets updated
# --------------------------------------------------

def test_t_upd_12_a_task_that_does_not_exist_is_not_created(client, user):
    seed_task(user, "Essay")

    response = update_task(client, task_update="Ghost")

    assert says(response, "not found")
    assert [r["item"] for r in tasks_of(user)] == ["Essay"]


def test_t_upd_13_cannot_update_another_users_task_from_the_manage_page(client, user, other_user):
    seed_task(other_user, "Secret")

    response = update_task(client, task_update="Secret", due_update="2027-01-01",
                           status_update="finished")

    assert says(response, "not found")
    row = task_of(other_user, "Secret")
    assert row["due"] == datetime(2026, 11, 30)
    assert row["status"] == "not started"
    assert tasks_of(user) == []


def test_t_upd_14_cannot_open_or_post_another_users_task_on_the_edit_page(client, user, other_user):
    seed_task(other_user, "Secret")

    page = client.get("/manage-tasks/Secret", follow_redirects=True)
    post = update_task(client, url="/manage-tasks/Secret", task_update="Secret",
                       due_update="2027-01-01")

    assert page.request.path == "/manage-tasks"
    assert says(page, "not found")
    assert 'value="Secret"' not in raw(page)
    assert says(post, "not found")
    assert task_of(other_user, "Secret")["due"] == datetime(2026, 11, 30)


def test_t_upd_15_the_edit_page_does_not_rename_or_touch_another_task(client, user):
    """Posting a different name to a task's Edit page is refused, and neither task changes."""
    seed_task(user, "Essay")
    seed_task(user, "Lab")

    response = update_task(client, url="/manage-tasks/Essay", task_update="Lab",
                           due_update="2027-01-01")

    assert says(response, "cannot be changed")
    assert task_of(user, "Essay")["due"] == datetime(2026, 11, 30)
    assert task_of(user, "Lab")["due"] == datetime(2026, 11, 30)


def test_t_upd_16_logged_out_visitors_are_refused(user):
    seed_task(user, "Essay")
    visitor = flask_app.app.test_client()

    for url in ("/manage-tasks", "/manage-tasks/Essay"):
        response = visitor.post(url, data=update_form(due_update="2027-01-01"))
        assert response.status_code == 302 and "/login" in response.headers["Location"]

    assert task_of(user, "Essay")["due"] == datetime(2026, 11, 30)


@pytest.mark.parametrize("name", UNUSUAL_NAMES, ids=["quotes", "markup", "percent-and-comment"])
def test_t_upd_17_unusual_names_are_matched_as_plain_text(client, user, name):
    """Quotes, markup and SQL-looking text in a name update only that task and nothing else."""
    seed_task(user, name)
    seed_task(user, "Essay")

    update_task(client, task_update=name, due_update="2026-12-24")

    assert task_of(user, name)["due"] == datetime(2026, 12, 24)
    assert task_of(user, "Essay")["due"] == datetime(2026, 11, 30)
    assert len(tasks_of(user)) == 2


# --------------------------------------------------
# Cancel Update
# --------------------------------------------------

def cancel_link(response):
    """The href of the 'Cancel Update' link on the page, or None if there is no such link."""
    match = re.search(r'<a[^>]*href="([^"]*)"[^>]*>\s*Cancel Update\s*</a>', raw(response))
    return html.unescape(match.group(1)) if match else None


def test_t_upd_18_cancel_update_returns_to_an_empty_manage_tasks_form(client, user):
    """Cancel Update on a task's Edit page leads to plain Manage Tasks with every update field
    empty and the form posting to /manage-tasks, and nothing is saved."""
    seed_task(user, "Essay", started=datetime(2026, 11, 20), status="in progress",
              tags=("school",))

    edit_page = client.get("/manage-tasks/Essay")
    href = cancel_link(edit_page)
    assert href == "/manage-tasks"

    page = client.get(href)

    assert page.status_code == 200
    reader = read_form(page, "update-task")
    assert reader.action == "/manage-tasks"
    fields = {name: value for name, value in reader.inputs.items()
              if name not in ("submit", "csrf_token")}
    assert fields, "No update fields found on the page"
    assert all(value == "" for value in fields.values()), fields

    row = task_of(user, "Essay")
    assert row["started"] == datetime(2026, 11, 20)
    assert row["status"] == "in progress"
    assert tags_on(user, "Essay") == ["school"]
