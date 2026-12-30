
"""Integration tests for the Tomorrow dashboard feature.

Tests use the actual MySQL database without mocks.

Each test creates temporary users and tasks, then removes the
temporary users and their associated data afterward.

No tables are dropped or reset.
"""

import os
import re
import sys
import uuid
from datetime import datetime, timedelta, time
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

REQUIRED = (
    "SE101_DB_HOST",
    "SE101_DB_PORT",
    "SE101_DB_NAME",
    "SE101_DB_USER",
    "SE101_DB_PASSWORD",
    "SE101_DB_CA",
    "FLASK_SECRET_KEY",
)

missing = [name for name in REQUIRED if not os.environ.get(name)]

if missing:
    pytest.skip(
        "Missing environment variables: " + ", ".join(missing),
        allow_module_level=True,
    )

from app import app
from db import get_connection
from todo import tomorrow_for_user

pytestmark = pytest.mark.integration


def sql(statement, params=(), *, fetch=False):
    """Execute SQL using the real configured MySQL database."""
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(statement, params)

            if fetch:
                return cursor.fetchall()

            inserted_id = cursor.lastrowid

        connection.commit()
        return inserted_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def when(days, hour=9, minute=0):
    """Return a datetime relative to the current date."""
    day = datetime.now().date() + timedelta(days=days)
    return datetime.combine(day, time(hour, minute))


_UNSET = object()


def insert_task(
    user_id,
    item,
    *,
    days=1,
    due=_UNSET,
    status="not started",
    tags=(),
):
    """Insert a task and any optional tags into MySQL."""
    task_due = when(days) if due is _UNSET else due

    done = when(-1) if status == "finished" else None

    sql(
        """
        INSERT INTO ToDoData
            (user_id, item, started, due, done, status)
        VALUES
            (%s, %s, %s, %s, %s, %s)
        """,
        (user_id, item, None, task_due, done, status),
    )

    for tag in tags:
        sql(
            """
            INSERT INTO Tags (user_id, name)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE name = name
            """,
            (user_id, tag),
        )

        sql(
            """
            INSERT INTO TaskTags (user_id, item, tag_id)
            SELECT %s, %s, id
            FROM Tags
            WHERE user_id = %s AND name = %s
            """,
            (user_id, item, user_id, tag),
        )

    return task_due


def task_in_db(user_id, item):
    """Retrieve one task directly from MySQL."""
    rows = sql(
        """
        SELECT item, due, done, status, user_id
        FROM ToDoData
        WHERE user_id = %s AND item = %s
        """,
        (user_id, item),
        fetch=True,
    )

    return rows[0] if rows else None


@pytest.fixture(scope="session", autouse=True)
def database_ready():
    """Verify the configured database and required tables."""
    actual = sql(
        "SELECT DATABASE() AS db",
        fetch=True,
    )[0]["db"]

    assert actual == os.environ["SE101_DB_NAME"]

    for name in ("Users", "ToDoData", "Tags", "TaskTags"):
        assert sql(
            "SHOW TABLES LIKE %s",
            (name,),
            fetch=True,
        ), name


@pytest.fixture
def users(database_ready):
    """Create temporary users and clean them up after each test."""
    suffix = uuid.uuid4().hex[:16]

    owner = None
    other = None

    try:
        owner = sql(
            """
            INSERT INTO Users (username, password_hash)
            VALUES (%s, %s)
            """,
            (
                f"it29_a_{suffix}",
                generate_password_hash("Test-only-123!"),
            ),
        )

        other = sql(
            """
            INSERT INTO Users (username, password_hash)
            VALUES (%s, %s)
            """,
            (
                f"it29_b_{suffix}",
                generate_password_hash("Test-only-123!"),
            ),
        )

        yield owner, other

    finally:
        ids = [
            user_id
            for user_id in (owner, other)
            if user_id is not None
        ]

        if ids:
            placeholders = ", ".join(["%s"] * len(ids))

            sql(
                f"DELETE FROM Users WHERE id IN ({placeholders})",
                tuple(ids),
            )


@pytest.fixture
def client(users):
    """Create an authenticated Flask test client."""
    original = app.config.copy()

    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=True,
    )

    try:
        with app.test_client() as test_client:
            with test_client.session_transaction() as session:
                session["_user_id"] = str(users[0])
                session["_fresh"] = True

            yield test_client

    finally:
        app.config.clear()
        app.config.update(original)


class MarkupReader(HTMLParser):
    """Collect HTML input fields and anchor links."""

    def __init__(self):
        super().__init__()
        self.inputs = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)

        if tag == "input":
            self.inputs.append(attributes)

        elif tag == "a":
            self.links.append(attributes.get("href", ""))


def parsed(html):
    """Parse input fields and links from rendered HTML."""
    reader = MarkupReader()
    reader.feed(html)
    return reader


def tomorrow_section(response):
    """Extract the Tomorrow section from the Dashboard page."""
    html = response.get_data(as_text=True)

    assert 'id="tomorrow-tasks"' in html

    return unescape(
        html.split('id="tomorrow-tasks"', 1)[1]
        .split('id="next-suggest"', 1)[0]
    )


def fragment(client):
    """Request the Tomorrow fragment endpoint."""
    response = client.get("/dashboard/tomorrow")

    assert response.status_code == 200

    return unescape(response.get_data(as_text=True))


def csrf_from(html):
    """Extract a CSRF token from the rendered form."""
    fields = parsed(html).inputs

    tokens = [
        field.get("value")
        for field in fields
        if field.get("name") == "csrf_token"
    ]

    assert tokens, "Tomorrow Finished form must contain a CSRF token"

    return tokens[0]


# -------------------------------------------------------
# Tomorrow task filtering and sorting
# -------------------------------------------------------

def test_t_tmrw_01_real_mysql_connection():
    """Verify that tests connect to the configured MySQL DB."""
    rows = sql(
        "SELECT DATABASE() AS db",
        fetch=True,
    )

    assert rows[0]["db"] == os.environ["SE101_DB_NAME"]


def test_t_tmrw_02_only_tasks_due_tomorrow(users):
    """Only tasks due tomorrow should be returned."""
    owner, _ = users

    insert_task(owner, "it29_yesterday", days=-1)
    insert_task(owner, "it29_today", days=0)
    insert_task(owner, "it29_tomorrow", days=1)
    insert_task(owner, "it29_later", days=2)

    result = tomorrow_for_user(owner)

    assert [task["item"] for task in result] == [
        "it29_tomorrow",
    ]


def test_t_tmrw_03_tasks_with_no_due_date_are_excluded(users):
    """Tasks without due dates must not appear."""
    owner, _ = users

    insert_task(owner, "it29_no_date", due=None)
    insert_task(owner, "it29_with_date")

    result = tomorrow_for_user(owner)

    assert [task["item"] for task in result] == [
        "it29_with_date",
    ]


def test_t_tmrw_04_finished_tasks_are_excluded(users):
    """Finished tasks must not appear in Tomorrow."""
    owner, _ = users

    insert_task(
        owner,
        "it29_finished",
        status="finished",
    )

    insert_task(
        owner,
        "it29_unfinished",
        status="in progress",
    )

    result = tomorrow_for_user(owner)

    assert [task["item"] for task in result] == [
        "it29_unfinished",
    ]


def test_t_tmrw_05_sorted_by_due_time_then_name(users):
    """Tasks sort by due time and then alphabetically."""
    owner, _ = users

    insert_task(
        owner,
        "it29_z_late",
        due=when(1, 20),
    )

    insert_task(
        owner,
        "it29_z_morning",
        due=when(1, 8),
    )

    insert_task(
        owner,
        "it29_a_morning",
        due=when(1, 8),
    )

    result = tomorrow_for_user(owner)

    assert [task["item"] for task in result] == [
        "it29_a_morning",
        "it29_z_morning",
        "it29_z_late",
    ]


def test_t_tmrw_06_includes_start_and_end_of_tomorrow(users):
    """Tasks due at tomorrow's start and end are included."""
    owner, _ = users

    insert_task(
        owner,
        "it29_midnight",
        due=when(1, 0, 0),
    )

    insert_task(
        owner,
        "it29_late_night",
        due=when(1, 23, 59),
    )

    result = tomorrow_for_user(owner)

    assert [task["item"] for task in result] == [
        "it29_midnight",
        "it29_late_night",
    ]


def test_t_tmrw_07_one_users_tasks_do_not_leak_to_another(users):
    """Users must see only their own Tomorrow tasks."""
    owner, other = users

    insert_task(owner, "it29_owner_only")
    insert_task(other, "it29_other_only")

    owner_result = tomorrow_for_user(owner)
    other_result = tomorrow_for_user(other)

    assert [task["item"] for task in owner_result] == [
        "it29_owner_only",
    ]

    assert [task["item"] for task in other_result] == [
        "it29_other_only",
    ]


def test_t_tmrw_08_no_matching_tasks_returns_empty_list(users):
    """Return an empty list when nothing is due tomorrow."""
    owner, _ = users

    insert_task(owner, "it29_today", days=0)

    assert tomorrow_for_user(owner) == []


# -------------------------------------------------------
# Dashboard rendering and Tomorrow endpoint
# -------------------------------------------------------

@pytest.mark.smoke
def test_t_tmrw_09_dashboard_shows_only_tomorrow_in_tomorrow_section(
    client,
    users,
):
    """Tomorrow section excludes tasks from other dates."""
    owner, _ = users

    insert_task(owner, "it29_page_today", days=0)
    insert_task(owner, "it29_page_tomorrow", days=1)
    insert_task(owner, "it29_page_later", days=2)

    response = client.get("/dashboard")

    assert response.status_code == 200

    section = tomorrow_section(response)

    assert "it29_page_tomorrow" in section
    assert "it29_page_today" not in section
    assert "it29_page_later" not in section

    assert "A Peek Into Tomorrow" in response.get_data(
        as_text=True
    )


def test_t_tmrw_10_dashboard_does_not_show_other_users_tasks(
    client,
    users,
):
    """Tomorrow section must respect the logged-in user."""
    owner, other = users

    insert_task(owner, "it29_my_dashboard")
    insert_task(other, "it29_other_dashboard")

    section = tomorrow_section(client.get("/dashboard"))

    assert "it29_my_dashboard" in section
    assert "it29_other_dashboard" not in section


def test_t_tmrw_11_fragment_displays_tasks_but_not_full_dashboard(
    client,
    users,
):
    """Tomorrow endpoint returns only the HTML fragment."""
    owner, _ = users

    insert_task(owner, "it29_fragment_only")

    body = fragment(client)

    assert "it29_fragment_only" in body
    assert "Task Item/Name" in body

    assert "Task Forecast: Your Upcoming Week" not in body
    assert "A Peek Into Tomorrow" not in body
    assert "<html" not in body.lower()


def test_t_tmrw_12_fragment_is_user_scoped(client, users):
    """Tomorrow fragment cannot expose another user's tasks."""
    owner, other = users

    insert_task(owner, "it29_my_fragment")
    insert_task(other, "it29_private_fragment")

    body = fragment(client)

    assert "it29_my_fragment" in body
    assert "it29_private_fragment" not in body


def test_t_tmrw_13_empty_state_on_dashboard_and_fragment(client):
    """Empty Tomorrow lists display a helpful message."""
    body = fragment(client)

    assert "No unfinished tasks due tomorrow." in body

    dashboard = client.get("/dashboard")

    assert (
        "No unfinished tasks due tomorrow."
        in tomorrow_section(dashboard)
    )


def test_t_tmrw_14_fragment_displays_tags_status_and_actions(
    client,
    users,
):
    """Tomorrow tasks show tags, status, Edit and Finished."""
    owner, _ = users

    insert_task(
        owner,
        "it29_with_tags",
        status="in progress",
        tags=("school", "urgent"),
    )

    body = fragment(client)

    assert "it29_with_tags" in body
    assert "school" in body
    assert "urgent" in body
    assert "In Progress" in body
    assert "Edit" in body
    assert "Finished" in body


def test_t_tmrw_15_edit_link_opens_correct_task(client, users):
    """Edit link should open the selected task's edit page."""
    owner, _ = users

    item = "it29_edit_me"
    insert_task(owner, item)

    links = parsed(fragment(client)).links

    # Do not assume a specific URL prefix.
    edit_links = [
        link
        for link in links
        if item in link
    ]

    assert len(edit_links) == 1, f"Rendered links: {links}"

    response = client.get(edit_links[0])

    assert response.status_code == 200

    assert item in unescape(
        response.get_data(as_text=True)
    )


def test_t_tmrw_16_finished_form_changes_database_and_removes_task(
    client,
    users,
):
    """Finished action updates MySQL and removes the task."""
    owner, _ = users

    item = "it29_finish_me"
    insert_task(owner, item)

    body = fragment(client)

    assert item in body

    assert any(
        field.get("name") == "item"
        and field.get("value") == item
        for field in parsed(body).inputs
    )

    response = client.post(
        "/finish-task",
        data={
            "item": item,
            "csrf_token": csrf_from(body),
        },
        follow_redirects=False,
    )

    assert response.status_code == 302

    stored = task_in_db(owner, item)

    assert stored["status"] == "finished"
    assert stored["done"] is not None

    assert item not in fragment(client)

    assert item not in [
        task["item"]
        for task in tomorrow_for_user(owner)
    ]


def test_t_tmrw_17_finished_form_rejects_invalid_csrf(
    client,
    users,
):
    """An invalid CSRF token must reject the request."""
    owner, _ = users

    item = "it29_csrf_protected"
    insert_task(owner, item)

    response = client.post(
        "/finish-task",
        data={
            "item": item,
            "csrf_token": "invalid-token",
        },
        follow_redirects=False,
    )

    # Flask-WTF rejects invalid CSRF tokens with HTTP 400.
    assert response.status_code == 400

    stored = task_in_db(owner, item)

    # Rejected requests must not modify the database.
    assert stored["status"] == "not started"
    assert stored["done"] is None


def test_t_tmrw_18_anonymous_visitor_cannot_access_fragment(client):
    """Logged-out visitors cannot access Tomorrow's endpoint."""
    with app.test_client() as anonymous:
        response = anonymous.get(
            "/dashboard/tomorrow",
            follow_redirects=False,
        )

    assert response.status_code == 302

    assert "login" in response.headers[
        "Location"
    ].lower()


def test_t_tmrw_19_anonymous_visitor_cannot_access_dashboard(client):
    """Logged-out visitors cannot access the Dashboard."""
    with app.test_client() as anonymous:
        response = anonymous.get(
            "/dashboard",
            follow_redirects=False,
        )

    assert response.status_code == 302

    assert "login" in response.headers[
        "Location"
    ].lower()


def test_t_tmrw_20_reading_tomorrow_does_not_modify_database(
    client,
    users,
):
    """Viewing Tomorrow must not change saved task data."""
    owner, _ = users

    item = "it29_read_only"
    insert_task(owner, item)

    before = task_in_db(owner, item)

    assert client.get("/dashboard").status_code == 200

    assert client.get(
        "/dashboard/tomorrow"
    ).status_code == 200

    after = task_in_db(owner, item)

    assert after == before


def test_t_tmrw_21_dashboard_includes_15_second_refresh_script(
    client,
):
    """Dashboard should contain the automatic refresh script."""
    page = client.get(
        "/dashboard"
    ).get_data(as_text=True)

    assert "refreshTomorrowTasks" in page

    assert re.search(
        r"setInterval\s*\(\s*refreshTomorrowTasks\s*,\s*15000\s*\)",
        page,
    )

    assert "/dashboard/tomorrow" in page
    assert 'id="tomorrow-tasks"' in page

    assert "response.redirected" in page
    assert "window.location.assign" in page
