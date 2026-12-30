
"""Integration tests for Issue #24: MySQL Event Scheduler cleanup.

These tests use a real MySQL test database.
They must never run against the production database.
"""

import time
import pytest
import uuid
import sys
from pathlib import Path

# Add the src directory to Python's import path.
PROJECT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


from db import get_connection, create_cleanup_event

test_username = f"cleanup_test_{uuid.uuid4().hex[:12]}"

# The test database must be isolated because the scheduled procedure
# deletes all finished tasks older than six months.
@pytest.fixture(scope="module", autouse=True)
def require_test_database():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE() AS db_name")
            db_name = cursor.fetchone()["db_name"]

        assert db_name and "test" in db_name.lower(), (
            "Cleanup event integration tests require a test database."
        )
    finally:
        connection.close()


@pytest.fixture
def cleanup_test_data():
    """Create tasks and a tag for testing the cleanup procedure."""
    connection = get_connection()
    user_id = None
    suffix = uuid.uuid4().hex[:12]

    try:
        with connection.cursor() as cursor:
            # Create a dedicated test user.
            cursor.execute(
                """
                INSERT INTO Users (username, password_hash)
                VALUES (%s, %s)
                """,
                (f"cleanup_test_{suffix}", "test-hash")
            )
            user_id = cursor.lastrowid

            old_finished = f"Old finished {suffix}"
            recent_finished = f"Recent finished {suffix}"
            old_unfinished = f"Old unfinished {suffix}"

            # Finished more than six months ago.
            cursor.execute(
                """
                INSERT INTO ToDoData (user_id, item, due, done, status)
                VALUES (%s, %s, NOW() + INTERVAL 1 DAY,
                        NOW() - INTERVAL 7 MONTH, 'finished')
                """,
                (user_id, old_finished)
            )

            # Finished within the last six months.
            cursor.execute(
                """
                INSERT INTO ToDoData (user_id, item, due, done, status)
                VALUES (%s, %s, NOW() + INTERVAL 1 DAY,
                        NOW() - INTERVAL 5 MONTH, 'finished')
                """,
                (user_id, recent_finished)
            )

            # Unfinished, but older than six months.
            cursor.execute(
                """
                INSERT INTO ToDoData (user_id, item, due, done, status)
                VALUES (%s, %s, NOW() + INTERVAL 1 DAY,
                        NULL, 'in progress')
                """,
                (user_id, old_unfinished)
            )

            # Create a tag associated with the old finished task.
            cursor.execute(
                """
                INSERT INTO Tags (user_id, name)
                VALUES (%s, %s)
                """,
                (user_id, f"cleanup_tag_{suffix}")
            )
            tag_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO TaskTags (user_id, item, tag_id)
                VALUES (%s, %s, %s)
                """,
                (user_id, old_finished, tag_id)
            )

        connection.commit()

        yield {
            "user_id": user_id,
            "old_finished": old_finished,
            "recent_finished": recent_finished,
            "old_unfinished": old_unfinished,
            "tag_id": tag_id,
        }

    finally:
        # The procedure commits its own transaction, so explicitly
        # remove test data rather than relying on transaction rollback.
        if user_id is not None:
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM TaskTags WHERE user_id = %s",
                    (user_id,)
                )
                cursor.execute(
                    "DELETE FROM ToDoData WHERE user_id = %s",
                    (user_id,)
                )
                cursor.execute(
                    "DELETE FROM Tags WHERE user_id = %s",
                    (user_id,)
                )
                cursor.execute(
                    "DELETE FROM Users WHERE id = %s",
                    (user_id,)
                )

            connection.commit()

        connection.close()


def execute_cleanup_procedure():
    """Execute the real MySQL cleanup stored procedure."""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("CALL remove_old_finished_tasks()")
    finally:
        connection.close()


def count_records(query, parameters):
    """Return the number of records matching a query."""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)
            return cursor.fetchone()["total"]
    finally:
        connection.close()

def get_event(connection, event_name):
    """Return the metadata for an event, or None if it doesn't exist."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT EVENT_NAME,
                   STATUS,
                   EVENT_TYPE,
                   INTERVAL_VALUE,
                   INTERVAL_FIELD,
                   STARTS,
                   LAST_EXECUTED,
                   EVENT_DEFINITION
            FROM information_schema.EVENTS
            WHERE EVENT_SCHEMA = DATABASE()
              AND EVENT_NAME = %s
            """,
            (event_name,)
        )

        return cursor.fetchone()


@pytest.mark.smoke
def test_t_cleanup_01_procedure_is_created():
    """The setup function creates the cleanup stored procedure."""
    create_cleanup_event()

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ROUTINE_NAME, ROUTINE_TYPE
                FROM information_schema.ROUTINES
                WHERE ROUTINE_SCHEMA = DATABASE()
                  AND ROUTINE_NAME = 'remove_old_finished_tasks'
                """
            )

            procedure = cursor.fetchone()

        assert procedure is not None
        assert procedure["ROUTINE_TYPE"] == "PROCEDURE"

    finally:
        connection.close()


@pytest.mark.smoke
def test_t_cleanup_02_event_is_created_and_enabled():
    """The daily cleanup event exists and is enabled."""
    create_cleanup_event()

    connection = get_connection()

    try:
        event = get_event(
            connection,
            "remove_old_finished_tasks_daily"
        )

        assert event is not None
        assert event["STATUS"] == "ENABLED"

    finally:
        connection.close()


def test_t_cleanup_03_event_runs_every_24_hours():
    """The event is configured to run once every day."""
    create_cleanup_event()

    connection = get_connection()

    try:
        event = get_event(
            connection,
            "remove_old_finished_tasks_daily"
        )

        assert event is not None
        assert event["EVENT_TYPE"] == "RECURRING"
        assert int(event["INTERVAL_VALUE"]) == 1
        assert event["INTERVAL_FIELD"] == "DAY"

    finally:
        connection.close()


@pytest.mark.smoke
def test_t_cleanup_04_event_scheduler_is_enabled():
    """MySQL's global Event Scheduler is enabled."""
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT @@GLOBAL.event_scheduler AS scheduler"
            )

            result = cursor.fetchone()

        assert result["scheduler"] == "ON"

    finally:
        connection.close()


def test_t_cleanup_05_creating_event_twice_does_not_reset_schedule():
    """Repeated setup preserves the existing event schedule."""
    create_cleanup_event()

    connection = get_connection()

    try:
        original = get_event(
            connection,
            "remove_old_finished_tasks_daily"
        )

        assert original is not None

        original_start = original["STARTS"]
        original_interval = original["INTERVAL_VALUE"]
        original_field = original["INTERVAL_FIELD"]

        # Run setup again.
        create_cleanup_event()

        updated = get_event(
            connection,
            "remove_old_finished_tasks_daily"
        )

        assert updated is not None
        assert updated["STARTS"] == original_start
        assert updated["INTERVAL_VALUE"] == original_interval
        assert updated["INTERVAL_FIELD"] == original_field

    finally:
        connection.close()


def test_t_cleanup_06_event_automatically_executes_procedure():
    """A temporary scheduled event automatically invokes the cleanup."""

    create_cleanup_event()

    connection = get_connection()

    test_user_id = None
    test_event_name = "test_cleanup_event_once_per_second"

    try:
        # Create a dedicated test user.
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Users (username, password_hash)
                VALUES (%s, %s)
                """,
                (test_username, "test-hash")
            )

            test_user_id = cursor.lastrowid

            # Create a finished task from seven months ago.
            cursor.execute(
                """
                INSERT INTO ToDoData
                    (user_id, item, due, done, status)
                VALUES
                    (
                        %s,
                        %s,
                        NOW() + INTERVAL 1 DAY,
                        NOW() - INTERVAL 7 MONTH,
                        'finished'
                    )
                """,
                (test_user_id, "Expired scheduler test task")
            )

        connection.commit()

        # Remove any leftover temporary event from an earlier failed run.
        with connection.cursor() as cursor:
            cursor.execute(
                f"DROP EVENT IF EXISTS {test_event_name}"
            )

        connection.commit()

        # Create a temporary event that runs every second.
        with connection.cursor() as cursor:
            cursor.execute(
                f"""
                CREATE EVENT {test_event_name}
                ON SCHEDULE EVERY 1 SECOND
                STARTS CURRENT_TIMESTAMP + INTERVAL 2 SECOND
                DO CALL remove_old_finished_tasks()
                """
            )

        connection.commit()

        # Poll MySQL until the scheduled event deletes the task.
        # A new connection is used for each check.
        deadline = time.monotonic() + 20
        remaining = 1

        while time.monotonic() < deadline:
            check_connection = get_connection()

            try:
                with check_connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT COUNT(*) AS total
                        FROM ToDoData
                        WHERE user_id = %s
                          AND item = %s
                        """,
                        (
                            test_user_id,
                            "Expired scheduler test task"
                        )
                    )

                    remaining = cursor.fetchone()["total"]

            finally:
                check_connection.close()

            if remaining == 0:
                break

            time.sleep(0.25)

        assert remaining == 0, (
            "MySQL Event Scheduler did not automatically execute "
            "the cleanup procedure within 20 seconds."
        )

    finally:
        # Remove the temporary event.
        with connection.cursor() as cursor:
            cursor.execute(
                f"DROP EVENT IF EXISTS {test_event_name}"
            )

            # Remove any remaining test task and its relationships.
            if test_user_id is not None:
                cursor.execute(
                    "DELETE FROM TaskTags WHERE user_id = %s",
                    (test_user_id,)
                )

                cursor.execute(
                    "DELETE FROM ToDoData WHERE user_id = %s",
                    (test_user_id,)
                )

                cursor.execute(
                    "DELETE FROM Users WHERE id = %s",
                    (test_user_id,)
                )

        connection.commit()
        connection.close()

def test_t_cleanup_07_event_calls_correct_procedure():
    """The daily event invokes remove_old_finished_tasks()."""
    create_cleanup_event()

    connection = get_connection()

    try:
        event = get_event(
            connection,
            "remove_old_finished_tasks_daily"
        )

        assert event is not None
        assert "remove_old_finished_tasks()" in event[
            "EVENT_DEFINITION"
        ]

    finally:
        connection.close()

@pytest.mark.smoke
def test_t_cleanup_08_retains_tasks_finished_within_six_months(
    cleanup_test_data
):
    """Tasks finished within the last six months must not be deleted."""
    data = cleanup_test_data

    execute_cleanup_procedure()

    remaining = count_records(
        """
        SELECT COUNT(*) AS total
        FROM ToDoData
        WHERE user_id = %s AND item = %s
        """,
        (data["user_id"], data["recent_finished"])
    )

    assert remaining == 1

@pytest.mark.smoke
def test_t_cleanup_09_retains_old_unfinished_tasks(
    cleanup_test_data
):
    """Old unfinished tasks must not be deleted."""
    data = cleanup_test_data

    execute_cleanup_procedure()

    remaining = count_records(
        """
        SELECT COUNT(*) AS total
        FROM ToDoData
        WHERE user_id = %s AND item = %s
        """,
        (data["user_id"], data["old_unfinished"])
    )

    assert remaining == 1

@pytest.mark.smoke
def test_t_cleanup_10_retains_tags_after_deleting_old_tasks(
    cleanup_test_data
):
    """Deleting an old finished task must not delete its tag record."""
    data = cleanup_test_data
    user_id = data["user_id"]
    old_finished = data["old_finished"]
    tag_id = data["tag_id"]

    execute_cleanup_procedure()

    # The expired task must have been deleted.
    task_count = count_records(
        """
        SELECT COUNT(*) AS total
        FROM ToDoData
        WHERE user_id = %s AND item = %s
        """,
        (user_id, old_finished)
    )

    # Its TaskTags relationship must also have been deleted.
    relationship_count = count_records(
        """
        SELECT COUNT(*) AS total
        FROM TaskTags
        WHERE user_id = %s AND item = %s AND tag_id = %s
        """,
        (user_id, old_finished, tag_id)
    )

    # The tag record itself must still exist.
    tag_count = count_records(
        """
        SELECT COUNT(*) AS total
        FROM Tags
        WHERE user_id = %s AND id = %s
        """,
        (user_id, tag_id)
    )

    assert task_count == 0
    assert relationship_count == 0
    assert tag_count == 1
