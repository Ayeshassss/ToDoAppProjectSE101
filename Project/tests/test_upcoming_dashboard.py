
"""Real MySQL integration tests for Issue #19: Upcoming Tasks.

No database mocking.

These tests:
- Run only against a dedicated database containing "test" in its name.
- Skip this module when the test database is not configured.
- Create unique temporary users and tasks.
- Remove their temporary users after each test.
- Never drop or reset database tables.
"""

import os
import sys
import uuid

from datetime import datetime, timedelta
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

load_dotenv(PROJECT_ROOT / ".env")


# ============================================================
# Database safety
# ============================================================

DB_NAME = os.environ.get("SE101_DB_NAME", "")

# Skip only this module rather than stopping the entire test suite.
# This follows the same test-database naming rule as the other
# integration tests.
if "test" not in DB_NAME.lower():
    pytest.skip(
        "Issue #19 database integration tests require a "
        "dedicated database whose name contains 'test'.",
        allow_module_level=True,
    )


from app import app
from db import get_connection
from todo import add, upcoming


# ============================================================
# HTML helpers
# ============================================================

class PageParser(HTMLParser):
    """Extract input fields and links from rendered HTML."""

    def __init__(self):
        super().__init__()
        self.inputs = []
        self.links = []
        self.upcoming_links = []

        self.inside_upcoming = False
        self.upcoming_depth = 0

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)

        # Track the Upcoming Week section.
        if values.get("id") == "upcoming":
            self.inside_upcoming = True
            self.upcoming_depth = 1

        elif self.inside_upcoming:
            self.upcoming_depth += 1

        if tag == "input":
            self.inputs.append(values)

        elif tag == "a" and values.get("href"):
            self.links.append(values["href"])

            if self.inside_upcoming:
                self.upcoming_links.append(values["href"])

    def handle_endtag(self, tag):
        if self.inside_upcoming:
            self.upcoming_depth -= 1

            if self.upcoming_depth == 0:
                self.inside_upcoming = False


def read_page(html):
    parser = PageParser()
    parser.feed(html)
    return parser


def csrf_token(client, url):
    """Retrieve a valid CSRF token from a real Flask page."""
    response = client.get(url)

    assert response.status_code == 200

    page = read_page(response.get_data(as_text=True))

    tokens = [
        field.get("value")
        for field in page.inputs
        if field.get("name") == "csrf_token"
    ]

    assert tokens, f"No CSRF token found on {url}"

    return tokens[0]


# ============================================================
# Real database helpers
# ============================================================

def read_task(user_id, item):
    """Query a task directly from MySQL."""
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT item, started, due, done, status, user_id
                FROM ToDoData
                WHERE user_id = %s AND item = %s
                """,
                (user_id, item),
            )

            return cursor.fetchone()

    finally:
        connection.close()


def make_task(
    user_id,
    item,
    days=0,
    status="not started",
    tags=None,
):
    """Insert a real task using the application's add function."""
    due = datetime.now().date() + timedelta(days=days)

    add(
        user_id,
        item,
        None,
        due,
        status,
        tags or [],
    )

    return due


def finish_via_flask(client, item):
    """Send an actual Flask request to finish a task.

    The Manage Tasks page provides a CSRF token even when
    the Upcoming Week table contains no unfinished tasks.
    """
    token = csrf_token(client, "/manage-tasks")

    return client.post(
        "/finish-task",
        data={
            "item": item,
            "csrf_token": token,
        },
    )


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def database_ready():
    """Verify connection to the configured test database."""
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT DATABASE() AS db_name"
            )

            row = cursor.fetchone()
            actual_name = row["db_name"]

            assert actual_name == DB_NAME, (
                "Connected to an unexpected database. "
                f"Expected {DB_NAME!r}, got {actual_name!r}."
            )

            assert "test" in actual_name.lower()

            # Check existing schema without creating,
            # dropping, or changing tables.
            for table_name in (
                "Users",
                "ToDoData",
                "Tags",
                "TaskTags",
            ):
                cursor.execute(
                    "SHOW TABLES LIKE %s",
                    (table_name,),
                )

                assert cursor.fetchone() is not None, (
                    f"Missing table: {table_name}"
                )

    finally:
        connection.close()


@pytest.fixture
def users(database_ready):
    """Create two temporary users in the real test database.

    Each user receives a unique username. Only these users
    are removed during cleanup.
    """
    suffix = uuid.uuid4().hex[:16]

    owner_name = f"it19_owner_{suffix}"
    other_name = f"it19_other_{suffix}"

    password = "IntegrationTest123!"

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Users (username, password_hash)
                VALUES (%s, %s)
                """,
                (
                    owner_name,
                    generate_password_hash(password),
                ),
            )

            owner_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO Users (username, password_hash)
                VALUES (%s, %s)
                """,
                (
                    other_name,
                    generate_password_hash(password),
                ),
            )

            other_id = cursor.lastrowid

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    try:
        yield {
            "owner_id": owner_id,
            "other_id": other_id,
            "username": owner_name,
            "password": password,
        }

    finally:
        # Foreign-key cascade rules are expected to remove
        # these users' associated tasks and task-tag rows.
        #
        # This cleanup affects only our temporary user IDs.
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM Users
                    WHERE id IN (%s, %s)
                    """,
                    (owner_id, other_id),
                )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()


@pytest.fixture
def client(users):
    """Authenticate through Flask using a real database user."""
    old_config = app.config.copy()

    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=True,
    )

    try:
        with app.test_client() as test_client:
            token = csrf_token(test_client, "/auth")

            response = test_client.post(
                "/login",
                data={
                    "username": users["username"],
                    "user_pw": users["password"],
                    "csrf_token": token,
                },
            )

            assert response.status_code == 302

            with test_client.session_transaction() as session:
                assert session.get("_user_id") == str(
                    users["owner_id"]
                )

            yield test_client

    finally:
        app.config.clear()
        app.config.update(old_config)


# ============================================================
# Test 1: Real database connection
# ============================================================

@pytest.mark.smoke
def test_t_up_01_real_database_connection(database_ready):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 AS result")

            result = cursor.fetchone()

            assert result["result"] == 1

            cursor.execute(
                "SELECT DATABASE() AS db_name"
            )

            result = cursor.fetchone()

            assert result["db_name"] == DB_NAME

    finally:
        connection.close()


# ============================================================
# Test 2: Upcoming Week date boundaries
# ============================================================

def test_t_up_02_upcoming_filters_real_mysql_tasks(users):
    user_id = users["owner_id"]

    make_task(
        user_id,
        "Overdue task",
        days=-2,
    )

    make_task(
        user_id,
        "Today task",
        days=0,
    )

    make_task(
        user_id,
        "Tomorrow task",
        days=1,
    )

    make_task(
        user_id,
        "Sixth day task",
        days=6,
    )

    make_task(
        user_id,
        "Seventh day task",
        days=7,
    )

    results = upcoming(user_id)

    states = {
        task["item"]: task["state"]
        for task in results
    }

    assert states["Overdue task"] == "Overdue"
    assert states["Today task"] == "Today"
    assert states["Tomorrow task"] == "Tomorrow"
    assert states["Sixth day task"] == "Upcoming"

    assert "Seventh day task" not in states


# ============================================================
# Test 3: Upcoming tasks sorted by due date
# ============================================================

def test_t_up_03_upcoming_sorting_uses_database_records(users):
    user_id = users["owner_id"]

    make_task(
        user_id,
        "Later task",
        days=5,
    )

    make_task(
        user_id,
        "Earlier task",
        days=1,
    )

    make_task(
        user_id,
        "Middle task",
        days=3,
    )

    names = [
        task["item"]
        for task in upcoming(user_id)
    ]

    assert names == [
        "Earlier task",
        "Middle task",
        "Later task",
    ]


# ============================================================
# Test 4: Only show the logged-in user's tasks
# ============================================================

def test_t_up_04_upcoming_only_shows_logged_in_users_tasks(users):
    owner_id = users["owner_id"]
    other_id = users["other_id"]

    make_task(
        owner_id,
        "My upcoming task",
        days=1,
    )

    make_task(
        other_id,
        "Someone else's task",
        days=1,
    )

    names = [
        task["item"]
        for task in upcoming(owner_id)
    ]

    assert "My upcoming task" in names
    assert "Someone else's task" not in names


# ============================================================
# Test 5: Finished tasks are excluded
# ============================================================

def test_t_up_05_finished_tasks_are_excluded_from_upcoming(
    users,
    client,
):
    user_id = users["owner_id"]

    make_task(
        user_id,
        "Complete assignment",
        days=2,
    )

    before = [
        task["item"]
        for task in upcoming(user_id)
    ]

    assert "Complete assignment" in before

    response = finish_via_flask(
        client,
        "Complete assignment",
    )

    assert response.status_code == 302

    stored = read_task(
        user_id,
        "Complete assignment",
    )

    assert stored["status"] == "finished"
    assert stored["done"] is not None

    after = [
        task["item"]
        for task in upcoming(user_id)
    ]

    assert "Complete assignment" not in after


# ============================================================
# Test 6: Dashboard renders real database tasks
# ============================================================

@pytest.mark.smoke
def test_t_up_06_dashboard_displays_real_upcoming_tasks(
    users,
    client,
):
    owner_id = users["owner_id"]
    other_id = users["other_id"]

    make_task(
        owner_id,
        "Database dashboard task",
        days=3,
        status="in progress",
        tags=["school"],
    )

    make_task(
        other_id,
        "Other user's dashboard task",
        days=3,
    )

    response = client.get("/dashboard")

    assert response.status_code == 200

    # FIX: Decode HTML entities before checking displayed text.
    # Jinja may encode apostrophes as &#39;.
    html_text = unescape(
        response.get_data(as_text=True)
    )

    assert "Task Forecast: Your Upcoming Week" in html_text
    assert "Database dashboard task" in html_text
    assert "in progress" in html_text
    assert "school" in html_text

    # This now genuinely fails if the other user's task
    # appears anywhere in the rendered page.
    assert "Other user's dashboard task" not in html_text


# ============================================================
# Test 7: Edit link uses the database task name
# ============================================================

def test_t_up_07_edit_link_contains_database_task_values(
    users,
    client,
):
    user_id = users["owner_id"]

    make_task(
        user_id,
        "Edit upcoming task",
        days=3,
        status="in progress",
        tags=["testing"],
    )

    response = client.get("/dashboard")

    assert response.status_code == 200

    page = read_page(response.get_data(as_text=True))

    edit_links = []

    for href in page.upcoming_links:
        parsed = urlsplit(href)
        decoded_path = unquote(parsed.path)

        if decoded_path == "/manage-tasks/Edit upcoming task":
            edit_links.append(href)

    assert len(edit_links) == 1


# ============================================================
# Test 8: Edit preloads Manage Tasks fields
# ============================================================

def test_t_up_08_edit_prefills_manage_tasks_from_real_data(
    users,
    client,
):
    user_id = users["owner_id"]

    due = make_task(
        user_id,
        "Prefill database task",
        days=4,
        status="in progress",
        tags=["coursework"],
    )

    response = client.get("/dashboard")

    assert response.status_code == 200

    page = read_page(response.get_data(as_text=True))

    edit_url = None

    for href in page.links:
        parsed = urlsplit(href)

        if unquote(parsed.path) == (
            "/manage-tasks/Prefill database task"
        ):
            edit_url = href
            break

    assert edit_url is not None

    # Open the new task-specific Edit URL.
    edit_response = client.get(edit_url)

    assert edit_response.status_code == 200

    edit_page = read_page(
        edit_response.get_data(as_text=True)
    )

    fields = {
        field.get("name"): field.get("value")
        for field in edit_page.inputs
        if field.get("name")
    }

    assert fields["task_update"] == "Prefill database task"
    assert fields["tags_update"] == "coursework"
    assert fields["due_update"] == due.isoformat()

# ============================================================
# Test 9: Finished button updates MySQL
# ============================================================

def test_t_up_09_finish_button_updates_real_database(
    users,
    client,
):
    user_id = users["owner_id"]

    make_task(
        user_id,
        "Finish real task",
        days=1,
    )

    response = finish_via_flask(
        client,
        "Finish real task",
    )

    assert response.status_code == 302

    stored = read_task(
        user_id,
        "Finish real task",
    )

    assert stored is not None
    assert stored["status"] == "finished"
    assert stored["done"] is not None


# ============================================================
# Test 10: Repeated finish preserves completion timestamp
# ============================================================

def test_t_up_10_finishing_twice_does_not_overwrite_done(
    users,
    client,
):
    user_id = users["owner_id"]

    make_task(
        user_id,
        "Finish once",
        days=2,
    )

    # Finish the task for the first time.
    first_response = finish_via_flask(
        client,
        "Finish once",
    )

    assert first_response.status_code == 302

    first_done = read_task(
        user_id,
        "Finish once",
    )["done"]

    assert first_done is not None

    # FIX: Set a known, old timestamp so we don't depend
    # on two requests happening in different seconds.
    past_done = datetime(2020, 1, 2, 3, 4, 5)

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE ToDoData
                SET done = %s
                WHERE user_id = %s AND item = %s
                """,
                (
                    past_done,
                    user_id,
                    "Finish once",
                ),
            )

            assert cursor.rowcount == 1

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    # Verify the database really contains our old timestamp.
    stored_before = read_task(
        user_id,
        "Finish once",
    )

    assert stored_before["status"] == "finished"
    assert stored_before["done"] == past_done

    # Attempt to finish the already-finished task again.
    second_response = finish_via_flask(
        client,
        "Finish once",
    )

    assert second_response.status_code == 302

    stored_after = read_task(
        user_id,
        "Finish once",
    )

    # If the Finished endpoint incorrectly updates the row,
    # this old timestamp would be replaced with the current
    # time, causing the assertion to fail.
    assert stored_after["status"] == "finished"
    assert stored_after["done"] == past_done


# ============================================================
# Test 11: CSRF protection
# ============================================================

def test_t_up_11_finish_requires_csrf_token(
    users,
    client,
):
    user_id = users["owner_id"]

    make_task(
        user_id,
        "CSRF test task",
        days=1,
    )

    response = client.post(
        "/finish-task",
        data={
            "item": "CSRF test task",
        },
    )

    assert response.status_code in (302, 400)

    stored = read_task(
        user_id,
        "CSRF test task",
    )

    assert stored["status"] == "not started"
    assert stored["done"] is None


# ============================================================
# Test 12: Cannot finish another user's task
# ============================================================

def test_t_up_12_finish_is_user_scoped(users, client):
    other_id = users["other_id"]

    make_task(
        other_id,
        "Private task",
        days=1,
    )

    response = finish_via_flask(
        client,
        "Private task",
    )

    assert response.status_code == 302

    stored = read_task(
        other_id,
        "Private task",
    )

    assert stored["status"] == "not started"
    assert stored["done"] is None


# ============================================================
# Test 13: Invalid prefill dates do not crash
# ============================================================

def test_t_up_13_invalid_edit_date_does_not_crash(client):
    response = client.get(
        "/manage-tasks",
        query_string={
            "item": "Example task",
            "start": "15-11-2026",
            "due": "invalid",
        },
    )

    assert response.status_code == 200

    html_text = response.get_data(as_text=True)

    assert "Invalid start date format" in html_text
    assert "Invalid due date format" in html_text
