
from datetime import datetime, timedelta, date
from typing import TypeAlias
from operator import itemgetter

import pymysql

from db import _insert_task, _fetch_all_tasks, _delete_task, fetch_user_tags
Task = tuple[str, str, datetime, datetime, datetime|None]

def parse_tags(raw: str | None) -> list[str]:
    """Turn 'work, home,  Work' into ['work', 'home'].

    Blank entries are dropped, and repeats are dropped ignoring letter case,
    so the same tag is never linked to one task twice.
    """
    seen = set()
    tags = []
    for part in (raw or "").split(","):
        name = part.strip()
        if name and name.lower() not in seen:
            seen.add(name.lower())
            tags.append(name)
    return tags

def add(user_id: int, item: str, started: date | None, due: date,
        status: str, tags: list[str]) -> None:
    """Add a task for one user, rejecting a name that user already has."""
    try:
        _insert_task(user_id, item, started, due, status, tags)
    except pymysql.err.IntegrityError as error:
        # MySQL error 1062 means a duplicate entry.
        if error.args[0] == 1062:
            raise ValueError(
                f"The task '{item}' already exists. "
                f"You can update it using update instead."
            ) from error

        # Re-raise other integrity errors unchanged.
        raise


def delete(user_id: int, item: str) -> None:
    """Delete one of a user's tasks, rejecting a name that user does not have."""
    if not _delete_task(user_id, item):
        raise ValueError(
            f"The task '{item}' does not exist. "
            f"You can create it using add instead."
        )


def fetch_all_tasks(user_id: int) -> list:
    return _fetch_all_tasks(user_id)


def upcoming(user_id: int) -> list[dict]:
    """Return unfinished tasks due in the upcoming week and overdue tasks."""

    tasks = fetch_all_tasks(user_id)

    today = datetime.now().date()
    end_of_week = today + timedelta(days=6)

    upcoming_tasks = []

    for task in tasks:

        # Ignore completed tasks and tasks without due dates.
        if (
            task["done"] is not None
            or task["status"] == "finished"
            or task["due"] is None
        ):
            continue

        due_date = task["due"].date()

        # Ignore tasks due after the upcoming week.
        if due_date > end_of_week:
            continue

        # Determine the task's state.
        if due_date < today:
            state = "Overdue"

        elif due_date == today:
            state = "Today"

        elif due_date == today + timedelta(days=1):
            state = "Tomorrow"

        else:
            state = "Upcoming"

        upcoming_tasks.append({
            "state": state,
            "item": task["item"],
            "status": task["status"],
            "tags": task["tags"] if task.get("tags") else "",
            "started": task["started"],
            "due": task["due"],
        })

    return sorted(
        upcoming_tasks,
        key=itemgetter("due", "item")
    )


def today_for_user(user_id: int) -> list[dict]:
    """Return unfinished tasks due today for the logged-in user."""
    current_day = datetime.now().date()

    return sorted(
        (
            task for task in fetch_all_tasks(user_id)
            if (
                task["due"] is not None
                and task["due"].date() == current_day
                and task["done"] is None
                and task["status"] != "finished"
            )
        ),
        key=itemgetter("due", "item"),
    )


def tomorrow_for_user(user_id: int) -> list[dict]:
    """Return unfinished tasks due tomorrow for the logged-in user (US14-A1)."""
    tomorrow_date = datetime.now().date() + timedelta(days=1)

    return sorted(
        (
            task for task in fetch_all_tasks(user_id)
            if (
                task["due"] is not None
                and task["due"].date() == tomorrow_date
                and task["done"] is None
                and task["status"] != "finished"
            )
        ),
        key=itemgetter("due", "item"),
    )


def all_tasks_for_user(user_id: int) -> list[dict]:
    """Return all of a user's tasks, finished ones included, for the All Tasks page.

    Sorted by due date (tasks without one last), then by name.
    """
    return sorted(
        fetch_all_tasks(user_id),
        key=lambda task: (task["due"] is None, task["due"] or datetime.max, task["item"]),
    )

def tags_of(tasks: list[dict], also: list[str] = ()) -> list[str]:
    """Return the distinct tag names on these tasks plus any in `also`, alphabetical, ignoring letter case."""
    found = {}
    names = [name for task in tasks for name in (task.get("tags") or "").split(",")]
    for name in list(names) + list(also):
        name = name.strip()
        if name:
            found.setdefault(name.casefold(), name)
    return [found[key] for key in sorted(found)]


def filter_tasks_by_tags(tasks: list[dict], selected: list[str]) -> list[dict]:
    """Keep the tasks that have at least one of the selected tags (letter case ignored).

    With no tags selected, every task is kept.
    """
    wanted = {name.strip().casefold() for name in selected if name.strip()}
    if not wanted:
        return list(tasks)
    return [
        task for task in tasks
        if wanted & {name.strip().casefold() for name in (task.get("tags") or "").split(",")}
    ]

def next_for_user(user_id: int) -> dict | None:
    """Return the user's unfinished task that should be done next, or None.

    Earliest due date first (so overdue tasks come first); tasks with no
    due date come last. Ties are broken by earliest start date (no start
    date last), then by name.
    """
    pending = [
        task for task in fetch_all_tasks(user_id)
        if task["done"] is None and task["status"] != "finished"
    ]
    if not pending:
        return None

    return min(
        pending,
        key=lambda task: (
            task["due"] is None,
            task["due"] or datetime.max,
            task["started"] is None,
            task["started"] or datetime.max,
            task["item"],
        ),
    )
