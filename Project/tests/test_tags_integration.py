# Integration tests for US4 Tags (UC3, UC6, UC9)

import os
import sys
from pathlib import Path

import pymysql
import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import db  # noqa: E402  (loads .env; values already set in the terminal win)

# Safety guard: refuse to run against anything that isn't clearly a test database.
if "test" not in os.environ.get("SE101_DB_NAME", "").lower():
    pytest.exit(
        "Refusing to run: SE101_DB_NAME must contain 'test' "
        f"(got {os.environ.get('SE101_DB_NAME')!r}).",
        returncode=2,
    )

import app  # noqa: E402


# ---------- helpers ----------

def run(sql, params=None, fetch=False):
    connection = db.get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall() if fetch else None
        connection.commit()
        return rows
    finally:
        connection.close()


def add_user(username, password_hash="hash"):
    connection = db.get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO Users (username, password_hash) VALUES (%s, %s)",
                (username, password_hash),
            )
            user_id = cursor.lastrowid
        connection.commit()
        return user_id
    finally:
        connection.close()


def add_task_row(user_id, item):
    run("INSERT INTO ToDoData (item, user_id) VALUES (%s, %s)", (item, user_id))


def add_tag(user_id, name):
    """Add a tag to one user's available tags and return its id."""
    connection = db.get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO Tags (user_id, name) VALUES (%s, %s)",
                (user_id, name),
            )
            tag_id = cursor.lastrowid
        connection.commit()
        return tag_id
    finally:
        connection.close()


def assign_tag(user_id, item, tag_id):
    run(
        "INSERT INTO TaskTags (user_id, item, tag_id) VALUES (%s, %s, %s)",
        (user_id, item, tag_id),
    )


def remove_tag(user_id, tag_id):
    """Remove a tag from one user's available tags."""
    run("DELETE FROM Tags WHERE id = %s AND user_id = %s", (tag_id, user_id))


def tags_on_task(user_id, item):
    """The tag names shown with a task (what the task table would display)."""
    rows = run(
        "SELECT t.name FROM TaskTags tt "
        "JOIN Tags t ON t.id = tt.tag_id AND t.user_id = tt.user_id "
        "WHERE tt.user_id = %s AND tt.item = %s",
        (user_id, item),
        fetch=True,
    )
    return {row["name"] for row in rows}


def available_tags(user_id):
    """The tag names in one user's available tag list."""
    rows = run("SELECT name FROM Tags WHERE user_id = %s", (user_id,), fetch=True)
    return {row["name"] for row in rows}


def count(table, where="1=1", params=None):
    sql = f"SELECT COUNT(*) AS n FROM {table} WHERE {where}"
    return run(sql, params, fetch=True)[0]["n"]


def drop_all():
    run("DROP TABLE IF EXISTS TaskTags")  # depends on ToDoData and Tags
    run("DROP TABLE IF EXISTS Tags")
    run("DROP TABLE IF EXISTS ToDoData")
    run("DROP TABLE IF EXISTS Users")


def clear_all_data():
    """Delete table rows without dropping the tables."""
    connection = db.get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM TaskTags")
            cursor.execute("DELETE FROM ToDoData")
            cursor.execute("DELETE FROM Tags")
            cursor.execute("DELETE FROM Users")
        connection.commit()
    finally:
        connection.close()


@pytest.fixture(scope="session", autouse=True)
def schema():
    """Create the database tables once and leave them in place."""
    app.initialize_database()


@pytest.fixture(autouse=True)
def clean_database(schema):
    """Keep tests isolated by clearing data, not dropping tables."""
    clear_all_data()
    yield
    clear_all_data()


@pytest.fixture
def alice(schema):
    """A user with one task, 'Homework'."""
    user = add_user("alice")
    add_task_row(user, "Homework")
    return user


@pytest.fixture
def bob(schema):
    """A second user with a task that has the same name as alice's."""
    user = add_user("bob")
    add_task_row(user, "Homework")
    return user


# ---------- US4-A1: assigned tags are saved and shown with the task ----------

@pytest.mark.smoke
def test_t_tag_01_assigned_tags_are_saved_and_shown_with_their_task(alice):
    """T-TAG-01 (US4-A1): several tags on a task come back with it, and only with it."""
    add_task_row(alice, "Laundry")
    for name in ("urgent", "school", "math"):
        assign_tag(alice, "Homework", add_tag(alice, name))

    assert tags_on_task(alice, "Homework") == {"urgent", "school", "math"}
    assert tags_on_task(alice, "Laundry") == set()


def test_t_tag_02_invalid_assignments_are_rejected(alice, bob):
    """T-TAG-02 (US4-A1): a duplicate, a missing task, or another user's tag is refused."""
    urgent = add_tag(alice, "urgent")
    bobs_tag = add_tag(bob, "private")
    assign_tag(alice, "Homework", urgent)

    with pytest.raises(pymysql.err.IntegrityError) as error:
        assign_tag(alice, "Homework", urgent)  # same tag twice on one task
    assert error.value.args[0] == 1062  # duplicate entry

    with pytest.raises(pymysql.err.IntegrityError) as error:
        assign_tag(alice, "No such task", urgent)  # task does not exist
    assert error.value.args[0] == 1452  # foreign key constraint fails

    with pytest.raises(pymysql.err.IntegrityError) as error:
        assign_tag(alice, "Homework", bobs_tag)  # tag belongs to someone else
    assert error.value.args[0] == 1452

    assert tags_on_task(alice, "Homework") == {"urgent"}
    assert count("TaskTags") == 1


# ---------- US4-A2: a user's tag list changes, other users' lists do not ----------

def test_t_tag_03_added_tag_appears_in_own_list_only(alice, bob):
    """T-TAG-03 (US4-A2): adding a tag changes this user's list and not another's."""
    add_tag(alice, "urgent")
    assert available_tags(alice) == {"urgent"}
    assert available_tags(bob) == set()

    # Both users may have a tag with the same name; they are separate tags.
    add_tag(bob, "urgent")
    assert count("Tags", "name = %s", ("urgent",)) == 2


def test_t_tag_04_removed_tag_leaves_own_list_only(alice, bob):
    """T-TAG-04 (US4-A2): removing a tag changes this user's list and not another's."""
    alice_urgent = add_tag(alice, "urgent")
    add_tag(alice, "school")
    bob_urgent = add_tag(bob, "urgent")

    remove_tag(bob, alice_urgent)  # bob cannot remove alice's tag
    assert available_tags(alice) == {"urgent", "school"}

    remove_tag(alice, alice_urgent)
    assert available_tags(alice) == {"school"}
    assert available_tags(bob) == {"urgent"}
    assert count("Tags", "id = %s", (bob_urgent,)) == 1


def test_t_tag_05_duplicate_or_nameless_tag_rejected(alice):
    """T-TAG-05 (US4-A2, UC9 3a/3b): same name twice, or no name, is refused."""
    add_tag(alice, "urgent")
    with pytest.raises(pymysql.err.IntegrityError) as error:
        add_tag(alice, "urgent")
    assert error.value.args[0] == 1062

    with pytest.raises(pymysql.err.IntegrityError):
        run("INSERT INTO Tags (user_id, name) VALUES (%s, %s)", (alice, None))

    assert available_tags(alice) == {"urgent"}


# ---------- US4-A3: removing a tag in use clears it from tasks, keeps tasks ----------

def test_t_tag_06_removing_tag_in_use_removes_it_and_keeps_the_task(alice):
    """T-TAG-06 (US4-A3): the tag leaves the task; the task itself stays."""
    urgent = add_tag(alice, "urgent")
    assign_tag(alice, "Homework", urgent)

    remove_tag(alice, urgent)

    assert tags_on_task(alice, "Homework") == set()
    assert count("TaskTags", "user_id = %s", (alice,)) == 0
    assert count("ToDoData", "user_id = %s AND item = %s", (alice, "Homework")) == 1


def test_t_tag_07_removal_clears_every_task_but_keeps_other_tags(alice):
    """T-TAG-07 (US4-A3): a tag on several tasks goes from all; other tags stay."""
    add_task_row(alice, "Laundry")
    home = add_tag(alice, "home")
    school = add_tag(alice, "school")
    assign_tag(alice, "Homework", home)
    assign_tag(alice, "Homework", school)
    assign_tag(alice, "Laundry", home)

    remove_tag(alice, home)

    assert tags_on_task(alice, "Homework") == {"school"}
    assert tags_on_task(alice, "Laundry") == set()
    assert count("ToDoData", "user_id = %s", (alice,)) == 2


def test_t_tag_08_removal_does_not_touch_another_users_same_named_tag(alice, bob):
    """T-TAG-08 (US4-A3, US4-A2): bob's 'urgent' and its task link survive alice's removal."""
    alice_tag = add_tag(alice, "urgent")
    bob_tag = add_tag(bob, "urgent")
    assign_tag(alice, "Homework", alice_tag)
    assign_tag(bob, "Homework", bob_tag)

    remove_tag(alice, alice_tag)

    assert tags_on_task(alice, "Homework") == set()
    assert tags_on_task(bob, "Homework") == {"urgent"}
    assert count("ToDoData") == 2