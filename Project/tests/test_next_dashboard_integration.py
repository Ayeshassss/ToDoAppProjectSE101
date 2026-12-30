
"""Real MySQL integration tests for Issue #26: Dashboard Next Task.

No database functions or routes are mocked. Run only on an isolated test
MySQL database with the application's tables already initialized.
"""

import os
import sys
import uuid
from datetime import datetime, timedelta
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Skip this module only, so ordinary unit-test runs can continue.
DB_NAME = os.environ.get("SE101_DB_NAME", "")
REQUIRED = (
    "SE101_DB_HOST",
    "SE101_DB_PORT",
    "SE101_DB_NAME",
    "SE101_DB_USER",
    "SE101_DB_PASSWORD",
    "SE101_DB_CA",
    "FLASK_SECRET_KEY",
)

if any(not os.environ.get(k) for k in REQUIRED):
    pytest.skip(
        "Missing required database environment variables",
        allow_module_level=True,
    )

from app import app
from db import get_connection
from todo import next_for_user


def sql(statement, params=(), fetch=False):
    """Execute real SQL and return query rows or last inserted ID."""
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(statement, params)
            result = cursor.fetchall() if fetch else cursor.lastrowid

        connection.commit()
        return result

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def due_in(days):
    """Use a fixed clock time to make relative due dates unambiguous."""
    return datetime.now().replace(
        hour=12,
        minute=0,
        second=0,
        microsecond=0,
    ) + timedelta(days=days)


def create_task(
    user_id,
    name,
    *,
    due=None,
    started=None,
    status="not started",
    tags=(),
):
    done = datetime(2020, 1, 1) if status == "finished" else None

    sql(
        "INSERT INTO ToDoData "
        "(user_id, item, started, due, done, status) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (user_id, name, started, due, done, status),
    )

    for tag in tags:
        sql(
            "INSERT INTO Tags (user_id, name) VALUES (%s, %s) "
            "ON DUPLICATE KEY UPDATE name = name",
            (user_id, tag),
        )

        sql(
            "INSERT INTO TaskTags (user_id, item, tag_id) "
            "SELECT %s, %s, id FROM Tags "
            "WHERE user_id = %s AND name = %s",
            (user_id, name, user_id, tag),
        )


def task_row(user_id, name):
    rows = sql(
        "SELECT item, due, started, done, status "
        "FROM ToDoData WHERE user_id = %s AND item = %s",
        (user_id, name),
        fetch=True,
    )

    assert len(rows) == 1
    return rows[0]


class InputReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inputs = []

    def handle_starttag(self, tag, attrs):
        if tag == "input":
            self.inputs.append(dict(attrs))


def next_section(response):
    """Restrict assertions to the Next panel, not Today/Upcoming."""
    page = response.get_data(as_text=True)

    assert 'id="next-suggest"' in page

    return unescape(
        page.split('id="next-suggest"', 1)[1]
        .split('id="upcoming"', 1)[0]
    )


def token_from_section(section):
    parser = InputReader()
    parser.feed(section)

    tokens = [
        inp.get("value")
        for inp in parser.inputs
        if inp.get("name") == "csrf_token"
    ]

    assert len(tokens) == 1
    return tokens[0]


# ============================================================
# Database fixtures
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def database_ready():
    """Confirm the connected DB is an isolated test DB; never reset it."""
    rows = sql("SELECT DATABASE() AS name", fetch=True)
    actual = rows[0]["name"]

    assert actual == DB_NAME
    

    for table in ("Users", "ToDoData", "Tags", "TaskTags"):
        assert sql(
            "SHOW TABLES LIKE %s",
            (table,),
            fetch=True,
        ), table


@pytest.fixture
def users(database_ready):
    """Create only test-owned users; delete only those users afterward."""
    suffix = uuid.uuid4().hex[:16]
    ids = []

    try:
        for label in ("owner", "other"):
            ids.append(
                sql(
                    "INSERT INTO Users (username, password_hash) "
                    "VALUES (%s, %s)",
                    (
                        f"next26_{label}_{suffix}",
                        "integration-test-only",
                    ),
                )
            )

        yield ids[0], ids[1]

    finally:
        # The schema cascades deletion to these users' tasks and tags.
        # No unrelated users or tables are deleted.
        for user_id in reversed(ids):
            sql(
                "DELETE FROM Users WHERE id = %s",
                (user_id,),
            )


@pytest.fixture
def client(users):
    old_config = app.config.copy()
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=True,
    )

    try:
        with app.test_client() as browser:
            with browser.session_transaction() as session:
                session["_user_id"] = str(users[0])
                session["_fresh"] = True

            yield browser

    finally:
        app.config.clear()
        app.config.update(old_config)


# ============================================================
# Test 1: Real MySQL connection
# ============================================================

@pytest.mark.integration
def test_t_next_01_mysql_connection(database_ready):
    assert sql(
        "SELECT 1 AS alive",
        fetch=True,
    )[0]["alive"] == 1


# ============================================================
# Test 2: Earliest due date wins
# ============================================================

@pytest.mark.integration
def test_t_next_02_earliest_due_date_wins(users):
    owner, _ = users

    create_task(
        owner,
        "Late",
        due=due_in(30),
    )

    create_task(
        owner,
        "Soon",
        due=due_in(8),
    )

    assert next_for_user(owner)["item"] == "Soon"


# ============================================================
# Test 3: Overdue tasks can be suggested
# ============================================================

@pytest.mark.integration
def test_t_next_03_overdue_task_is_suggested(users):
    owner, _ = users

    create_task(
        owner,
        "Tomorrow",
        due=due_in(1),
    )

    create_task(
        owner,
        "Overdue",
        due=due_in(-3),
    )

    assert next_for_user(owner)["item"] == "Overdue"


# ============================================================
# Test 4: Due date ties use earliest start date
# ============================================================

@pytest.mark.integration
def test_t_next_04_due_date_tie_breaks_by_earliest_start(users):
    owner, _ = users
    due = due_in(5)

    create_task(
        owner,
        "B",
        due=due,
        started=due_in(-1),
    )

    create_task(
        owner,
        "A",
        due=due,
        started=due_in(-5),
    )

    assert next_for_user(owner)["item"] == "A"


# ============================================================
# Test 5: Full ties use alphabetical order
# ============================================================

@pytest.mark.integration
def test_t_next_05_full_tie_breaks_alphabetically(users):
    owner, _ = users
    due = due_in(4)
    started = due_in(-3)

    create_task(
        owner,
        "Zebra",
        due=due,
        started=started,
    )

    create_task(
        owner,
        "Alpha",
        due=due,
        started=started,
    )

    assert next_for_user(owner)["item"] == "Alpha"


# ============================================================
# Test 6: Missing start dates come last
# ============================================================

@pytest.mark.integration
def test_t_next_06_missing_start_date_comes_last(users):
    owner, _ = users
    due = due_in(4)

    create_task(
        owner,
        "A no start",
        due=due,
        started=None,
    )

    create_task(
        owner,
        "Z has start",
        due=due,
        started=due_in(-2),
    )

    assert next_for_user(owner)["item"] == "Z has start"


# ============================================================
# Test 7: Missing due dates come last
# ============================================================

@pytest.mark.integration
def test_t_next_07_missing_due_date_comes_last(users):
    owner, _ = users

    create_task(
        owner,
        "A no due",
        due=None,
    )

    create_task(
        owner,
        "Z with due",
        due=due_in(100),
    )

    assert next_for_user(owner)["item"] == "Z with due"


# ============================================================
# Test 8: A task without a due date can be suggested
# ============================================================

@pytest.mark.integration
def test_t_next_08_only_undated_task_can_be_suggested(users):
    owner, _ = users

    create_task(
        owner,
        "Undated",
        due=None,
    )

    result = next_for_user(owner)

    assert result["item"] == "Undated"
    assert result["due"] is None


# ============================================================
# Test 9: Finished tasks are excluded
# ============================================================

@pytest.mark.integration
def test_t_next_09_finished_task_is_never_suggested(users):
    owner, _ = users

    create_task(
        owner,
        "Already finished",
        due=due_in(-20),
        status="finished",
    )

    create_task(
        owner,
        "Still open",
        due=due_in(10),
    )

    assert next_for_user(owner)["item"] == "Still open"


# ============================================================
# Test 10: No unfinished tasks
# ============================================================

@pytest.mark.integration
def test_t_next_10_no_unfinished_tasks_returns_none(users):
    owner, _ = users

    create_task(
        owner,
        "Finished",
        due=due_in(-1),
        status="finished",
    )

    assert next_for_user(owner) is None


# ============================================================
# Test 11: User-specific task suggestions
# ============================================================

@pytest.mark.integration
def test_t_next_11_tasks_are_scoped_to_the_logged_in_user(users):
    owner, other = users

    create_task(
        owner,
        "My task",
        due=due_in(15),
    )

    create_task(
        other,
        "Other user's task",
        due=due_in(-30),
    )

    assert next_for_user(owner)["item"] == "My task"


# ============================================================
# Test 12: Dashboard renders Next task details
# ============================================================

@pytest.mark.smoke
@pytest.mark.integration
def test_t_next_12_dashboard_renders_next_task_details(users, client):
    owner, other = users
    due = due_in(20)

    create_task(
        owner,
        "My next assignment",
        due=due,
        started=due_in(-2),
        status="in progress",
        tags=("school",),
    )

    create_task(
        other,
        "Private other task",
        due=due_in(-10),
    )

    response = client.get("/dashboard")

    assert response.status_code == 200

    section = next_section(response)

    assert "My next assignment" in section
    assert due.strftime("%Y-%m-%d") in section
    assert "In Progress" in section
    assert "school" in section
    assert "Private other task" not in section

    assert (
        "/manage-tasks/" + quote("My next assignment")
        in section
    )

    assert 'action="/finish-task"' in section
    assert 'value="My next assignment"' in section
    assert token_from_section(section)


# ============================================================
# Test 13: Dashboard empty state
# ============================================================

@pytest.mark.integration
def test_t_next_13_dashboard_shows_empty_state(users, client):
    response = client.get("/dashboard")

    assert response.status_code == 200

    assert (
        "No unfinished tasks. You're all caught up!"
        in next_section(response)
    )


# ============================================================
# Test 14: Dashboard requires login
# ============================================================

@pytest.mark.integration
def test_t_next_14_dashboard_requires_login():
    with app.test_client() as anonymous:
        response = anonymous.get("/dashboard")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


# ============================================================
# Test 15: Finishing suggestion updates Next
# ============================================================

@pytest.mark.integration
def test_t_next_15_finishing_suggestion_updates_database_and_next(
    users,
    client,
):
    owner, _ = users

    create_task(
        owner,
        "First suggestion",
        due=due_in(10),
    )

    create_task(
        owner,
        "Second suggestion",
        due=due_in(20),
    )

    page = client.get("/dashboard")
    section = next_section(page)

    assert "First suggestion" in section

    token = token_from_section(section)

    response = client.post(
        "/finish-task",
        data={
            "item": "First suggestion",
            "csrf_token": token,
        },
    )

    assert response.status_code == 302

    saved = task_row(
        owner,
        "First suggestion",
    )

    assert saved["status"] == "finished"
    assert saved["done"] is not None

    updated = next_section(
        client.get("/dashboard")
    )

    assert "Second suggestion" in updated
    assert "First suggestion" not in updated


# ============================================================
# Test 16: Viewing the Dashboard is read-only
# ============================================================

@pytest.mark.integration
def test_t_next_16_viewing_does_not_modify_database(users, client):
    owner, _ = users

    create_task(
        owner,
        "Read only",
        due=due_in(2),
        started=due_in(-1),
    )

    before = task_row(
        owner,
        "Read only",
    )

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert "Read only" in next_section(response)

    assert task_row(
        owner,
        "Read only",
    ) == before


# ============================================================
# Test 17: Edit link opens the correct task
# ============================================================

@pytest.mark.integration
def test_t_next_17_edit_link_opens_existing_task(users, client):
    owner, _ = users

    create_task(
        owner,
        "Edit next task",
        due=due_in(3),
        tags=("school",),
    )

    page = client.get("/dashboard")

    assert (
        "/manage-tasks/Edit%20next%20task"
        in next_section(page)
    )

    edit = client.get(
        "/manage-tasks/Edit%20next%20task"
    )

    assert edit.status_code == 200

    assert "Edit next task" in unescape(
        edit.get_data(as_text=True)
    )


# ============================================================
# Test 18: Missing due date has a clear label
# ============================================================

@pytest.mark.integration
def test_t_next_18_undated_task_has_clear_label(users, client):
    owner, _ = users

    create_task(
        owner,
        "Undated assignment",
        due=None,
    )

    response = client.get("/dashboard")

    assert response.status_code == 200

    section = next_section(response)

    assert "Undated assignment" in section
    assert "No due date" in section
