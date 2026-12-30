# Unit tests for filtering the All Tasks page by tags (UC12)
#
# No database is used: the functions that read tasks and tags are replaced with fakes.

import sys
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock

import pymysql
import pytest

# Add the src directory to Python's import path.
PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

import app as flask_app
import todo


# --------------------------------------------------
# Fixtures and helper functions
# --------------------------------------------------

@pytest.fixture(autouse=True)
def configure_testing():
    flask_app.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=False,
    )


@pytest.fixture
def client():
    with flask_app.app.test_client() as client:
        yield client


def make_task(item, tags="", status="not started"):
    return {"item": item, "tags": tags, "started": None,
            "due": datetime(2026, 12, 1), "done": None, "status": status}


TASKS = [
    make_task("Essay", "school,writing"),
    make_task("Gym", "health"),
    make_task("Laundry", ""),
    make_task("Taxes", "Money,school"),
]


def log_in(client, monkeypatch, tasks=TASKS, extra_tags=()):
    """Pretend a user is logged in, and fake the tasks and tags the page reads."""
    connection = MagicMock()
    connection.cursor.return_value.fetchone.return_value = {
        "id": 1, "username": "testuser", "password_hash": "hash",
    }
    monkeypatch.setattr(flask_app, "get_connection", lambda: connection)
    monkeypatch.setattr(flask_app, "all_tasks_for_user", MagicMock(return_value=list(tasks)))
    monkeypatch.setattr(flask_app, "get_user_tag_suggestions", MagicMock(return_value=list(extra_tags)))

    with client.session_transaction() as session:
        session["_user_id"] = "1"
        session["_fresh"] = True


def page(client, query=""):
    return client.get("/tasks" + query).data.decode()


def shown_tasks(html):
    """Which of the task names appear as table rows."""
    return [t["item"] for t in TASKS if f"<td>{t['item']}</td>" in html]


# --------------------------------------------------
# todo.tags_of and todo.filter_tasks_by_tags
# --------------------------------------------------

def test_u_flt_01_tags_of_lists_each_tag_once_alphabetically_ignoring_case():
    tasks = [make_task("a", "work,Home"), make_task("b", "home,zoo"), make_task("c", None), make_task("d", "")]

    assert todo.tags_of(tasks) == ["Home", "work", "zoo"]


def test_u_flt_02_tags_of_includes_extra_tags_nobody_uses():
    assert todo.tags_of([make_task("a", "work")], ["Errands", "WORK"]) == ["Errands", "work"]


def test_u_flt_03_filter_keeps_tasks_with_at_least_one_selected_tag():
    result = todo.filter_tasks_by_tags(TASKS, ["health", "writing"])

    assert [t["item"] for t in result] == ["Essay", "Gym"]


def test_u_flt_04_filter_with_no_tags_keeps_every_task():
    assert todo.filter_tasks_by_tags(TASKS, []) == TASKS
    assert todo.filter_tasks_by_tags(TASKS, ["", "  "]) == TASKS


def test_u_flt_05_filter_ignores_letter_case_in_both_places():
    result = todo.filter_tasks_by_tags(TASKS, ["MONEY"])

    assert [t["item"] for t in result] == ["Taxes"]


def test_u_flt_06_filter_returns_nothing_when_no_task_has_the_tag():
    assert todo.filter_tasks_by_tags(TASKS, ["nope"]) == []


def test_u_flt_07_filter_matches_whole_tags_not_pieces_of_them():
    assert todo.filter_tasks_by_tags([make_task("a", "schoolwork")], ["school"]) == []


def test_u_flt_08_filter_does_not_change_the_list_it_is_given():
    original = list(TASKS)

    todo.filter_tasks_by_tags(TASKS, ["health"])

    assert TASKS == original


# --------------------------------------------------
# The All Tasks page
# --------------------------------------------------

def test_u_flt_09_page_shows_every_task_and_every_tag_when_nothing_is_selected(client, monkeypatch):
    log_in(client, monkeypatch)

    html = page(client)

    assert shown_tasks(html) == ["Essay", "Gym", "Laundry", "Taxes"]
    for tag in ("health", "Money", "school", "writing"):
        assert f'class="tag-search-row" role="option" data-name="{tag}"' in html
    assert 'type="hidden" name="tag"' not in html
    assert "Clear filter" not in html


def test_u_flt_10_page_shows_only_tasks_with_the_selected_tag(client, monkeypatch):
    log_in(client, monkeypatch)

    html = page(client, "?tag=school")

    assert shown_tasks(html) == ["Essay", "Taxes"]


def test_u_flt_11_page_shows_tasks_with_any_of_several_selected_tags(client, monkeypatch):
    log_in(client, monkeypatch)

    html = page(client, "?tag=health&tag=writing")

    assert shown_tasks(html) == ["Essay", "Gym"]


def test_u_flt_12_page_shows_the_selected_tags_as_chips_and_offers_to_clear(client, monkeypatch):
    log_in(client, monkeypatch)

    html = page(client, "?tag=health&tag=school")

    assert '<input type="hidden" name="tag" value="health">' in html
    assert '<input type="hidden" name="tag" value="school">' in html
    assert 'name="tag" value="writing"' not in html
    assert "Clear filter" in html


def test_u_flt_13_page_ignores_a_selected_tag_the_user_does_not_have(client, monkeypatch):
    log_in(client, monkeypatch)

    html = page(client, "?tag=removed-tag")

    assert shown_tasks(html) == ["Essay", "Gym", "Laundry", "Taxes"]
    assert "removed-tag" not in html
    assert 'type="hidden" name="tag"' not in html


def test_u_flt_14_page_ignores_only_the_unknown_tag_when_others_are_valid(client, monkeypatch):
    log_in(client, monkeypatch)

    html = page(client, "?tag=health&tag=removed-tag")

    assert shown_tasks(html) == ["Gym"]


def test_u_flt_15_page_says_nothing_matches_when_a_tag_is_on_no_task(client, monkeypatch):
    log_in(client, monkeypatch, extra_tags=["Errands"])

    html = page(client, "?tag=Errands")

    assert shown_tasks(html) == []
    assert "No tasks match the selected tags." in html
    assert "You have no tasks yet." not in html


def test_u_flt_16_page_offers_a_tag_that_no_task_uses_any_more(client, monkeypatch):
    log_in(client, monkeypatch, extra_tags=[{"name": "Errands"}])

    assert 'data-name="Errands"' in page(client)


def test_u_flt_17_page_for_a_user_without_tasks_shows_the_empty_message_and_no_filter(client, monkeypatch):
    log_in(client, monkeypatch, tasks=[])

    html = page(client)

    assert "You have no tasks yet." in html
    assert "Filter by tags" not in html


def test_u_flt_18_page_with_tasks_but_no_tags_has_no_filter_box(client, monkeypatch):
    log_in(client, monkeypatch, tasks=[make_task("Laundry", "")])

    html = page(client)

    assert "Filter by tags" not in html
    assert shown_tasks(html) == [] or "<td>Laundry</td>" in html


def test_u_flt_19_page_shows_tag_names_as_text_not_markup(client, monkeypatch):
    log_in(client, monkeypatch, tasks=[make_task("Evil", "<script>x()</script>")])

    html = page(client)

    assert "<script>x()</script>" not in html
    assert 'data-name="&lt;script&gt;x()' in html


def test_u_flt_20_page_shows_an_error_and_no_filter_when_the_database_fails(client, monkeypatch):
    log_in(client, monkeypatch)
    flask_app.all_tasks_for_user.side_effect = pymysql.err.OperationalError("down")

    response = client.get("/tasks?tag=school")

    html = response.data.decode()
    assert response.status_code == 200
    assert "database error" in html
    assert shown_tasks(html) == []
    assert "You have no tasks yet." not in html
    assert "Filter by tags" not in html


def test_u_flt_21_page_redirects_to_login_when_logged_out(client):
    response = client.get("/tasks?tag=school")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_u_flt_22_page_has_a_tag_search_box_with_a_hidden_list_of_tags(client, monkeypatch):
    log_in(client, monkeypatch)

    html = page(client)

    assert 'placeholder="Search for a tag..."' in html
    assert 'id="tag-search-list"' in html and "No matching tags" in html
    assert 'type="checkbox"' not in html