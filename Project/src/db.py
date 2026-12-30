
import os, sys, pymysql
from pathlib import Path

import pymysql
from pymysql.constants import CLIENT
from dotenv import load_dotenv

from datetime import datetime, date, timedelta

# Project/.env
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


ca_path = Path(os.environ["SE101_DB_CA"])

if not ca_path.is_absolute():
    ca_path = PROJECT_ROOT / ca_path

ca_path = ca_path.resolve()


Task = tuple[str, str, datetime, datetime, datetime|None]

def get_connection():
    """Open a connection using credentials from the environment."""
    missing = [
        name for name in (
            "SE101_DB_HOST",
            "SE101_DB_PORT",
            "SE101_DB_USER",
            "SE101_DB_PASSWORD",
            "SE101_DB_NAME",
        )
        if not os.environ.get(name)
    ]

    if missing:
        raise RuntimeError(
            "Not set in the environment: " + ", ".join(missing)
        )

    host = os.environ["SE101_DB_HOST"]
    ca = os.environ.get("SE101_DB_CA")

    if ca:
        PROJECT_ROOT = Path(__file__).resolve().parents[1]

        if ca:
            ca_path = Path(str(ca).strip()).expanduser()

            if not ca_path.is_absolute():
                ca_path = PROJECT_ROOT.joinpath(ca_path)

            ca_path = ca_path.resolve()

            if not ca_path.is_file():
                raise FileNotFoundError(f"CA certificate not found: {ca_path}")

            ssl_opts = {"ca": str(ca_path)}

    elif host in ("localhost", "127.0.0.1", "::1"):
        ssl_opts = None

    else:
        raise RuntimeError(
            f"SE101_DB_CA is not set, and {host} is not this machine. "
            "A network connection must be encrypted. Download ca.pem "
            "from the Aiven service page and set SE101_DB_CA to its path."
        )

    return pymysql.connect(
        host=host,
        port=int(os.environ["SE101_DB_PORT"]),
        user=os.environ["SE101_DB_USER"],
        password=os.environ["SE101_DB_PASSWORD"],
        database=os.environ["SE101_DB_NAME"],
        ssl=ssl_opts,
        cursorclass=pymysql.cursors.DictCursor,
        client_flag=CLIENT.FOUND_ROWS,
    )

def _insert_task(user_id: int, item: str, started: date | None, due: date,
                 status: str, tag_names: list[str]) -> None:
    """Insert one task for one user, plus its tags, in a single transaction.

    Either the task and all its tags are saved, or nothing is.
    """
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO ToDoData (item, started, due, status, user_id) "
                "VALUES (%s, %s, %s, %s, %s)",
                (item, started, due, status, user_id),
            )

            for name in tag_names:
                # Add the tag to this user's available tags if it is new.
                cursor.execute(
                    "INSERT INTO Tags (user_id, name) VALUES (%s, %s) "
                    "ON DUPLICATE KEY UPDATE name = name",
                    (user_id, name),
                )
                # Link it to the task by looking the id up by name.
                cursor.execute(
                    "INSERT INTO TaskTags (user_id, item, tag_id) "
                    "SELECT %s, %s, id FROM Tags WHERE user_id = %s AND name = %s",
                    (user_id, item, user_id, name),
                )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    # Clean up and close the connection at the end.
    finally:
        connection.close()

def _fetch_all_tasks(user_id: int) -> list:
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            query = """
                SELECT
                    td.item,
                    td.started,
                    td.due,
                    td.done,
                    td.status,
                    GROUP_CONCAT(t.name SEPARATOR ',') AS tags
                FROM ToDoData td
                LEFT JOIN TaskTags tt ON td.user_id = tt.user_id AND td.item = tt.item
                LEFT JOIN Tags t ON tt.tag_id = t.id AND tt.user_id = t.user_id
                WHERE td.user_id = %s
                GROUP BY td.user_id, td.item;
            """

            cursor.execute(query, (user_id,))
            return cursor.fetchall()

    finally:
        connection.close()


def finish_task_in_db(user_id: int, task_item: str) -> bool:
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE ToDoData
                SET status = 'finished', done = NOW()
                WHERE user_id = %s
                AND item = %s
                AND done IS NULL
                """,
                (user_id, task_item),
            )

            rows_affected = cursor.rowcount

        connection.commit()

        return rows_affected > 0

    finally:
        connection.close()


def save_task_for_user(
    user_id: int,
    item: str,
    started: date | None,
    due: date,
    status: str,
    done: datetime | None,
    tag_names: list[str],
) -> bool:
    """Update a user's task and replace its tags atomically."""
    if status not in (
        "not started",
        "in progress",
        "finished",
    ):
        raise ValueError("Invalid status.")

    if any(len(tag) > 25 for tag in tag_names):
        raise ValueError(
            "Each tag can be at most 25 characters."
        )

    if status == "finished":
        done = done or datetime.now()
    else:
        done = None

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            # Check that this task belongs to the current user.
            cursor.execute(
                """
                SELECT item
                FROM ToDoData
                WHERE user_id = %s AND item = %s
                FOR UPDATE
                """,
                (user_id, item),
            )

            if cursor.fetchone() is None:
                connection.rollback()
                return False

            # Update the task.
            cursor.execute(
                """
                UPDATE ToDoData
                SET started = %s,
                    due = %s,
                    status = %s,
                    done = %s
                WHERE user_id = %s AND item = %s
                """,
                (
                    started,
                    due,
                    status,
                    done,
                    user_id,
                    item,
                ),
            )

            # Remove the task's old tag links.
            cursor.execute(
                """
                DELETE FROM TaskTags
                WHERE user_id = %s AND item = %s
                """,
                (user_id, item),
            )

            # Add and link the updated tags.
            for name in tag_names:
                cursor.execute(
                    """
                    INSERT INTO Tags (user_id, name)
                    VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE name = name
                    """,
                    (user_id, name),
                )

                cursor.execute(
                    """
                    INSERT INTO TaskTags (user_id, item, tag_id)
                    SELECT %s, %s, id
                    FROM Tags
                    WHERE user_id = %s AND name = %s
                    """,
                    (
                        user_id,
                        item,
                        user_id,
                        name,
                    ),
                )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def _delete_task(user_id: int, item: str) -> bool:
    """Delete one task that belongs to one user. Its tag links go with it.

    Returns False if that user has no task with that name.
    """
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM ToDoData WHERE user_id = %s AND item = %s",
                (user_id, item),
            )
            deleted = cursor.rowcount > 0

        connection.commit()
        return deleted

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def fetch_user_tags(user_id):
    """Fetch all tags belonging to a specific user."""
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT DISTINCT name
                FROM Tags
                WHERE user_id = %s
                ORDER BY name
                """,
                (user_id,)
            )

            rows = cursor.fetchall()

            return [row["name"] for row in rows]

    finally:
        connection.close()


# Issue #24: tasks finished more than 6 months ago are removed by the database itself.
# The stored procedure does the cleanup, and a MySQL event calls it once a day.
CLEANUP_PROCEDURE_SQL = """
CREATE PROCEDURE remove_old_finished_tasks()
BEGIN
    DECLARE cutoff DATETIME DEFAULT NOW() - INTERVAL 6 MONTH;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- Unlink the tags first; the tags themselves are kept.
    DELETE TaskTags
    FROM TaskTags
    JOIN ToDoData
      ON ToDoData.user_id = TaskTags.user_id
     AND ToDoData.item = TaskTags.item
    WHERE ToDoData.status = 'finished'
      AND ToDoData.done < cutoff;

    DELETE FROM ToDoData
    WHERE status = 'finished'
      AND done < cutoff;

    COMMIT;
END
"""

CLEANUP_EVENT_SQL = """
CREATE EVENT IF NOT EXISTS remove_old_finished_tasks_daily
ON SCHEDULE EVERY 1 DAY
STARTS CURRENT_TIMESTAMP
COMMENT 'Issue #24: remove tasks finished more than 6 months ago'
DO CALL remove_old_finished_tasks()
"""


def create_cleanup_event():
    """Create the daily cleanup for issue #24 in the current database.

    The procedure is dropped and created again, so a change to it takes effect.
    The event is only created if it does not exist yet, so its schedule is kept.
    """
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("DROP PROCEDURE IF EXISTS remove_old_finished_tasks")
            cursor.execute(CLEANUP_PROCEDURE_SQL)
            cursor.execute(CLEANUP_EVENT_SQL)

        connection.commit()

    finally:
        connection.close()
