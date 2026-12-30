# Integration tests for UC10 Delete a task (US10, with US2-A3, Q3, Q4, Q5, Q11).
#
# The Delete Task form on the Manage Tasks page is submitted through Flask's test client
# and the result is checked against a real MySQL test database. Nothing is mocked, except
# T-DEL-12, which swaps in a connection that fails the way an unreachable server does.
#
# Safety: refuses to run unless every connection setting is set in the shell and the
# database name contains "test", because the tests delete every user in it.

import os
import re
import sys
import uuid
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pymysql
import pytest

# --------------------------------------------------
# Safety checks (run before the app is imported, because importing it loads .env)
# --------------------------------------------------

REQUIRED_SETTINGS = (
    "SE101_DB_HOST", "SE101_DB_PORT", "SE101_DB_USER", "SE101_DB_PASSWORD",
    "SE101_DB_NAME", "SE101_DB_CA", "FLASK_SECRET_KEY",
)

_missing = [name for name in REQUIRED_SETTINGS if not os.environ.get(name)]
if _missing:
    pytest.exit("Refusing to run: set these in the shell first: " + ", ".join(_missing), returncode=2)

if "test" not in os.environ["SE101_DB_NAME"].lower():
    pytest.exit("Refusing to run: the database name must contain 'test' "
                f"(got '{os.environ['SE101_DB_NAME']}').", returncode=2)

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as flask_app  # noqa: E402
import db  # noqa: E402

# Kept so the helpers still reach the real database while a test swaps db.get_connection.
REAL_GET_CONNECTION = db.get_connection

DROP_ORDER = ("TaskTags", "Tags", "ToDoData", "Users")

pytestmark = pytest.mark.integration


# --------------------------------------------------
# Database helpers (these talk to the real test database, not through the app)
# --------------------------------------------------

def execute(sql, params=(), many=False):
    connection = REAL_GET_CONNECTION()
    try:
        with connection.cursor() as cursor:
            if many:
                cursor.executemany(sql, params)
            else:
                cursor.execute(sql, params)
            last_id = cursor.lastrowid
        connection.commit()
        return last_id
    finally:
        connection.close()


def query(sql, params=()):
    connection = REAL_GET_CONNECTION()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    finally:
        connection.close()


def create_user():
    return execute("INSERT INTO Users (username, password_hash) VALUES (%s, %s)",
                   (f"u_{uuid.uuid4().hex[:12]}", "not-a-real-hash"))


def insert_task(user_id, item, started=None, due=None, status="not started", tags=()):
    """Insert a task directly. 'finished' tasks get a done date (the schema's CHECK needs one)."""
    done = datetime(2026, 11, 1) if status == "finished" else None
    execute(
        "INSERT INTO ToDoData (item, started, due, done, status, user_id) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (item, started, due, done, status, user_id),
    )
    for name in tags:
        execute("INSERT INTO Tags (user_id, name) VALUES (%s, %s) "
                "ON DUPLICATE KEY UPDATE name = name", (user_id, name))
        execute("INSERT INTO TaskTags (user_id, item, tag_id) "
                "SELECT %s, %s, id FROM Tags WHERE user_id = %s AND name = %s",
                (user_id, item, user_id, name))


def task_names(user_id):
    """The names of every task this user has, read straight from the database."""
    rows = query("SELECT item FROM ToDoData WHERE user_id = %s ORDER BY item", (user_id,))
    return [row["item"] for row in rows]


def tag_links(user_id, item):
    """The names of the tags linked to one task, read straight from the database."""
    rows = query(
        "SELECT t.name FROM TaskTags tt JOIN Tags t ON t.id = tt.tag_id AND t.user_id = tt.user_id "
        "WHERE tt.user_id = %s AND tt.item = %s ORDER BY t.name", (user_id, item))
    return [row["name"] for row in rows]


def count_all_tasks():
    return query("SELECT COUNT(*) AS n FROM ToDoData")[0]["n"]


# --------------------------------------------------
# Fixtures
# --------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def schema():
    for table in DROP_ORDER:
        execute(f"DROP TABLE IF EXISTS {table}")
    flask_app.initialize_database()


@pytest.fixture(autouse=True)
def empty_database(schema):
    """Every test starts and ends with no users, so no tasks and no tags."""
    execute("DELETE FROM Users")
    yield
    execute("DELETE FROM Users")


@pytest.fixture(autouse=True)
def configure_testing():
    flask_app.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)


def sign_in(client, user_id):
    """Sign in by setting the session the way Flask-Login does."""
    with client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


@pytest.fixture
def user():
    return create_user()


@pytest.fixture
def client(user):
    test_client = flask_app.app.test_client()
    sign_in(test_client, user)
    return test_client


def client_for(user_id):
    test_client = flask_app.app.test_client()
    sign_in(test_client, user_id)
    return test_client


def post_delete(client, name, follow=False):
    return client.post("/delete", data={"task_delete": name}, follow_redirects=follow)


def text_of(response):
    return response.get_data(as_text=True)


# ---------- US10-A1 / UC10 main flow: an existing task is deleted ----------

@pytest.mark.smoke
def test_t_del_01_deleting_an_existing_task_removes_it_and_confirms(user, client):
    """T-DEL-01 (US10-A1, UC10 steps 4-5): the row is gone and Manage Tasks shows a confirmation."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))

    response = post_delete(client, "Homework")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/manage-tasks")
    assert task_names(user) == []

    page = client.get("/manage-tasks")
    assert "Task deleted successfully!" in text_of(page)


def test_t_del_02_the_task_no_longer_appears_on_the_all_tasks_page(user, client):
    """T-DEL-02 (US10-A1, UC10 postcondition): the task is gone from the All Tasks list."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))
    insert_task(user, "Laundry", due=datetime(2026, 12, 2))
    assert "Homework" in text_of(client.get("/tasks"))

    post_delete(client, "Homework")

    page = text_of(client.get("/tasks"))
    assert "Homework" not in page
    assert "Laundry" in page


def test_t_del_03_the_task_no_longer_appears_on_the_dashboard(user, client):
    """T-DEL-03 (US10-A1): a task due today shows on the dashboard before and not after."""
    insert_task(user, "Due today thing", due=datetime.now().replace(hour=12, minute=0, second=0, microsecond=0))
    assert "Due today thing" in text_of(client.get("/dashboard"))

    post_delete(client, "Due today thing")

    assert "Due today thing" not in text_of(client.get("/dashboard"))


def test_t_del_04_finished_and_in_progress_tasks_can_be_deleted_too(user, client):
    """T-DEL-04 (US10-A1): the status of the task makes no difference."""
    insert_task(user, "Done thing", due=datetime(2026, 11, 10), status="finished")
    insert_task(user, "Busy thing", due=datetime(2026, 11, 11), status="in progress")
    insert_task(user, "Fresh thing", due=datetime(2026, 11, 12), status="not started")

    post_delete(client, "Done thing")
    post_delete(client, "Busy thing")

    assert task_names(user) == ["Fresh thing"]


def test_t_del_05_only_the_named_task_is_deleted(user, client):
    """T-DEL-05 (US10-A1): the user's other tasks keep every value, including their tags."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1), tags=["school"])
    insert_task(user, "Homework 2", due=datetime(2026, 12, 2), tags=["school", "math"])
    insert_task(user, "Laundry", started=datetime(2026, 11, 20), due=datetime(2026, 12, 3),
                status="in progress")

    post_delete(client, "Homework")

    assert task_names(user) == ["Homework 2", "Laundry"]
    assert tag_links(user, "Homework 2") == ["math", "school"]
    laundry = query("SELECT status, due FROM ToDoData WHERE user_id = %s AND item = 'Laundry'", (user,))[0]
    assert laundry["status"] == "in progress"
    assert laundry["due"] == datetime(2026, 12, 3)


def test_t_del_06_tag_links_go_with_the_task_and_other_tasks_keep_the_shared_tag(user, client):
    """T-DEL-06 (US10-A1, schema ON DELETE CASCADE): no orphaned TaskTags rows are left behind."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1), tags=["school", "urgent"])
    insert_task(user, "Essay", due=datetime(2026, 12, 2), tags=["school"])

    post_delete(client, "Homework")

    assert tag_links(user, "Homework") == []
    assert query("SELECT COUNT(*) AS n FROM TaskTags WHERE user_id = %s AND item = 'Homework'",
                 (user,))[0]["n"] == 0
    assert tag_links(user, "Essay") == ["school"]


def test_t_del_07_spaces_around_the_typed_name_are_ignored(user, client):
    """T-DEL-07 (US10-A1): '  Essay  ' deletes 'Essay'."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1))

    response = post_delete(client, "  Essay  ")

    assert response.status_code == 302
    assert task_names(user) == []


def test_t_del_08_a_task_can_be_added_again_after_it_is_deleted(user, client):
    """T-DEL-08 (US10-A1): the name is free again, so no stale row blocks a new task."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1), tags=["school"])

    post_delete(client, "Essay")
    insert_task(user, "Essay", due=datetime(2026, 12, 5))

    assert task_names(user) == ["Essay"]
    assert tag_links(user, "Essay") == []  # the old tag link did not come back


# ---------- US10-A2 / UC10 E1: the name does not exist ----------

def test_t_del_09_unknown_name_tells_the_user_and_changes_nothing(user, client):
    """T-DEL-09 (US10-A2, UC10 E1): a message names the task and nothing is deleted."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1), tags=["school"])

    response = post_delete(client, "Nonexistent")

    assert response.status_code == 200  # shown again, not redirected
    assert "does not exist" in text_of(response)
    assert "Nonexistent" in text_of(response)
    assert "Task deleted successfully!" not in text_of(response)
    assert task_names(user) == ["Homework"]
    assert tag_links(user, "Homework") == ["school"]


def test_t_del_10_deleting_the_same_task_twice_gives_an_error_the_second_time(user, client):
    """T-DEL-10 (UC10 E1): 'the task is already gone' shows the same does-not-exist message."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))

    first = post_delete(client, "Homework")
    second = post_delete(client, "Homework")

    assert first.status_code == 302
    assert second.status_code == 200
    assert "does not exist" in text_of(second)


def test_t_del_11_a_blank_or_missing_name_is_refused_before_the_database(user, client):
    """T-DEL-11 (US10-A2): empty, spaces-only and missing names say a name is required."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))

    for data in ({}, {"task_delete": ""}, {"task_delete": "     "}):
        response = client.post("/delete", data=data)

        assert response.status_code == 200
        assert "Task name is required." in text_of(response)

    assert task_names(user) == ["Homework"]


def test_t_del_12_a_name_over_255_characters_is_refused_and_255_works(user, client):
    """T-DEL-12 (US10-A2): the form limit matches the ToDoData.item column."""
    long_name = "x" * 255
    insert_task(user, long_name, due=datetime(2026, 12, 1))

    too_long = post_delete(client, "x" * 256)
    assert too_long.status_code == 200
    assert task_names(user) == [long_name]

    exact = post_delete(client, long_name)
    assert exact.status_code == 302
    assert task_names(user) == []


# ---------- US10-A3 / US2-A2 / Q4: other users are untouched ----------

def test_t_del_13_deleting_a_task_never_touches_another_users_task_of_the_same_name(user, client):
    """T-DEL-13 (US10-A3): both users have 'Homework'; one deletes theirs; the other's is intact."""
    other = create_user()
    insert_task(user, "Homework", due=datetime(2026, 12, 1), tags=["mine"])
    insert_task(other, "Homework", due=datetime(2026, 12, 9), status="in progress", tags=["theirs"])

    post_delete(client, "Homework")

    assert task_names(user) == []
    assert task_names(other) == ["Homework"]
    assert tag_links(other, "Homework") == ["theirs"]
    row = query("SELECT status, due FROM ToDoData WHERE user_id = %s", (other,))[0]
    assert row["status"] == "in progress"
    assert row["due"] == datetime(2026, 12, 9)


def test_t_del_14_a_user_cannot_delete_a_task_that_only_another_user_has(user, client):
    """T-DEL-14 (US10-A3, US2-A2, Q4): the name belongs to someone else, so it does not exist here."""
    other = create_user()
    insert_task(other, "Secret plan", due=datetime(2026, 12, 1), tags=["private"])

    response = post_delete(client, "Secret plan")

    assert response.status_code == 200
    assert "does not exist" in text_of(response)
    assert task_names(other) == ["Secret plan"]
    assert tag_links(other, "Secret plan") == ["private"]


def test_t_del_15_one_delete_changes_exactly_one_row_in_the_whole_database(user, client):
    """T-DEL-15 (US10-A3): 3 users, 4 tasks each; one delete leaves 11 rows."""
    others = [create_user(), create_user()]
    for owner in [user, *others]:
        for name in ("Homework", "Laundry", "Essay", "Taxes"):
            insert_task(owner, name, due=datetime(2026, 12, 1))
    assert count_all_tasks() == 12

    post_delete(client, "Homework")

    assert count_all_tasks() == 11
    assert "Homework" not in task_names(user)
    for other in others:
        assert task_names(other) == ["Essay", "Homework", "Laundry", "Taxes"]


# ---------- UC10 Al2 / US2-A3 / Q3: protected route ----------

def test_t_del_16_logged_out_visitor_is_redirected_and_nothing_is_deleted(user):
    """T-DEL-16 (UC10 Al2, US2-A3, Q3): without a session /delete refuses and redirects to log in."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))
    anonymous = flask_app.app.test_client()

    response = anonymous.post("/delete", data={"task_delete": "Homework"})

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
    assert task_names(user) == ["Homework"]


def test_t_del_17_a_post_without_the_security_token_deletes_nothing(user):
    """T-DEL-17 (Q3): with CSRF protection on, a forged post is refused; the real form's post works."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))
    flask_app.app.config.update(WTF_CSRF_ENABLED=True)
    client = client_for(user)

    forged = client.post("/delete", data={"task_delete": "Homework"})
    assert forged.status_code in (200, 400)
    assert "Task deleted successfully!" not in text_of(forged)
    assert task_names(user) == ["Homework"]

    # The token the rendered Delete Task form carries is accepted.
    page = text_of(client.get("/manage-tasks"))
    token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page) \
        or re.search(r'value="([^"]+)"[^>]*name="csrf_token"', page)
    assert token, "the Delete Task form has no csrf_token field"

    real = client.post("/delete", data={"task_delete": "Homework", "csrf_token": token.group(1)})
    assert real.status_code == 302
    assert task_names(user) == []


# ---------- Manage Tasks page: the form and the exit path ----------

def test_t_del_18_the_page_form_posts_the_field_the_route_reads(user, client):
    """T-DEL-18 (UC10 step 1): the rendered Delete Task form posts to /delete with the task_delete field."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))

    page = text_of(client.get("/manage-tasks"))
    form = re.search(r'<div id\s*=\s*"delete-task">(.*?)</div>', page, re.S)

    assert form, "no Delete Task section on the page"
    assert 'action="/delete"' in form.group(1)
    assert 'method="post"' in form.group(1)
    assert 'name="task_delete"' in form.group(1)

    # Submitting what the form itself offers deletes the task.
    assert post_delete(client, "Homework").status_code == 302
    assert task_names(user) == []


def test_t_del_19_opening_or_leaving_the_page_without_submitting_deletes_nothing(user, client):
    """T-DEL-19 (UC10 Al1): viewing Manage Tasks, even with a task name in the URL, changes nothing."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1), tags=["school"])

    client.get("/manage-tasks")
    client.get("/manage-tasks?item=Homework")
    client.get("/tasks")

    assert task_names(user) == ["Homework"]
    assert tag_links(user, "Homework") == ["school"]


def test_t_del_20_a_get_request_to_the_delete_route_is_not_allowed_and_deletes_nothing(user, client):
    """T-DEL-20: a link or an image tag cannot delete a task, only a form post can."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))

    response = client.get("/delete?task_delete=Homework")

    assert response.status_code == 405
    assert task_names(user) == ["Homework"]


def test_t_del_21_after_an_error_the_add_and_update_forms_are_still_shown(user, client):
    """T-DEL-21: a failed delete re-renders the page with all three forms present."""
    response = post_delete(client, "Nonexistent")
    page = text_of(response)

    assert 'id = "add-task"' in page or 'id="add-task"' in page
    assert 'id = "update-task"' in page or 'id="update-task"' in page
    assert 'id = "delete-task"' in page or 'id="delete-task"' in page


# ---------- Q5: hostile names ----------

def test_t_del_22_sql_in_the_name_is_treated_as_text_and_deletes_only_that_task(user, client):
    """T-DEL-22 (Q5): a name full of SQL deletes the one task with that exact name and drops nothing."""
    nasty = "x'); DROP TABLE ToDoData;--"
    insert_task(user, nasty, due=datetime(2026, 12, 1))
    insert_task(user, "Keep me", due=datetime(2026, 12, 1))

    response = post_delete(client, nasty)

    assert response.status_code == 302
    assert task_names(user) == ["Keep me"]  # the table still exists and still has the other task


def test_t_del_23_a_wildcard_or_or_clause_in_the_name_deletes_nothing(user, client):
    """T-DEL-23 (Q5): '%' and "' OR '1'='1" are plain text, not patterns, so no other task is hit."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1))
    insert_task(user, "Laundry", due=datetime(2026, 12, 2))

    for hostile in ("%", "Home%", "' OR '1'='1", "Homework' OR user_id = user_id --"):
        response = post_delete(client, hostile)
        assert response.status_code == 200
        assert "does not exist" in text_of(response)

    assert task_names(user) == ["Homework", "Laundry"]


def test_t_del_24_markup_in_the_name_is_shown_as_text_in_the_error_message(user, client):
    """T-DEL-24 (Q5): the does-not-exist message escapes what the user typed."""
    response = post_delete(client, "<script>alert(1)</script>")
    page = text_of(response)

    assert response.status_code == 200
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page


def test_t_del_25_a_task_whose_name_contains_markup_can_be_deleted(user, client):
    """T-DEL-25 (Q5, US10-A1): quotes, angle brackets and unicode names delete like any other."""
    names_to_delete = ["<b>bold</b>", "O'Brien's \"report\"", "Café ☕ 日本語"]
    for name in names_to_delete:
        insert_task(user, name, due=datetime(2026, 12, 1))

    for name in names_to_delete:
        assert post_delete(client, name).status_code == 302

    assert task_names(user) == []


# ---------- UC10 E2 / Q11: database unreachable ----------

def test_t_del_26_database_down_shows_a_clear_message_and_deletes_nothing(user, client):
    """T-DEL-26 (UC10 E2, Q11): a failing connection gives a message, no 500 page, and the task stays.

    db.get_connection is swapped for one that raises, the way an unreachable server does.
    """
    insert_task(user, "Homework", due=datetime(2026, 12, 1), tags=["school"])

    def unreachable(*args, **kwargs):
        raise pymysql.err.OperationalError(2003, "Can't connect to MySQL server")

    with patch.object(db, "get_connection", unreachable):
        response = post_delete(client, "Homework")

    page = text_of(response)
    assert response.status_code == 200
    assert "Database error encountered. Nothing was deleted." in page
    assert "Traceback" not in page
    assert "Task deleted successfully!" not in page
    assert "does not exist" not in page  # not misreported as a missing task

    # The database is back: the task is exactly as it was.
    assert task_names(user) == ["Homework"]
    assert tag_links(user, "Homework") == ["school"]


def test_t_del_27_a_failure_during_the_statement_leaves_the_task_in_place(user, client):
    """T-DEL-27 (UC10 E2): the connection drops while the DELETE runs; nothing is half-deleted."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1), tags=["school"])

    class DroppingConnection:
        """A real connection whose DELETE fails the way a lost connection does."""

        def __init__(self):
            self._real = REAL_GET_CONNECTION()

        def cursor(self, *args, **kwargs):
            real_cursor = self._real.cursor(*args, **kwargs)
            outer = self

            class Cursor:
                def __enter__(self):
                    return self

                def __exit__(self, *exc):
                    real_cursor.close()

                def execute(self, sql, params=None):
                    if sql.lstrip().upper().startswith("DELETE"):
                        raise pymysql.err.OperationalError(2013, "Lost connection to MySQL server")
                    return real_cursor.execute(sql, params)

                def __getattr__(self, name):
                    return getattr(real_cursor, name)

            return Cursor()

        def __getattr__(self, name):
            return getattr(self._real, name)

    with patch.object(db, "get_connection", lambda: DroppingConnection()):
        response = post_delete(client, "Homework")

    assert response.status_code == 200
    assert "Database error encountered. Nothing was deleted." in text_of(response)
    assert task_names(user) == ["Homework"]
    assert tag_links(user, "Homework") == ["school"]

# ---------- UC10 step 2 / US10-A1: confirmation ----------
def test_t_del_28_the_delete_form_asks_for_confirmation_before_submitting(user, client):
    """T-DEL-28 (UC10 step 2, US10-A1): the form carries a confirm step (e.g. a JavaScript confirm)."""
    page = text_of(client.get("/manage-tasks"))
    form = re.search(r'<div id\s*=\s*"delete-task">(.*?)</div>', page, re.S)

    assert form, "no Delete Task section on the page"
    assert "confirm(" in form.group(1)