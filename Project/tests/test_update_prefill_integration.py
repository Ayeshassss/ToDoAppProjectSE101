# Integration tests for issue 63: the Update form on Manage Tasks fills in the chosen task's
# current values, so saving one change no longer clears the fields the user did not re-enter
# (the problem found in the whole-project system run, S-SYS-04).
#
# The page hands every task's current values to its script in a JSON block
# (<script id="update-task-data">). The test client cannot run the script, so these tests read
# that block, check it against the real MySQL database, and post the form the way the browser
# does once the script has filled it in. Nothing is mocked.
#
# Safety: these tests run on the shared team database, like test_update_integration.py.
# They never create, drop or change tables. Each test creates two temporary users
# (upd63_owner_..., upd63_other_...) and deletes only those users afterwards; their tasks and
# tags go with them through ON DELETE CASCADE. No other user's data is read or changed.
#
# Run with:  python -m pytest tests/test_update_prefill_integration.py -v

import json
import os
import re
import sys
import uuid
from datetime import datetime
from pathlib import Path

import pytest

REQUIRED_SETTINGS = (
    "SE101_DB_HOST", "SE101_DB_PORT", "SE101_DB_USER", "SE101_DB_PASSWORD",
    "SE101_DB_NAME", "SE101_DB_CA", "FLASK_SECRET_KEY",
)

_missing = [name for name in REQUIRED_SETTINGS if not os.environ.get(name)]
if _missing:
    pytest.skip("Update prefill integration tests need these set in the shell: "
                + ", ".join(_missing), allow_module_level=True)

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as flask_app  # noqa: E402
import db  # noqa: E402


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


def seed_task(user_id, item, due=datetime(2026, 12, 10), started=None,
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
                               (f"upd63_{label}_{suffix}", "integration-test-only")))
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
# Page helpers
# --------------------------------------------------

DATA_BLOCK = re.compile(
    r'<script id="update-task-data" type="application/json">(.*?)</script>', re.S)


def raw(response):
    return response.get_data(as_text=True)


def data_block(response):
    """The text of the JSON block the page gives its script."""
    match = DATA_BLOCK.search(raw(response))
    assert match, "no update-task-data block on the page"
    return match.group(1)


def prefill_data(response):
    """The task values the page's script uses to fill in the Update form, keyed by task name."""
    return json.loads(data_block(response))


def tag_set(text):
    """Tags as a set: the query joins them with commas in no fixed order."""
    return {t for t in (text or "").split(",") if t}


def form_filled_from(values, item, **changes):
    """The Update form as the browser sends it after the script fills it in for `item`,
    with only `changes` edited by the user."""
    data = {"task_update": item, "tags_update": values["tags"],
            "status_update": values["status"], "start_update": values["started"],
            "due_update": values["due"], "finished_update": values["finished"]}
    data.update(changes)
    return data


# --------------------------------------------------
# The values the page hands to the Update form
# --------------------------------------------------

def test_t_upd_19_manage_page_carries_every_current_value_of_each_task(client, user):
    """US11-A1, UC7 step 2: Manage Tasks gives the Update form each task's current tags, status,
    start, due and finished dates, in the form's own formats."""
    seed_task(user, "Essay", started=datetime(2026, 11, 20), due=datetime(2026, 12, 5),
              status="in progress", tags=("school", "writing"))
    seed_task(user, "Report", started=datetime(2026, 11, 1), due=datetime(2026, 11, 25),
              status="finished", done=datetime(2026, 11, 24))

    data = prefill_data(client.get("/manage-tasks"))

    assert set(data) == {"Essay", "Report"}
    essay = data["Essay"]
    assert tag_set(essay["tags"]) == {"school", "writing"}
    assert (essay["status"], essay["started"], essay["due"], essay["finished"]) == (
        "in_progress", "2026-11-20", "2026-12-05", "")
    report = data["Report"]
    assert (report["tags"], report["status"], report["started"], report["due"],
            report["finished"]) == ("", "finished", "2026-11-01", "2026-11-25", "2026-11-24")


def test_t_upd_20_empty_optional_fields_are_handed_over_as_blank(client, user):
    """US8-A1, UC7 step 2: a task with no tags, no start date and no finished date gives blank
    values, not "None" or an error."""
    seed_task(user, "Essay")

    response = client.get("/manage-tasks")

    assert response.status_code == 200
    assert prefill_data(response)["Essay"] == {
        "tags": "", "status": "not_started", "started": "", "due": "2026-12-10", "finished": ""}


def test_t_upd_21_only_the_signed_in_users_tasks_are_handed_over(client, user, other_user):
    """US2-A2, Q4: the data block holds only this user's tasks. Another user's task of the same
    name, with different values, and their other tasks never appear."""
    seed_task(user, "Essay", status="in progress", tags=("mine",))
    seed_task(other_user, "Essay", started=datetime(2026, 10, 1), due=datetime(2027, 1, 15),
              status="not started", tags=("theirs",))
    seed_task(other_user, "Secret plan", tags=("private",))

    block = data_block(client.get("/manage-tasks"))
    data = json.loads(block)

    assert set(data) == {"Essay"}
    assert data["Essay"]["status"] == "in_progress"
    assert tag_set(data["Essay"]["tags"]) == {"mine"}
    for leaked in ("Secret plan", "theirs", "private", "2027-01-15"):
        assert leaked not in block


def test_t_upd_22_hostile_names_and_tags_stay_inside_the_data_block(client, user):
    """Q5: a task name and tag containing markup cannot close the script block early, and read
    back exactly."""
    name = "</script><script>alert(1)</script>"
    tag = "<b>x</b>"
    seed_task(user, name, tags=(tag,))

    response = client.get("/manage-tasks")
    block = data_block(response)

    assert "<" not in block and ">" not in block
    data = json.loads(block)
    assert set(data) == {name}
    assert tag_set(data[name]["tags"]) == {tag}
    assert "<script>alert(1)</script>" not in raw(response)


def test_t_upd_23_edit_page_carries_the_same_values(client, user):
    """UC7 Al1: a task's own Edit page (/manage-tasks/<item>) hands over the same values as
    Manage Tasks, so its Update form is filled in the same way."""
    seed_task(user, "Essay", started=datetime(2026, 11, 20), due=datetime(2026, 12, 5),
              status="in progress", tags=("school",))

    on_manage = prefill_data(client.get("/manage-tasks"))
    on_edit = prefill_data(client.get("/manage-tasks/Essay"))

    assert on_edit == on_manage


# --------------------------------------------------
# Saving one change keeps the others (the S-SYS-04 problem)
# --------------------------------------------------

def test_t_upd_24_changing_only_the_due_date_keeps_every_other_value(client, user):
    """US11-A1, UC7, S-SYS-04: choose a task, change only its due date and save. Its tags, status
    and start date are kept, and only the due date changes."""
    seed_task(user, "Essay", started=datetime(2026, 11, 20), due=datetime(2026, 12, 5),
              status="in progress", tags=("school", "writing"))
    values = prefill_data(client.get("/manage-tasks"))["Essay"]

    response = client.post("/manage-tasks",
                           data=form_filled_from(values, "Essay", due_update="2026-12-12"),
                           follow_redirects=True)

    assert response.status_code == 200
    assert "Task updated successfully!" in raw(response)
    row = task_of(user, "Essay")
    assert row["due"] == datetime(2026, 12, 12)
    assert row["started"] == datetime(2026, 11, 20)
    assert row["status"] == "in progress"
    assert row["done"] is None
    assert tags_on(user, "Essay") == ["school", "writing"]


def test_t_upd_25_changing_only_the_status_keeps_tags_and_dates(client, user):
    """US15-A3, UC7: change only the status of a task; its tags and dates are kept."""
    seed_task(user, "Essay", started=datetime(2026, 11, 20), due=datetime(2026, 12, 5),
              status="not started", tags=("school",))
    values = prefill_data(client.get("/manage-tasks"))["Essay"]

    client.post("/manage-tasks",
                data=form_filled_from(values, "Essay", status_update="in_progress"),
                follow_redirects=True)

    row = task_of(user, "Essay")
    assert row["status"] == "in progress"
    assert (row["started"], row["due"]) == (datetime(2026, 11, 20), datetime(2026, 12, 5))
    assert tags_on(user, "Essay") == ["school"]


def test_t_upd_26_clearing_a_field_on_purpose_still_clears_it(client, user):
    """US4-A3, US11-A1: the fix keeps deliberate removals working. Emptying the tags box and the
    start date on purpose removes them and keeps the rest."""
    seed_task(user, "Essay", started=datetime(2026, 11, 20), due=datetime(2026, 12, 5),
              status="in progress", tags=("school",))
    values = prefill_data(client.get("/manage-tasks"))["Essay"]

    client.post("/manage-tasks",
                data=form_filled_from(values, "Essay", tags_update="", start_update=""),
                follow_redirects=True)

    row = task_of(user, "Essay")
    assert row["started"] is None
    assert tags_on(user, "Essay") == []
    assert (row["due"], row["status"]) == (datetime(2026, 12, 5), "in progress")


def test_t_upd_27_the_handed_over_values_follow_each_update(client, user):
    """US11-A1: after an update, Manage Tasks hands over the new values, not the old ones, so
    a second change starts from the saved task."""
    seed_task(user, "Essay", started=datetime(2026, 11, 20), due=datetime(2026, 12, 5),
              status="not started", tags=("school",))
    values = prefill_data(client.get("/manage-tasks"))["Essay"]
    client.post("/manage-tasks",
                data=form_filled_from(values, "Essay", due_update="2026-12-12",
                                      tags_update="school, urgent"),
                follow_redirects=True)

    after = prefill_data(client.get("/manage-tasks"))["Essay"]

    assert after["due"] == "2026-12-12"
    assert tag_set(after["tags"]) == {"school", "urgent"}
    assert (after["status"], after["started"]) == ("not_started", "2026-11-20")
