# Integration tests for UC6 View all tasks (US8, with US2-A2/A3, Q3, Q4, Q6, Q7, Q11).
#
# The /tasks page is requested through Flask's test client and the rendered HTML is
# compared with rows that were inserted into a real MySQL test database. Nothing is
# mocked, except T-ALL-12, which swaps in a connection that fails.
#
# Safety: refuses to run unless every connection setting is set in the shell and the
# database name contains "test", because the tests delete every user in it.

import os
import sys
import time
import uuid
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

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

# --------------------------------------------------
# CSRF helper to retrieve CSRF token
# --------------------------------------------------

class CSRFTokenParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.token = None

    def handle_starttag(self, tag, attrs):
        if tag == "input":
            attributes = dict(attrs)
            if attributes.get("name") == "csrf_token":
                self.token = attributes.get("value")


def get_csrf_token(response):
    parser = CSRFTokenParser()
    parser.feed(response.get_data(as_text=True))

    assert parser.token is not None, "CSRF token not found in response"

    return parser.token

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


# --------------------------------------------------
# Page helpers
# --------------------------------------------------

class TableReader(HTMLParser):
    """Reads the All Tasks table: header cells, and body rows as lists of cell text."""

    def __init__(self):
        super().__init__()
        self.headers, self.rows = [], []
        self._cell = None
        self._row = None
        self._in_head = False

    def handle_starttag(self, tag, attrs):
        if tag == "thead":
            self._in_head = True
        elif tag == "tr":
            self._row = []
        elif tag in ("td", "th"):
            self._cell = []

    def handle_endtag(self, tag):
        if tag == "thead":
            self._in_head = False
        elif tag in ("td", "th") and self._cell is not None:
            text = "".join(self._cell).strip()
            if self._in_head:
                self.headers.append(text)
            elif self._row is not None:
                self._row.append(text)
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._row:
                self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def get_tasks_page(client):
    response = client.get("/tasks")
    text = response.get_data(as_text=True)
    reader = TableReader()
    reader.feed(text)
    return response, text, reader


def names(reader):
    return [row[0] for row in reader.rows]


# ---------- US8-A1: a table lists the user's tasks with name, tags, start, due and status ----------

@pytest.mark.smoke
def test_t_all_01_table_shows_name_tags_start_due_and_status(user, client):
    """T-ALL-01 (US8-A1): one task is shown with every column filled in from the database."""
    insert_task(user, "Homework", started=datetime(2026, 11, 20), due=datetime(2026, 12, 1),
                status="in progress", tags=["school"])

    response, text, table = get_tasks_page(client)

    assert response.status_code == 200
    assert table.headers == ["Task", "Tags", "Start", "Due", "Status", "Actions"]
    assert table.rows[0][:5] == ["Homework", "school", "2026-11-20", "2026-12-01", "In Progress",]
    assert "Edit" in text
    assert "Finish" in text


def test_t_all_02_several_tags_are_all_shown_on_their_own_task(user, client):
    """T-ALL-02 (US8-A1, US4-A1): every tag shows with its task and not with another task."""
    insert_task(user, "Homework", due=datetime(2026, 12, 1), tags=["urgent", "school", "math"])
    insert_task(user, "Laundry", due=datetime(2026, 12, 2))

    _, _, table = get_tasks_page(client)
    rows = {row[0]: row for row in table.rows}

    assert set(rows["Homework"][1].split(", ")) == {"urgent", "school", "math"}
    assert rows["Laundry"][1] == ""


def test_t_all_03_finished_tasks_are_listed_and_marked_finished(user, client):
    """T-ALL-03 (US8-A1): finished tasks stay in the table and show the Finished status."""
    insert_task(user, "Done thing", due=datetime(2026, 11, 10), status="finished")
    insert_task(user, "Open thing", due=datetime(2026, 11, 11), status="not started")

    _, _, table = get_tasks_page(client)
    status = {row[0]: row[4] for row in table.rows}

    assert status == {"Done thing": "Finished", "Open thing": "Not Started"}


def test_t_all_04_missing_start_date_and_tags_are_blank_cells(user, client):
    """T-ALL-04 (US8-A1, UC6 Al2): no stored value means an empty cell, not 'None' or an error."""
    insert_task(user, "Bare task", started=None, due=datetime(2026, 12, 1))

    response, text, table = get_tasks_page(client)

    assert response.status_code == 200
    assert table.rows[0][:5] == ["Bare task", "", "", "2026-12-01", "Not Started",]
    assert "None" not in text
    assert "Edit" in text
    assert "Finish" in text


def test_t_all_05_task_with_no_due_date_still_shows_and_comes_last(user, client):
    """T-ALL-05 (US8-A1): a task without a due date is listed, after the dated ones."""
    insert_task(user, "No date")
    insert_task(user, "B task", due=datetime(2026, 12, 5))
    insert_task(user, "A task", due=datetime(2026, 12, 5))
    insert_task(user, "Early", due=datetime(2026, 12, 1))

    _, _, table = get_tasks_page(client)

    # Order comes from all_tasks_for_user: due date, then name, undated last.
    assert names(table) == ["Early", "A task", "B task", "No date"]


# ---------- US8-A2: empty state ----------

def test_t_all_06_user_with_no_tasks_sees_an_empty_state_message(client):
    """T-ALL-06 (US8-A2): no tasks gives a message, no table and no error."""
    response, text, table = get_tasks_page(client)

    assert response.status_code == 200
    assert "You have no tasks yet." in text
    assert table.rows == []


# ---------- US2-A2 / Q4: privacy between users ----------

def test_t_all_07_user_sees_only_their_own_tasks(user, client):
    """T-ALL-07 (US2-A2, Q4): another user's tasks never appear."""
    other = create_user()
    insert_task(user, "Mine", due=datetime(2026, 12, 1), tags=["mine-tag"])
    insert_task(other, "Theirs", due=datetime(2026, 12, 1), tags=["their-tag"])

    _, text, table = get_tasks_page(client)

    assert names(table) == ["Mine"]
    assert "Theirs" not in text
    assert "their-tag" not in text

    # And the other way round.
    _, _, other_table = get_tasks_page(client_for(other))
    assert names(other_table) == ["Theirs"]


def test_t_all_08_same_task_name_for_two_users_keeps_each_users_own_data(user, client):
    """T-ALL-08 (US2-A2, R3, Q4): two users with 'Homework' each see only their own row."""
    other = create_user()
    insert_task(user, "Homework", due=datetime(2026, 12, 1), status="in progress", tags=["a"])
    insert_task(other, "Homework", due=datetime(2026, 12, 9), status="finished", tags=["b"])

    _, _, mine = get_tasks_page(client)
    _, _, theirs = get_tasks_page(client_for(other))

    assert mine.rows[0][:5] == ["Homework", "a", "", "2026-12-01", "In Progress",]
    assert theirs.rows[0][:5] == ["Homework", "b", "", "2026-12-09", "Finished",]


def test_t_all_09_a_task_added_after_the_first_view_shows_on_the_next_view(user, client):
    """T-ALL-09 (US8-A1, US5-A1): the page reads the database each time, nothing is cached."""
    _, text, _ = get_tasks_page(client)
    assert "You have no tasks yet." in text

    insert_task(user, "New one", due=datetime(2026, 12, 1))

    _, _, table = get_tasks_page(client)
    assert names(table) == ["New one"]


# ---------- US2-A3 / Q3: protected page ----------

def test_t_all_10_logged_out_visitor_is_redirected_and_sees_no_tasks(user):
    """T-ALL-10 (US2-A3, Q3): without a session, /tasks refuses and redirects to log in."""
    insert_task(user, "Secret", due=datetime(2026, 12, 1))
    anonymous = flask_app.app.test_client()

    response = anonymous.get("/tasks")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
    assert "Secret" not in response.get_data(as_text=True)


# ---------- Hostile data and the page's HTML (Q5) ----------

def test_t_all_11_markup_in_a_task_name_is_escaped_not_run(user, client):
    """T-ALL-11 (Q5): stored markup and quotes are shown as text and do not break the page."""
    nasty = "<script>alert(1)</script> ' OR 1=1 --"
    insert_task(user, nasty, due=datetime(2026, 12, 1), tags=["<b>bold</b>"])

    response, text, table = get_tasks_page(client)

    assert response.status_code == 200
    assert "<script>alert(1)</script>" not in text
    assert "&lt;script&gt;" in text
    assert "<b>bold</b>" not in text
    assert names(table) == [nasty]


# ---------- UC6 E1 / Q11: database unreachable ----------

def test_t_all_12_database_down_shows_a_clear_message_not_a_stack_trace(user, client):
    """T-ALL-12 (UC6 E1, Q11): a failing connection gives a message and no 500 page.

    db.get_connection is swapped for one that raises, the way an unreachable server does.
    """
    def unreachable(*args, **kwargs):
        raise pymysql.err.OperationalError(2003, "Can't connect to MySQL server")

    with patch.object(db, "get_connection", unreachable):
        response, text, table = get_tasks_page(client)

    assert response.status_code == 200
    assert "database error" in text.lower()
    assert "Traceback" not in text
    assert "You have no tasks yet." not in text  # not misreported as an empty list
    assert table.rows == []


# ---------- Q6 / Q7: performance and capacity ----------

def test_t_all_13_one_hundred_tasks_load_in_under_three_seconds(
    user, client
):
    """T-ALL-13 (Q6): a page with 100 tasks responds in under 3 seconds."""

    execute(
        "INSERT INTO ToDoData (item, due, status, user_id) "
        "VALUES (%s, %s, 'not started', %s)",
        [
            (f"Task {i:03}", datetime(2026, 12, 1), user)
            for i in range(100)
        ],
        many=True,
    )

    # Measure only the actual HTTP request.
    started = time.perf_counter()
    response = client.get("/tasks")
    elapsed = time.perf_counter() - started

    # Perform HTML parsing after timing.
    text = response.get_data(as_text=True)
    reader = TableReader()
    reader.feed(text)

    assert response.status_code == 200
    assert len(reader.rows) == 100
    assert elapsed < 3, f"took {elapsed:.2f}s"


def test_t_all_14_one_thousand_tasks_for_one_user_with_other_users_present(user, client):
    """T-ALL-14 (Q7): 1,000 tasks for this user, 49 other users with tasks; only 1,000 show."""
    execute(
        "INSERT INTO ToDoData (item, due, status, user_id) VALUES (%s, %s, 'not started', %s)",
        [(f"Task {i:04}", datetime(2026, 12, 1), user) for i in range(1000)],
        many=True,
    )
    for _ in range(49):
        other = create_user()
        insert_task(other, "Other user's task", due=datetime(2026, 12, 1))

    response, text, table = get_tasks_page(client)

    assert response.status_code == 200
    assert len(table.rows) == 1000
    assert "Other user's task" not in text


# ---------- US8-A3: edit and finished buttons ----------

def test_t_all_15_edit_button_links_to_update_with_the_task(user, client):
    """T-ALL-15 (US8-A3, US6-A2): each row has an Edit control that opens Update for that task."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1))

    _, text, _ = get_tasks_page(client)

    assert "/manage-tasks/Essay" in text


def test_t_all_16_finished_button_marks_task_finished_and_list_updates(
    user, client
):
    """T-ALL-16 (US8-A3, US6-A3): Finished posts to /finish-task and the row then shows Finished."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1))

    response, text, _ = get_tasks_page(client)

    assert response.status_code == 200
    assert 'action="/finish-task"' in text

    csrf_token = get_csrf_token(response)

    client.post(
        "/finish-task",
        data={
            "item": "Essay",
            "csrf_token": csrf_token,
        },
    )

    _, _, table = get_tasks_page(client)

    assert table.rows[0][4] == "Finished"


@pytest.mark.parametrize(
    "return_to, expected_path",
    [
        ("all_tasks", "/tasks"),
        ("dashboard", "/dashboard"),
        ("invalid_value", "/dashboard"),
        (None, "/dashboard"),
    ],
)
def test_t_all_17_finish_redirects_to_the_correct_page(
    user,
    client,
    return_to,
    expected_path,
):
    """T-ALL-17 (US8-A3): finishing a task redirects according to return_to."""

    insert_task(
        user,
        "Redirect test task",
        due=datetime(2026, 12, 1),
    )

    response, _, _ = get_tasks_page(client)
    csrf_token = get_csrf_token(response)

    data = {
        "item": "Redirect test task",
        "csrf_token": csrf_token,
    }

    # Include return_to only when a value is supplied.
    if return_to is not None:
        data["return_to"] = return_to

    response = client.post(
        "/finish-task",
        data=data,
    )

    assert response.status_code == 302

    actual_path = urlsplit(response.headers["Location"]).path

    assert actual_path == expected_path



def test_t_all_18_finished_row_has_no_finish_button(
    user,
    client,
):
    """T-ALL-18 (US8-A3): finished tasks have no Finish button."""

    insert_task(
        user,
        "Completed task",
        due=datetime(2026, 11, 10),
        status="finished",
    )

    insert_task(
        user,
        "Unfinished task",
        due=datetime(2026, 12, 1),
        status="not started",
    )

    response, _, table = get_tasks_page(client)

    assert response.status_code == 200

    rows = {row[0]: row for row in table.rows}

    finished_row = rows["Completed task"]
    unfinished_row = rows["Unfinished task"]

    # The status column confirms the correct rows were retrieved.
    assert finished_row[4] == "Finished"
    assert unfinished_row[4] == "Not Started"

    # The Actions column is the sixth column (index 5).
    assert "Finish" not in finished_row[5]
    assert "Finish" in unfinished_row[5]
