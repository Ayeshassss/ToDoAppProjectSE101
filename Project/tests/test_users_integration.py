# test_users_integration.py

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


def count(table, where="1=1", params=None):
    sql = f"SELECT COUNT(*) AS n FROM {table} WHERE {where}"
    return run(sql, params, fetch=True)[0]["n"]


def drop_all():
    run("DROP TABLE IF EXISTS TaskTags")  # depends on ToDoData and Tags
    run("DROP TABLE IF EXISTS Tags")
    run("DROP TABLE IF EXISTS ToDoData")
    run("DROP TABLE IF EXISTS Users")

# ---------- fixtures ----------

@pytest.fixture(scope="session", autouse=True)
def schema():
    """Create the database tables once and leave them in place."""
    app.initialize_database()


@pytest.fixture(autouse=True)
def clean_database(schema):
    """Clear table data before and after each test without dropping tables."""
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

    yield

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

# ---------- tests ----------

@pytest.mark.smoke
def test_t_db_01_tables_created():
    """T-DB-01 (R5): Users and ToDoData both exist after setup."""
    app.initialize_database()
    rows = run("SHOW TABLES", fetch=True)
    names = {list(row.values())[0].lower() for row in rows}
    assert {"users", "tododata"} <= names


def test_t_db_02_duplicate_username_rejected(schema):
    """T-DB-02 (R1): a second user with the same username is refused."""
    add_user("alice")
    with pytest.raises(pymysql.err.IntegrityError) as error:
        add_user("alice")
    assert error.value.args[0] == 1062  # duplicate entry
    assert count("Users", "username = %s", ("alice",)) == 1


@pytest.mark.parametrize(
    "username, password_hash",
    [(None, "hash"), ("bob", None)],
    ids=["missing-username", "missing-hash"],
)
def test_t_db_03_missing_user_fields_rejected(schema, username, password_hash):
    """T-DB-03 (R1): a user without a username or a hash is refused."""
    with pytest.raises(pymysql.err.IntegrityError):
        run(
            "INSERT INTO Users (username, password_hash) VALUES (%s, %s)",
            (username, password_hash),
        )
    assert count("Users") == 0


def test_t_db_04_same_task_name_allowed_for_different_users(schema):
    """T-DB-04 (R3): two users can each have a task called Homework."""
    user_a = add_user("alice")
    user_b = add_user("bob")
    add_task_row(user_a, "Homework")
    add_task_row(user_b, "Homework")
    assert count("ToDoData", "item = %s", ("Homework",)) == 2


def test_t_db_05_same_task_name_twice_for_one_user_rejected(schema):
    """T-DB-05 (R3): one user cannot have two tasks with the same name."""
    user = add_user("alice")
    add_task_row(user, "Homework")
    with pytest.raises(pymysql.err.IntegrityError) as error:
        add_task_row(user, "Homework")
    assert error.value.args[0] == 1062
    assert count("ToDoData") == 1


def test_t_db_06_task_without_user_rejected(schema):
    """T-DB-06 (R2): a task with no user is refused."""
    with pytest.raises(pymysql.err.IntegrityError):
        add_task_row(None, "Orphan")
    assert count("ToDoData") == 0


def test_t_db_07_task_for_nonexistent_user_rejected(schema):
    """T-DB-07 (R2): a task for a user id that does not exist is refused."""
    with pytest.raises(pymysql.err.IntegrityError) as error:
        add_task_row(999999, "Ghost")
    assert error.value.args[0] == 1452  # foreign key constraint fails
    assert count("ToDoData") == 0


def test_t_db_08_deleting_user_removes_only_their_tasks(schema):
    """T-DB-08 (R4): deleting a user removes their tasks, not other users' tasks."""
    user_a = add_user("alice")
    user_b = add_user("bob")
    add_task_row(user_a, "A-task")
    add_task_row(user_b, "B-task")

    run("DELETE FROM Users WHERE id = %s", (user_a,))

    assert count("ToDoData", "user_id = %s", (user_a,)) == 0
    assert count("ToDoData", "user_id = %s", (user_b,)) == 1


def test_t_db_09_username_length_boundary(schema):
    """T-DB-09 (R7): 50 characters accepted, 51 refused (not silently cut)."""
    add_user("a" * 50)
    assert count("Users") == 1
    with pytest.raises(pymysql.err.DataError):
        add_user("b" * 51)
    assert count("Users") == 1


def test_t_db_10_usernames_differing_only_by_case_collide(schema):
    """T-DB-10 (R8): 'Alice' and 'alice' are treated as the same username.

    Follows R8 as written in the requirements doc (proposal awaiting Product
    Owner confirmation). If the team decides otherwise, flip this expectation.
    """
    add_user("Alice")
    with pytest.raises(pymysql.err.IntegrityError):
        add_user("alice")


def test_t_db_11_setup_twice_is_safe_and_keeps_data(schema):
    """T-DB-11 (R5): running setup again neither errors nor loses data."""
    user = add_user("alice")
    add_task_row(user, "Homework")

    app.initialize_database()

    assert count("Users") == 1
    assert count("ToDoData") == 1


def test_t_db_12_password_hash_length_boundary(schema):
    """T-DB-12 (R9): a 255-character hash is accepted, 256 is refused."""
    add_user("alice", "h" * 255)
    with pytest.raises(pymysql.err.DataError):
        add_user("bob", "h" * 256)
    assert count("Users") == 1


@pytest.mark.smoke
def test_t_smoke_01_user_and_task_round_trip(schema):
    """T-SMOKE-01 (R1, R2): insert a user and a task, read them back."""
    user = add_user("alice")
    add_task_row(user, "Homework")
    rows = run("SELECT item FROM ToDoData WHERE user_id = %s", (user,), fetch=True)
    assert [row["item"] for row in rows] == ["Homework"]
