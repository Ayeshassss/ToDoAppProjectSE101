# Integration tests for issue 23: add a task on the Manage Tasks page
# (US5 add task, US4 tags, US15-A2 status, UC3, UC8, Q3, Q5, Q11).
#
# The add form is submitted through Flask's test client and the results are checked
# in a real MySQL test database. Nothing is mocked, with two exceptions that are named
# in their own tests: T-ADD-25 swaps in a connection that has the wrong password.
#
# Safety: this file refuses to run unless every connection setting is set in the shell
# and the database name contains "test", because the tests delete every user in it.
#
# Run with:  python -m pytest tests/test_add_integration.py -v
# Smoke only: python -m pytest tests/test_add_integration.py -m smoke

import html
import os
import re
import sys
import uuid
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

import pytest

# --------------------------------------------------
# Safety checks. These run before the app is imported, because importing the app
# loads Project/.env and would quietly fill in any setting that is missing.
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

# Kept so the helpers below still reach the real database while a test swaps db.get_connection.
REAL_GET_CONNECTION = db.get_connection

DROP_ORDER = ("TaskTags", "Tags", "ToDoData", "Users")


# --------------------------------------------------
# Database helpers (they talk to the real test database)
# --------------------------------------------------

def query(sql, params=()):
    connection = REAL_GET_CONNECTION()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
        connection.commit()
        return list(rows)
    finally:
        connection.close()


def execute(sql, params=()):
    connection = REAL_GET_CONNECTION()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            last_id = cursor.lastrowid
        connection.commit()
        return last_id
    finally:
        connection.close()


def create_user():
    return execute("INSERT INTO Users (username, password_hash) VALUES (%s, %s)",
                   (f"u_{uuid.uuid4().hex[:12]}", "not-a-real-hash"))


def tasks_of(user_id):
    return query("SELECT item, started, due, done, status FROM ToDoData "
                 "WHERE user_id = %s ORDER BY item", (user_id,))


def tag_names_of(user_id):
    rows = query("SELECT name FROM Tags WHERE user_id = %s ORDER BY name", (user_id,))
    return [row["name"] for row in rows]


def tags_on(user_id, item):
    rows = query("SELECT t.name FROM TaskTags tt "
                 "JOIN Tags t ON t.id = tt.tag_id AND t.user_id = tt.user_id "
                 "WHERE tt.user_id = %s AND tt.item = %s ORDER BY t.name", (user_id, item))
    return [row["name"] for row in rows]


def count_rows(table):
    return query(f"SELECT COUNT(*) AS n FROM {table}")[0]["n"]


# --------------------------------------------------
# Fixtures
# --------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def schema():
    """Start the session with the current schema, built fresh in the test database."""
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
    """Sign the user in by setting the session the way Flask-Login does."""
    with client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


@pytest.fixture
def user():
    return create_user()


@pytest.fixture
def client(user):
    """A test client that is signed in as `user`."""
    test_client = flask_app.app.test_client()
    sign_in(test_client, user)
    return test_client


def second_user_client():
    other = create_user()
    other_client = flask_app.app.test_client()
    sign_in(other_client, other)
    return other, other_client


# --------------------------------------------------
# Form and page helpers
# --------------------------------------------------

def form(**overrides):
    """A valid add form. Pass None for a field to leave it out of the post altogether."""
    data = {"task_add": "Homework", "tags_add": "", "status_add": "not started",
            "start_add": "", "due_add": "2026-12-01"}
    data.update(overrides)
    return {key: value for key, value in data.items() if value is not None}


def add_task(client, **overrides):
    return client.post("/add", data=form(**overrides), follow_redirects=True)


def raw(response):
    return response.get_data(as_text=True)


def messages(response):
    """Every message the page shows the user: flashed ones and the red form errors."""
    text = raw(response)
    found = []
    for block in re.findall(r'<div class\s*=\s*"flashfield">(.*?)</div>', text, re.S):
        found += re.findall(r"<p>(.*?)</p>", block, re.S)
    found += re.findall(r'<span class\s*=\s*"form_error">\[(.*?)\]</span>', text, re.S)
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
# Adding a task: the main flow (US5-A1, UC3)
# --------------------------------------------------

@pytest.mark.smoke
def test_t_add_01_adds_a_task_for_the_signed_in_user(client, user):
    """US5-A1, UC3: a name and a due date save one task under this user and show a confirmation."""
    response = add_task(client, task_add="Essay", due_add="2026-12-01")

    assert response.request.path == "/manage-tasks"
    assert says(response, "task added")
    rows = tasks_of(user)
    assert len(rows) == 1
    assert rows[0]["item"] == "Essay"
    assert rows[0]["due"] == datetime(2026, 12, 1)
    assert count_rows("ToDoData") == 1


@pytest.mark.parametrize("name", ["", None], ids=["empty-name", "name-missing"])
def test_t_add_02_name_is_required(client, user, name):
    """US5-A2, UC3 E1: no name means nothing is saved and the message says the name is required."""
    response = add_task(client, task_add=name)

    assert says(response, "name", "required")
    assert tasks_of(user) == []


@pytest.mark.parametrize("due", ["", None], ids=["empty-due", "due-missing"])
def test_t_add_03_due_date_is_required(client, user, due):
    """US5-A2, UC3 E1: no due date means nothing is saved and the message says it is required."""
    response = add_task(client, due_add=due)

    assert says(response, "due", "required")
    assert tasks_of(user) == []


def test_t_add_04_a_name_of_only_spaces_counts_as_missing(client, user):
    """US5-A2, R22: a name of only spaces is treated as missing."""
    response = add_task(client, task_add="     ")

    assert says(response, "name", "required")
    assert tasks_of(user) == []


# --------------------------------------------------
# Dates (US5-A3, US5-A5)
# --------------------------------------------------

def test_t_add_05_due_date_before_start_date_is_rejected(client, user):
    """US5-A3, UC3 E2: a due date before the start date is refused with a message."""
    response = add_task(client, start_add="2026-12-05", due_add="2026-12-01")

    assert says(response, "due", "before", "start")
    assert tasks_of(user) == []


def test_t_add_06_due_date_equal_to_start_date_is_accepted(client, user):
    """US5-A3: the same day for both is fine (boundary)."""
    add_task(client, task_add="SameDay", start_add="2026-12-01", due_add="2026-12-01")

    assert [r["item"] for r in tasks_of(user)] == ["SameDay"]


def test_t_add_07_duplicate_name_for_the_same_user_is_rejected(client, user):
    """US5-A4, UC3 E3: a second task with the same name is refused and points to Update."""
    add_task(client, task_add="Essay", due_add="2026-12-01")
    response = add_task(client, task_add="Essay", due_add="2027-01-01")

    assert says(response, "already exists", "update")
    rows = tasks_of(user)
    assert len(rows) == 1
    assert rows[0]["due"] == datetime(2026, 12, 1)  # the original is unchanged


def test_t_add_08_same_name_for_a_second_user_is_accepted(client, user):
    """R3: task names are unique per user, so a second user can use the same name."""
    add_task(client, task_add="Essay", due_add="2026-12-01")
    other, other_client = second_user_client()

    response = add_task(other_client, task_add="Essay", due_add="2027-01-15")

    assert says(response, "task added")
    assert [r["due"] for r in tasks_of(user)] == [datetime(2026, 12, 1)]  # first user untouched
    assert [r["due"] for r in tasks_of(other)] == [datetime(2027, 1, 15)]


@pytest.mark.parametrize("field", ["due_add", "start_add"])
def test_t_add_09_badly_formatted_dates_name_the_format(client, user, field):
    """US5-A5, UC3 E5: a date that is not YYYY-MM-DD is refused and the message says the format."""
    kwargs = {field: "16/11/2026"}
    if field == "start_add":
        kwargs["due_add"] = "2026-12-01"
    response = add_task(client, **kwargs)

    assert says(response, "YYYY-MM-DD")
    assert tasks_of(user) == []


def test_t_add_10_impossible_date_is_rejected(client, user):
    """US5-A5: a well-formed but impossible date (30 February) is refused, not saved or changed."""
    response = add_task(client, due_add="2026-02-30")

    assert says(response, "YYYY-MM-DD")
    assert tasks_of(user) == []


def test_t_add_10_date_far_outside_what_the_database_stores(client, user, record_property):
    """US5-A5: a very early date is handled (saved or refused) and never ends in a server error."""
    response = add_task(client, due_add="0001-01-01")

    assert response.status_code == 200
    rows = tasks_of(user)
    assert len(rows) <= 1  # nothing half-saved
    record_property("outcome", "saved" if rows else "refused: " + " | ".join(messages(response)))


def test_t_add_11_start_date_is_optional(client, user):
    """UC3 Al1: a start date is saved when given, and left empty when the field is sent empty."""
    add_task(client, task_add="WithStart", start_add="2026-11-20")
    add_task(client, task_add="NoStart", start_add="")

    by_name = {r["item"]: r for r in tasks_of(user)}
    assert by_name["WithStart"]["started"] == datetime(2026, 11, 20)
    assert by_name["NoStart"]["started"] is None


# --------------------------------------------------
# Status (US5-A6, US15-A2)
# --------------------------------------------------

@pytest.mark.parametrize("status", ["not started", "in progress"])
def test_t_add_12_a_task_is_saved_with_the_chosen_status(client, user, status):
    """US5-A6, US15-A2, UC3 Al3: both allowed statuses are saved as chosen."""
    add_task(client, task_add="Essay", status_add=status)

    assert [r["status"] for r in tasks_of(user)] == [status]


def test_t_add_13_no_status_sent_defaults_to_not_started(client, user):
    """US5-A6: a post with no status field is saved as 'not started'."""
    add_task(client, task_add="Essay", status_add=None)

    assert [r["status"] for r in tasks_of(user)] == ["not started"]


def test_t_add_14_finished_is_not_offered_and_not_accepted(client, user):
    """US5-A6, US15-A2: the page offers two statuses only, and a posted 'finished' is refused."""
    page = client.get("/manage-tasks")
    assert read_form(page, "add-task").options["status_add"] == ["not started", "in progress"]

    response = add_task(client, status_add="finished")

    assert says(response, "valid choice")
    assert tasks_of(user) == []


# --------------------------------------------------
# Tags (US4-A1, US4-A2, UC3 E4, UC8)
# --------------------------------------------------

def test_t_add_15_tags_are_saved_and_linked_to_that_task_only(client, user):
    """US4-A1, UC3 Al2: one tag, then several, are saved and linked to their own task."""
    add_task(client, task_add="One", tags_add="school")
    add_task(client, task_add="Several", tags_add="work, home")

    assert tags_on(user, "One") == ["school"]
    assert tags_on(user, "Several") == ["home", "work"]
    assert tag_names_of(user) == ["home", "school", "work"]


def test_t_add_16_new_tags_join_the_list_once_and_other_users_are_untouched(client, user):
    """US4-A2, UC8: an existing tag is reused, not duplicated, and another user's list is unchanged."""
    other, _ = second_user_client()
    add_task(client, task_add="One", tags_add="school")
    add_task(client, task_add="Two", tags_add="school, urgent")

    assert tag_names_of(user) == ["school", "urgent"]
    assert tags_on(user, "Two") == ["school", "urgent"]
    assert tag_names_of(other) == []


def test_t_add_17_tag_length_limit_is_25_characters(client, user):
    """UC3 E4: a 25-character tag is saved, a 26-character tag is refused with a message."""
    add_task(client, task_add="Fits", tags_add="a" * 25)
    response = add_task(client, task_add="TooLong", tags_add="a" * 26)

    assert tags_on(user, "Fits") == ["a" * 25]
    assert says(response, "tag", "25")
    assert [r["item"] for r in tasks_of(user)] == ["Fits"]


def test_t_add_18_blank_tags_are_ignored(client, user):
    """UC8 E1: empty entries never become tags, and the task is saved with the real tags only."""
    add_task(client, task_add="NoTags", tags_add="")
    add_task(client, task_add="Blanks", tags_add="work,, ,home")
    add_task(client, task_add="Commas", tags_add=",,,")

    assert tags_on(user, "NoTags") == []
    assert tags_on(user, "Blanks") == ["home", "work"]
    assert tags_on(user, "Commas") == []
    assert sorted(r["item"] for r in tasks_of(user)) == ["Blanks", "Commas", "NoTags"]
    assert tag_names_of(user) == ["home", "work"]


HOSTILE_NAMES = ["x'); DROP TABLE ToDoData;--", "<script>alert(1)</script>", 'a" OR "1"="1']


@pytest.mark.parametrize("name", HOSTILE_NAMES, ids=["sql-fragment", "markup", "quotes"])
def test_t_add_19_hostile_names_are_stored_as_plain_text(client, user, name):
    """Q5: quotes, SQL fragments and markup are saved as text and change nothing else."""
    add_task(client, task_add=name)

    assert [r["item"] for r in tasks_of(user)] == [name]
    assert count_rows("Users") == 1  # the tables are all still there and intact


def test_t_add_19_hostile_tags_are_stored_as_plain_text(client, user):
    """Q5: hostile tag text is saved as text and the tables survive."""
    hostile_tags = ["<b>x</b>", "y'); DROP TABLE Tags;--"]
    add_task(client, task_add="Essay", tags_add=", ".join(hostile_tags))

    assert sorted(tags_on(user, "Essay")) == sorted(hostile_tags)
    assert count_rows("ToDoData") == 1


def test_t_add_19_markup_is_shown_as_text_when_the_form_is_shown_again(client, user):
    """Q5: when the form comes back with an error, markup the user typed is escaped, not run."""
    response = add_task(client, task_add="<script>alert(1)</script>", due_add="nonsense")

    assert "<script>alert(1)</script>" not in raw(response)
    assert "&lt;script&gt;" in raw(response)


def test_t_add_20_a_bad_tag_rejects_the_whole_add(client, user):
    """UC3 postcondition: a valid task with an invalid tag saves neither the task nor any tag."""
    response = add_task(client, task_add="Essay", tags_add="ok, " + "t" * 26)

    assert says(response, "tag", "25")
    assert tasks_of(user) == []
    assert tag_names_of(user) == []


def test_t_add_29_tag_names_that_differ_only_in_letter_case(client, user):
    """US4-A2: 'work, Work' in one add and 'WORK' in another end up as one tag (database case rules)."""
    collation = query("SELECT COLLATION_NAME AS c FROM information_schema.COLUMNS "
                      "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'Tags' "
                      "AND COLUMN_NAME = 'name'")[0]["c"]
    if not collation.endswith("_ci"):
        pytest.skip(f"this database compares tag names case-sensitively ({collation})")

    add_task(client, task_add="One", tags_add="work, Work")
    response = add_task(client, task_add="Two", tags_add="WORK")

    assert says(response, "task added")
    assert tag_names_of(user) == ["work"]
    assert tags_on(user, "One") == ["work"]
    assert tags_on(user, "Two") == ["work"]
    assert count_rows("TaskTags") == 2


# --------------------------------------------------
# The rest of the page, access and wiring
# --------------------------------------------------

def test_t_add_21_adding_leaves_the_update_and_delete_forms_alone(client, user):
    """Page integration: after an add that works and one that fails, the other forms are still empty."""
    after_success = add_task(client, task_add="Essay")
    after_failure = add_task(client, task_add="", due_add="")
    page = client.get("/manage-tasks")

    for response in (page, after_failure):
        update_reader = read_form(response, "update-task")
        delete_reader = read_form(response, "delete-task")

        assert update_reader.action == "/manage-tasks"
        assert delete_reader.action == "/delete"

        for div_id, reader in (
            ("update-task", update_reader),
            ("delete-task", delete_reader),
        ):
            typed = {
                k: v for k, v in reader.inputs.items()
                if k not in ("submit", "csrf_token")
            }
            assert all(value == "" for value in typed.values()), (div_id, typed)

    assert after_success.status_code == 200


def test_t_add_22_logged_out_visitors_are_refused(user):
    """US2-A3, Q3: the page and the add route both send a logged-out visitor to login."""
    visitor = flask_app.app.test_client()

    page = visitor.get("/manage-tasks")
    post = visitor.post("/add", data=form())

    assert page.status_code == 302 and "/login" in page.headers["Location"]
    assert post.status_code == 302 and "/login" in post.headers["Location"]
    assert count_rows("ToDoData") == 0


def test_t_add_23_the_page_form_posts_where_the_add_handling_is(client, user):
    """UC3 main flow: read the real form off the page and submit exactly what a browser would."""
    page = client.get("/manage-tasks")
    reader = read_form(page, "add-task")

    wanted = {"task_add", "tags_add", "status_add", "start_add", "due_add"}
    assert wanted <= set(reader.inputs) | set(reader.options)

    data = dict(reader.inputs)  # hidden fields and the submit button, as a browser sends them
    data.update(task_add="Typed on the page", due_add="2026-12-01",
                status_add=reader.options["status_add"][0])
    response = client.post(reader.action, data=data, follow_redirects=True)

    assert [r["item"] for r in tasks_of(user)] == ["Typed on the page"]
    assert says(response, "task added")


@pytest.mark.parametrize("length", [255, 256])
def test_t_add_24_task_name_length_limit_is_255(client, user, length):
    """US5: a 255-character name is saved, a 256-character name is refused with a message."""
    response = add_task(client, task_add="n" * length)

    if length == 255:
        assert [r["item"] for r in tasks_of(user)] == ["n" * 255]
    else:
        assert response.status_code == 200
        assert says(response, "255")
        assert tasks_of(user) == []


def test_t_add_24_trailing_spaces_near_the_limit(client, user, record_property):
    """US5: record how spaces after a long name are counted (the name is trimmed before saving)."""
    response = add_task(client, task_add="z" * 250 + " " * 10)

    assert response.status_code == 200
    rows = tasks_of(user)
    assert len(rows) <= 1
    if rows:
        assert rows[0]["item"] == "z" * 250
    record_property("outcome", "saved trimmed" if rows else "refused: " + " | ".join(messages(response)))


def test_t_add_25_a_failing_database_gives_a_message_and_saves_nothing(
    client, user, monkeypatch
):
    """UC3 E6, Q11: a failed insert displays a clear message and saves nothing.

    Only the task insertion uses the wrong database password.
    """
    # Prevent unrelated database reads before and after the insertion.
    monkeypatch.setattr(flask_app, "get_user_tag_suggestions", lambda user_id: [])
    monkeypatch.setattr(flask_app, "fetch_all_tasks", lambda user_id: [])

    def connection_with_wrong_password():
        original = os.environ["SE101_DB_PASSWORD"]
        os.environ["SE101_DB_PASSWORD"] = "wrong-password-for-this-test"
        try:
            return REAL_GET_CONNECTION()
        finally:
            os.environ["SE101_DB_PASSWORD"] = original

    monkeypatch.setattr(db, "get_connection", connection_with_wrong_password)

    response = add_task(client, task_add="Essay")

    assert response.status_code == 200
    assert says(response, "database", "nothing was saved")
    assert "Traceback" not in raw(response)
    assert 'value="Essay"' in raw(response)

    # Use the original connection function to verify the database.
    assert tasks_of(user) == []

def test_t_add_26_the_add_route_ignores_the_update_forms_fields(client, user):
    """UC3, page integration: posting only the update form's fields to the add route saves nothing."""
    response = client.post("/add", data={
        "task_update": "Essay", "tags_update": "", "status_update": "finished",
        "start_update": "", "due_update": "2026-12-01", "finished_update": "",
    }, follow_redirects=True)

    assert says(response, "name", "required")
    assert says(response, "due", "required")
    assert tasks_of(user) == []


def test_t_add_30_a_failure_after_the_task_insert_leaves_nothing_behind(
    client, user
):
    """UC3 postcondition: a failed tag link rolls back the task and tag."""

    execute("""
        CREATE TRIGGER fail_task_tag_insert
        BEFORE INSERT ON TaskTags
        FOR EACH ROW
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Intentional TaskTags failure'
    """)

    try:
        response = add_task(
            client,
            task_add="Essay",
            tags_add="school",
        )

        assert response.status_code == 200
        assert says(response, "database", "nothing was saved")

        # The task insert and tag insert must both have rolled back.
        assert tasks_of(user) == []
        assert tag_names_of(user) == []
        assert tags_on(user, "Essay") == []

    finally:
        execute("DROP TRIGGER IF EXISTS fail_task_tag_insert")