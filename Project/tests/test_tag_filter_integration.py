# Integration tests for UC12 View and filter all tasks, the filtering part
# (US13-A1 to US13-A3, with US8-A1/A2, US2-A2/A3, Q4, Q5, Q6, Q11).
#
# The /tasks page is requested with ?tag=... through Flask's test client and the rendered
# HTML is compared with rows that were inserted into a real MySQL test database. Nothing is
# mocked, except T-FLT-17, which swaps in a connection that fails.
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

NO_MATCH_MESSAGE = "No tasks match the selected tags."
NO_TASKS_MESSAGE = "You have no tasks yet."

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


def create_tag(user_id, name):
    """Add a tag to the user's own list without putting it on any task."""
    execute("INSERT INTO Tags (user_id, name) VALUES (%s, %s) "
            "ON DUPLICATE KEY UPDATE name = name", (user_id, name))


def remove_tag(user_id, name):
    """Remove a tag from the user's list; the database also removes it from every task."""
    execute("DELETE FROM Tags WHERE user_id = %s AND name = %s", (user_id, name))


def unlink_tag(user_id, item, name):
    """Take one tag off one task, keeping the tag in the user's list."""
    execute("DELETE tt FROM TaskTags tt JOIN Tags t ON tt.tag_id = t.id AND tt.user_id = t.user_id "
            "WHERE tt.user_id = %s AND tt.item = %s AND t.name = %s", (user_id, item, name))


def insert_task(user_id, item, started=None, due=None, status="not started", tags=()):
    """Insert a task directly. 'finished' tasks get a done date (the schema's CHECK needs one)."""
    done = datetime(2026, 11, 1) if status == "finished" else None
    execute(
        "INSERT INTO ToDoData (item, started, due, done, status, user_id) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (item, started, due, done, status, user_id),
    )
    for name in tags:
        create_tag(user_id, name)
        execute("INSERT INTO TaskTags (user_id, item, tag_id) "
                "SELECT %s, %s, id FROM Tags WHERE user_id = %s AND name = %s",
                (user_id, item, user_id, name))


def snapshot(user_id):
    """Everything the user has stored, so a test can show that viewing changed nothing."""
    return (
        query("SELECT item, started, due, done, status FROM ToDoData WHERE user_id = %s ORDER BY item",
              (user_id,)),
        query("SELECT name FROM Tags WHERE user_id = %s ORDER BY name", (user_id,)),
        query("SELECT item, tag_id FROM TaskTags WHERE user_id = %s ORDER BY item, tag_id", (user_id,)),
    )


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

class PageReader(HTMLParser):
    """Reads the All Tasks page: table rows, the tags offered, and the tags chosen as chips."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self.offered = []      # tag names in the search list (data-name of each option)
        self.chosen = []       # values of the hidden tag inputs (the selected tags)
        self.has_filter_form = False
        self.form_action = None
        self.form_method = None
        self.clear_href = None
        self._cell = None
        self._row = None
        self._in_head = False
        self._in_clear_link = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        if tag == "thead":
            self._in_head = True
        elif tag == "tr":
            self._row = []
        elif tag in ("td", "th"):
            self._cell = []
        elif tag == "form" and attrs.get("id") == "tag-filter":
            self.has_filter_form = True
            self.form_action = attrs.get("action")
            self.form_method = (attrs.get("method") or "").lower()
        elif tag == "div" and "tag-search-row" in classes:
            self.offered.append(attrs.get("data-name"))
        elif tag == "input" and attrs.get("type") == "hidden" and attrs.get("name") == "tag":
            self.chosen.append(attrs.get("value"))
        elif tag == "a" and "clear-filter" in classes:
            self.clear_href = attrs.get("href")

    def handle_endtag(self, tag):
        if tag == "thead":
            self._in_head = False
        elif tag in ("td", "th") and self._cell is not None:
            text = "".join(self._cell).strip()
            if not self._in_head and self._row is not None:
                self._row.append(text)
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._row:
                self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)

    @property
    def names(self):
        return [row[0] for row in self.rows]

    def tags_of_row(self, item):
        for row in self.rows:
            if row[0] == item:
                return {name for name in row[1].split(", ") if name}
        raise AssertionError(f"{item!r} is not in the table")


def get_page(client, *tags):
    """Request /tasks the way the filter form does: one tag=... pair for each chosen tag."""
    response = client.get("/tasks", query_string=[("tag", name) for name in tags])
    text = response.get_data(as_text=True)
    page = PageReader()
    page.feed(text)
    return response, text, page


def three_tasks(user):
    """Essay (school, writing), Gym (health), Laundry (no tags), due on different days."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1), tags=["school", "writing"])
    insert_task(user, "Gym", due=datetime(2026, 12, 2), tags=["health"])
    insert_task(user, "Laundry", due=datetime(2026, 12, 3))


# ---------- US13-A1: selecting tags shows only tasks that have at least one of them ----------

@pytest.mark.smoke
def test_t_flt_01_one_selected_tag_shows_only_tasks_with_that_tag(user, client):
    """T-FLT-01 (US13-A1, UC12 main flow): picking one tag leaves only the tasks that carry it."""
    three_tasks(user)
    insert_task(user, "Taxes", due=datetime(2026, 12, 4), tags=["money", "school"])

    response, _, page = get_page(client, "school")

    assert response.status_code == 200
    assert page.names == ["Essay", "Taxes"]


def test_t_flt_02_several_selected_tags_show_tasks_with_any_of_them_once(user, client):
    """T-FLT-02 (US13-A1): tasks with at least one selected tag show; a task with both shows once."""
    three_tasks(user)
    insert_task(user, "Taxes", due=datetime(2026, 12, 4), tags=["money", "school"])

    _, _, page = get_page(client, "health", "writing")
    assert page.names == ["Essay", "Gym"]

    # Essay has both of these tags and still appears a single time.
    _, _, both = get_page(client, "school", "writing")
    assert both.names == ["Essay", "Taxes"]


def test_t_flt_03_a_filtered_row_still_shows_all_of_its_tags(user, client):
    """T-FLT-03 (US13-A1, US8-A1): filtering hides rows, it does not hide the other tags on a row."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1), tags=["school", "writing", "urgent"],
                started=datetime(2026, 11, 20), status="in progress")
    insert_task(user, "Gym", due=datetime(2026, 12, 2), tags=["health"])

    _, _, page = get_page(client, "urgent")

    assert page.names == ["Essay"]
    assert page.tags_of_row("Essay") == {"school", "writing", "urgent"}
    assert page.rows[0][2:5] == ["2026-11-20", "2026-12-01", "In Progress"]


def test_t_flt_04_finished_tasks_are_filtered_like_any_other(user, client):
    """T-FLT-04 (US13-A1, US8-A1): a finished task with the tag stays listed, marked Finished."""
    insert_task(user, "Old essay", due=datetime(2026, 11, 10), status="finished", tags=["school"])
    insert_task(user, "New essay", due=datetime(2026, 12, 1), tags=["school"])
    insert_task(user, "Old gym", due=datetime(2026, 11, 11), status="finished", tags=["health"])

    _, _, page = get_page(client, "school")

    assert {row[0]: row[4] for row in page.rows} == {"Old essay": "Finished", "New essay": "Not Started"}


def test_t_flt_05_filtered_rows_keep_the_due_date_order(user, client):
    """T-FLT-05 (US13-A1, US8-A1): the filter keeps the table's order (due date, name, undated last)."""
    insert_task(user, "No date", tags=["x"])
    insert_task(user, "B task", due=datetime(2026, 12, 5), tags=["x"])
    insert_task(user, "A task", due=datetime(2026, 12, 5), tags=["x"])
    insert_task(user, "Early", due=datetime(2026, 12, 1), tags=["x"])
    insert_task(user, "Other", due=datetime(2026, 12, 2), tags=["y"])

    _, _, page = get_page(client, "x")

    assert page.names == ["Early", "A task", "B task", "No date"]


def test_t_flt_06_a_tag_matches_whole_tags_not_pieces_of_them(user, client):
    """T-FLT-06 (US13-A1): 'school' does not pick up 'schoolwork', or the other way round."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1), tags=["school"])
    insert_task(user, "Project", due=datetime(2026, 12, 2), tags=["schoolwork"])

    _, _, page = get_page(client, "school")
    assert page.names == ["Essay"]

    _, _, other = get_page(client, "schoolwork")
    assert other.names == ["Project"]


def test_t_flt_07_letter_case_of_the_selected_tag_does_not_matter(user, client):
    """T-FLT-07 (US13-A1): ?tag=SCHOOL finds tasks tagged 'school', and the chip uses the stored name."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1), tags=["school"])
    insert_task(user, "Gym", due=datetime(2026, 12, 2), tags=["health"])

    _, _, page = get_page(client, "SCHOOL")

    assert page.names == ["Essay"]
    assert page.chosen == ["school"]


# ---------- US13-A2 / UC12 Al1: no tag selected ----------

def test_t_flt_08_no_tag_selected_shows_every_task_and_no_chips(user, client):
    """T-FLT-08 (US13-A2, UC12 Al1): with no filter every task shows, tagged or not, and nothing is chosen."""
    three_tasks(user)
    insert_task(user, "Done thing", due=datetime(2026, 11, 10), status="finished", tags=["school"])

    response, text, page = get_page(client)

    assert response.status_code == 200
    assert sorted(page.names) == ["Done thing", "Essay", "Gym", "Laundry"]
    assert page.chosen == []
    assert "Clear filter" not in text
    assert NO_MATCH_MESSAGE not in text


def test_t_flt_09_blank_tag_values_are_the_same_as_no_filter(user, client):
    """T-FLT-09 (US13-A2): an empty or spaces-only tag in the address selects nothing, so all tasks show."""
    three_tasks(user)

    _, _, page = get_page(client, "", "   ")

    assert sorted(page.names) == ["Essay", "Gym", "Laundry"]
    assert page.chosen == []


# ---------- US13-A3 / UC12 Al3: the filter matches nothing ----------

def test_t_flt_10_a_tag_on_no_task_shows_the_nothing_matches_message(user, client):
    """T-FLT-10 (US13-A3, UC12 Al3): the user's tag exists but no task has it; a message, not an error."""
    three_tasks(user)
    create_tag(user, "errands")

    response, text, page = get_page(client, "errands")

    assert response.status_code == 200
    assert NO_MATCH_MESSAGE in text
    assert NO_TASKS_MESSAGE not in text  # not misreported as an empty list
    assert page.rows == []
    assert page.chosen == ["errands"]


def test_t_flt_11_the_filter_stays_usable_after_a_filter_with_no_matches(user, client):
    """T-FLT-11 (US13-A3): after the empty result the user can still clear the filter and see everything."""
    three_tasks(user)
    create_tag(user, "errands")

    _, _, empty = get_page(client, "errands")
    assert empty.has_filter_form
    assert empty.clear_href == "/tasks"

    _, _, cleared = get_page(client)
    assert sorted(cleared.names) == ["Essay", "Gym", "Laundry"]


# ---------- UC12 Al2: the user has no tasks ----------

def test_t_flt_12_user_with_no_tasks_sees_the_empty_state_whatever_the_address_says(client):
    """T-FLT-12 (US8-A2, UC12 Al2): no tasks gives the empty-state message, not the no-match message."""
    response, text, page = get_page(client, "school")

    assert response.status_code == 200
    assert NO_TASKS_MESSAGE in text
    assert NO_MATCH_MESSAGE not in text
    assert page.rows == []
    assert page.chosen == []


def test_t_flt_13_user_with_only_untagged_tasks_has_no_filter_box_and_sees_all(user, client):
    """T-FLT-13 (US13-A2): with no tags to pick there is nothing to filter by, and all tasks show."""
    insert_task(user, "Laundry", due=datetime(2026, 12, 1))

    _, text, page = get_page(client)

    assert not page.has_filter_form
    assert "Filter by tags" not in text
    assert page.names == ["Laundry"]


# ---------- The tags on offer, and the selected tags ----------

def test_t_flt_14_every_tag_of_the_user_is_offered_including_ones_no_task_uses(user, client):
    """T-FLT-14 (UC12 main flow step 3): the filter lists all of this user's tags, each once."""
    three_tasks(user)
    insert_task(user, "Taxes", due=datetime(2026, 12, 4), tags=["school"])
    create_tag(user, "errands")

    _, _, page = get_page(client)

    assert page.has_filter_form
    assert page.form_method == "get"
    assert page.form_action == "/tasks"
    assert sorted(page.offered, key=str.casefold) == ["errands", "health", "school", "writing"]


def test_t_flt_15_selected_tags_come_back_as_chips_with_a_clear_link(user, client):
    """T-FLT-15 (US13-A1, UC12 step 4): chosen tags are kept in the page so the filter can be changed."""
    three_tasks(user)

    _, text, page = get_page(client, "health", "school")

    assert sorted(page.chosen) == ["health", "school"]
    assert "writing" not in page.chosen
    assert page.clear_href == "/tasks"
    assert "Clear filter" in text


# ---------- UC12 E2: a selected tag was removed meanwhile ----------

def test_t_flt_16_a_tag_removed_meanwhile_is_ignored_and_the_list_refreshes(user, client):
    """T-FLT-16 (UC12 E2): a tag that was in the filter and has since been deleted is dropped quietly.

    The tag is first used to filter, then removed in the database, then the same address is
    requested again. The page must not fail, must not show the dead tag, and must not turn
    into an empty list because of it.
    """
    three_tasks(user)
    insert_task(user, "Taxes", due=datetime(2026, 12, 4), tags=["money"])

    _, _, before = get_page(client, "money")
    assert before.names == ["Taxes"]

    remove_tag(user, "money")
    response, text, after = get_page(client, "money")

    assert response.status_code == 200
    assert sorted(after.names) == ["Essay", "Gym", "Laundry", "Taxes"]
    assert "money" not in text
    assert after.chosen == []
    assert NO_MATCH_MESSAGE not in text


def test_t_flt_17_only_the_removed_tag_is_ignored_when_others_are_still_valid(user, client):
    """T-FLT-17 (UC12 E2, US13-A1): the valid tags in the same request still filter."""
    three_tasks(user)
    insert_task(user, "Taxes", due=datetime(2026, 12, 4), tags=["money"])
    remove_tag(user, "money")

    _, _, page = get_page(client, "health", "money")

    assert page.names == ["Gym"]
    assert page.chosen == ["health"]


def test_t_flt_18_a_tag_taken_off_a_task_meanwhile_changes_the_next_result(user, client):
    """T-FLT-18 (US13-A1, UC12 E2): the filter reads the database each time, nothing is cached."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1), tags=["school"])
    insert_task(user, "Taxes", due=datetime(2026, 12, 2), tags=["school"])

    _, _, first = get_page(client, "school")
    assert first.names == ["Essay", "Taxes"]

    unlink_tag(user, "Taxes", "school")
    _, _, second = get_page(client, "school")

    assert second.names == ["Essay"]


# ---------- US2-A2 / Q4: only this user's tasks and tags ----------

def test_t_flt_19_a_tag_name_both_users_have_filters_only_the_signed_in_users_tasks(user, client):
    """T-FLT-19 (US2-A2, Q4): two users with a 'school' tag each see only their own tasks for it."""
    other = create_user()
    insert_task(user, "Mine", due=datetime(2026, 12, 1), tags=["school"])
    insert_task(other, "Theirs", due=datetime(2026, 12, 1), tags=["school"])

    _, text, mine = get_page(client, "school")
    _, _, theirs = get_page(client_for(other), "school")

    assert mine.names == ["Mine"]
    assert "Theirs" not in text
    assert theirs.names == ["Theirs"]


def test_t_flt_20_another_users_tag_is_not_offered_and_not_accepted_in_the_address(user, client):
    """T-FLT-20 (US2-A2, Q4, UC12 postconditions): a tag only someone else has is ignored, never revealed."""
    other = create_user()
    insert_task(user, "Mine", due=datetime(2026, 12, 1), tags=["mine-tag"])
    insert_task(other, "Theirs", due=datetime(2026, 12, 1), tags=["secret-tag"])

    # Typing the other user's tag into the address does not filter and does not leak it.
    _, text, page = get_page(client, "secret-tag")
    assert page.names == ["Mine"]
    assert page.chosen == []
    assert page.offered == ["mine-tag"]
    assert "secret-tag" not in text
    assert "Theirs" not in text

    # The same goes for a user with no tasks of their own.
    loner = create_user()
    _, loner_text, loner_page = get_page(client_for(loner), "secret-tag")
    assert loner_page.rows == []
    assert "secret-tag" not in loner_text and "Theirs" not in loner_text


# ---------- US2-A3, UC12 Al4 / E1: protected page ----------

def test_t_flt_21_logged_out_visitor_with_a_filter_is_redirected_and_sees_no_tasks(user):
    """T-FLT-21 (US2-A3, UC12 Al4, E1): without a session /tasks?tag=... redirects to log in."""
    insert_task(user, "Secret", due=datetime(2026, 12, 1), tags=["school"])
    anonymous = flask_app.app.test_client()

    response = anonymous.get("/tasks", query_string={"tag": "school"})

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
    assert "Secret" not in response.get_data(as_text=True)


# ---------- UC12 E3 / Q11: database unreachable ----------

def test_t_flt_22_database_down_with_a_filter_shows_a_clear_message_not_a_stack_trace(user, client):
    """T-FLT-22 (UC12 E3, Q11): a failing connection gives a message, no filter box and no 500 page.

    db.get_connection is swapped for one that raises, the way an unreachable server does.
    """
    insert_task(user, "Essay", due=datetime(2026, 12, 1), tags=["school"])

    def unreachable(*args, **kwargs):
        raise pymysql.err.OperationalError(2003, "Can't connect to MySQL server")

    with patch.object(db, "get_connection", unreachable):
        response, text, page = get_page(client, "school")

    assert response.status_code == 200
    assert "database error" in text.lower()
    assert "Traceback" not in text
    assert NO_TASKS_MESSAGE not in text    # not misreported as an empty list
    assert NO_MATCH_MESSAGE not in text    # nor as a filter with no matches
    assert page.rows == []
    assert not page.has_filter_form


# ---------- Q5: hostile tag names ----------

def test_t_flt_23_markup_in_a_tag_name_is_escaped_in_the_list_the_chip_and_the_row(user, client):
    """T-FLT-23 (Q5): stored markup and quotes in a tag are shown as text and do not break the page."""
    nasty = "<b>bold</b>"
    quoted = 'say "hi"'
    insert_task(user, "Evil", due=datetime(2026, 12, 1), tags=[nasty, quoted])
    insert_task(user, "Plain", due=datetime(2026, 12, 2), tags=["ok"])

    response, text, page = get_page(client, nasty, quoted)

    assert response.status_code == 200
    assert "<b>bold</b>" not in text
    assert "&lt;b&gt;bold&lt;/b&gt;" in text
    assert page.names == ["Evil"]
    assert sorted(page.chosen) == sorted([nasty, quoted])
    assert sorted(page.offered) == sorted([nasty, quoted, "ok"])


def test_t_flt_24_markup_in_the_address_is_never_echoed_back(user, client):
    """T-FLT-24 (Q5): a tag in the address that is not the user's own is dropped, not written into the page."""
    insert_task(user, "Essay", due=datetime(2026, 12, 1), tags=["school"])
    attack = '"><script>alert(1)</script>'

    response, text, page = get_page(client, attack, "' OR 1=1 --")

    assert response.status_code == 200
    assert "<script>alert(1)</script>" not in text
    assert "OR 1=1" not in text
    assert page.names == ["Essay"]
    assert page.chosen == []


# ---------- UC12 postcondition: nothing is changed by viewing ----------

def test_t_flt_25_filtering_changes_nothing_in_the_database(user, client):
    """T-FLT-25 (UC12 postconditions): filtering, clearing and a no-match filter leave every row as it was."""
    three_tasks(user)
    create_tag(user, "errands")
    before = snapshot(user)

    get_page(client, "school")
    get_page(client, "school", "health")
    get_page(client, "errands")
    get_page(client, "removed-tag")
    get_page(client)

    assert snapshot(user) == before


# ---------- Q6: performance ----------

def test_t_flt_26_filtering_one_hundred_tasks_responds_in_under_three_seconds(user, client):
    """T-FLT-26 (Q6): a 100-task page filtered by a tag responds in under 3 seconds."""
    execute(
        "INSERT INTO ToDoData (item, due, status, user_id) VALUES (%s, %s, 'not started', %s)",
        [(f"Task {i:03}", datetime(2026, 12, 1), user) for i in range(100)],
        many=True,
    )
    create_tag(user, "even")
    create_tag(user, "odd")
    execute(
        "INSERT INTO TaskTags (user_id, item, tag_id) "
        "SELECT %s, %s, id FROM Tags WHERE user_id = %s AND name = %s",
        [(user, f"Task {i:03}", user, "even" if i % 2 == 0 else "odd") for i in range(100)],
        many=True,
    )

    # Measure only the actual HTTP request.
    started = time.perf_counter()
    response = client.get("/tasks", query_string={"tag": "even"})
    elapsed = time.perf_counter() - started

    page = PageReader()
    page.feed(response.get_data(as_text=True))

    assert response.status_code == 200
    assert len(page.rows) == 50
    assert all(int(name.split()[1]) % 2 == 0 for name in page.names)
    assert elapsed < 3, f"took {elapsed:.2f}s"