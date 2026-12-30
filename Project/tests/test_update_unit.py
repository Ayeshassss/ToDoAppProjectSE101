import sys
from pathlib import Path

FLASK_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(FLASK_DIR))

import app as flask_app

from datetime import date, datetime
from html.parser import HTMLParser
from unittest.mock import patch

import pytest

# ==========================================
# Test helpers and sample data
# ==========================================


from datetime import datetime
from unittest.mock import patch

import pytest
from flask_login import UserMixin

import app as flask_app


class MockUser(UserMixin):
    """Mock user for authenticated route tests."""

    def __init__(self, user_id=1):
        self.id = user_id

    def get_id(self):
        return str(self.id)


@pytest.fixture
def app():
    """Configure the Flask application for testing."""
    flask_app.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=True,
        WTF_CSRF_CHECK_DEFAULT=True,
        SESSION_COOKIE_SECURE=False,
    )

    yield flask_app.app


@pytest.fixture
def client(app):
    """Create an unauthenticated Flask test client."""
    return app.test_client()


@pytest.fixture
def test_user():
    """Create a mock logged-in user."""
    return MockUser(user_id=1)


@pytest.fixture
def logged_in_client(client, test_user, monkeypatch):
    """Create a test client authenticated as the mock user."""

    monkeypatch.setattr(
        flask_app.login_manager,
        "_user_callback",
        lambda user_id: (
            test_user if user_id == test_user.get_id() else None
        ),
    )

    with client.session_transaction() as session:
        session["_user_id"] = test_user.get_id()
        session["_fresh"] = True

    return client


@pytest.fixture
def sample_tasks():
    """Sample tasks belonging to the test user."""
    return [
        {
            "item": "Complete Lab 3",
            "started": datetime(2026, 11, 1),
            "due": datetime(2026, 11, 25),
            "done": None,
            "status": "in progress",
            "tags": "School, Important",
        },
        {
            "item": "Study Chemistry",
            "started": datetime(2026, 11, 2),
            "due": datetime(2026, 11, 28),
            "done": None,
            "status": "not started",
            "tags": "School",
        },
    ]


class CSRFTokenParser(HTMLParser):
    """Extract the CSRF token from a rendered form."""

    def __init__(self):
        super().__init__()
        self.token = None

    def handle_starttag(self, tag, attrs):
        if tag == "input":
            attributes = dict(attrs)

            if attributes.get("name") == "csrf_token":
                self.token = attributes.get("value")


def get_csrf_token(response):
    """Extract the CSRF token from an HTML response."""
    parser = CSRFTokenParser()
    parser.feed(response.get_data(as_text=True))

    assert parser.token is not None, (
        "CSRF token not found. Check that the form includes "
        "{{ update_task_form.hidden_tag() }}."
    )

    return parser.token


def get_update_form_token(client, url):
    """Load an update form and return its CSRF token."""
    response = client.get(url)

    assert response.status_code == 200

    return get_csrf_token(response)


def valid_update_data(csrf_token, **overrides):
    """Return valid update form data."""
    data = {
        "csrf_token": csrf_token,
        "task_update": "Complete Lab 3",
        "tags_update": "School, Important",
        "status_update": "in_progress",
        "start_update": "2026-11-01",
        "due_update": "2026-11-25",
        "finished_update": "",
        "submit": "Update Task!",
    }

    data.update(overrides)
    return data

@pytest.fixture
def mock_update_dependencies(sample_tasks):
    with (
        patch(
            "app.fetch_all_tasks",
            return_value=sample_tasks,
        ) as mock_fetch,
        patch(
            "app.get_user_tag_suggestions",
            return_value=["School", "Important", "Personal"],
        ) as mock_tags,
        patch(
            "app.save_task_for_user",
            return_value=True,
        ) as mock_save,
    ):
        yield {
            "fetch": mock_fetch,
            "tags": mock_tags,
            "save": mock_save,
        }

# ==========================================
# /manage-task GET route
# ==========================================

def test_u_upd_01_manage_tasks_displays_update_form(
    logged_in_client,
    mock_update_dependencies,
):
    """The manage page displays the Update Task form."""
    response = logged_in_client.get("/manage-tasks")

    assert response.status_code == 200
    assert b"task_update" in response.data
    assert b"tags_update" in response.data
    assert b"status_update" in response.data
    assert b"start_update" in response.data
    assert b"due_update" in response.data
    assert b"finished_update" in response.data


def test_u_upd_02_manage_tasks_displays_csrf_token(
    logged_in_client,
    mock_update_dependencies,
):
    """The Update Task form contains a CSRF token."""
    response = logged_in_client.get("/manage-tasks")

    assert response.status_code == 200
    assert get_csrf_token(response)


def test_u_upd_03_manage_tasks_passes_task_names_to_autocomplete(
    logged_in_client,
    mock_update_dependencies,
):
    """The manage page receives the user's available task names."""
    response = logged_in_client.get("/manage-tasks")

    assert response.status_code == 200
    assert b"Complete Lab 3" in response.data
    assert b"Study Chemistry" in response.data

    mock_update_dependencies["fetch"].assert_called()

# ==========================================
# /manage-tasks/<item> GET route
# ==========================================

def test_u_upd_04_edit_task_displays_existing_task(
    logged_in_client,
    mock_update_dependencies,
):
    """Opening a task-specific URL displays the update form."""
    response = logged_in_client.get(
        "/manage-tasks/Complete Lab 3"
    )

    assert response.status_code == 200
    assert b"Complete Lab 3" in response.data


def test_u_upd_05_edit_task_prefills_update_form(
    logged_in_client,
    mock_update_dependencies,
):
    """The update form is populated with the existing task values."""
    response = logged_in_client.get(
        "/manage-tasks/Complete Lab 3"
    )

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert 'value="Complete Lab 3"' in html
    assert 'value="2026-11-01"' in html
    assert 'value="2026-11-25"' in html
    assert 'value="in_progress"' in html


def test_u_upd_06_edit_task_displays_csrf_token(
    logged_in_client,
    mock_update_dependencies,
):
    """The task-specific update form contains a CSRF token."""
    response = logged_in_client.get(
        "/manage-tasks/Complete Lab 3"
    )

    assert response.status_code == 200
    assert get_csrf_token(response)


def test_u_upd_07_edit_task_rejects_nonexistent_task(logged_in_client):
    """A nonexistent task cannot be opened through its URL."""
    with (
        patch("app.fetch_all_tasks", return_value=[]),
        patch(
            "app.get_user_tag_suggestions",
            return_value=[],
        ),
    ):
        response = logged_in_client.get(
            "/manage-tasks/does-not-exist",
            follow_redirects=True,
        )

    assert response.status_code == 200
    assert b"Task not found." in response.data

# ==========================================
# /manage-tasks and /manage-tasks/<item> act identically.
# ==========================================

@pytest.mark.parametrize(
    "url",
    [
        "/manage-tasks",
        "/manage-tasks/Complete Lab 3",
    ],
)
def test_u_upd_08_update_task_successfully(
    logged_in_client,
    mock_update_dependencies,
    url,
):
    """A valid update succeeds from either update-form URL."""
    csrf_token = get_update_form_token(logged_in_client, url)

    with patch("app.save_task_for_user", return_value=True) as mock_save:
        response = logged_in_client.post(
            url,
            data=valid_update_data(csrf_token),
            follow_redirects=True,
        )

    assert response.status_code == 200
    assert b"Task updated successfully!" in response.data

    mock_save.assert_called_once_with(
        user_id=1,
        item="Complete Lab 3",
        started=date(2026, 11, 1),
        due=date(2026, 11, 25),
        status="in progress",
        done=None,
        tag_names=["School", "Important"],
    )


@pytest.mark.parametrize(
    "url",
    [
        "/manage-tasks",
        "/manage-tasks/Complete Lab 3",
    ],
)
def test_u_upd_09_update_task_saves_finished_date(
    logged_in_client,
    mock_update_dependencies,
    url,
):
    """A finished task is saved with its supplied finished date."""
    csrf_token = get_update_form_token(logged_in_client, url)

    with patch("app.save_task_for_user", return_value=True) as mock_save:
        response = logged_in_client.post(
            url,
            data=valid_update_data(
                csrf_token,
                status_update="finished",
                finished_update="2026-11-20",
            ),
            follow_redirects=True,
        )

    assert response.status_code == 200
    assert b"Task updated successfully!" in response.data

    mock_save.assert_called_once_with(
        user_id=1,
        item="Complete Lab 3",
        started=date(2026, 11, 1),
        due=date(2026, 11, 25),
        status="finished",
        done=datetime(2026, 11, 20),
        tag_names=["School", "Important"],
    )


def test_u_upd_10_update_task_allows_optional_start_date(
    logged_in_client,
    mock_update_dependencies,
):
    """A task can be updated without a start date."""
    url = "/manage-tasks"
    csrf_token = get_update_form_token(logged_in_client, url)

    with patch("app.save_task_for_user", return_value=True) as mock_save:
        response = logged_in_client.post(
            url,
            data=valid_update_data(
                csrf_token,
                start_update="",
            ),
            follow_redirects=True,
        )

    assert response.status_code == 200

    assert mock_save.call_args.kwargs["started"] is None

# ==========================================
# Form validation
# ==========================================

@pytest.mark.parametrize(
    "overrides, expected_error",
    [
        (
            {
                "due_update": "",
            },
            "Due date is required.",
        ),
        (
            {
                "due_update": "2026-10-30",
            },
            "The due date cannot be before the start date.",
        ),
        (
            {
                "status_update": "in_progress",
                "finished_update": "2026-11-20",
            },
            "Please change the task status to Finished",
        ),
        (
            {
                "tags_update": "ThisTagNameIsDefinitelyLongerThan25Characters",
            },
            "Each tag can be at most 25 characters.",
        ),
    ],
)
def test_u_upd_11_update_task_rejects_invalid_form_data(
    logged_in_client,
    mock_update_dependencies,
    overrides,
    expected_error,
):
    """Invalid update form data is rejected."""
    url = "/manage-tasks"
    csrf_token = get_update_form_token(logged_in_client, url)

    response = logged_in_client.post(
        url,
        data=valid_update_data(csrf_token, **overrides),
    )

    assert response.status_code == 200
    assert expected_error.encode() in response.data

    mock_update_dependencies["save"].assert_not_called()

def test_u_upd_12_update_task_allows_finished_status_without_finished_date(
    logged_in_client,
    mock_update_dependencies,
):
    """A finished task can omit its finished date; the database supplies it."""
    url = "/manage-tasks"
    csrf_token = get_update_form_token(logged_in_client, url)

    response = logged_in_client.post(
        url,
        data=valid_update_data(
            csrf_token,
            status_update="finished",
            finished_update="",
        ),
    )

    assert response.status_code == 302
    mock_update_dependencies["save"].assert_called_once()

def test_u_upd_13_edit_task_rejects_missing_due_date(
    logged_in_client,
    mock_update_dependencies,
):
    """A task cannot be updated without a due date."""
    url = "/manage-tasks/Complete Lab 3"
    csrf_token = get_update_form_token(logged_in_client, url)

    response = logged_in_client.post(
        url,
        data=valid_update_data(
            csrf_token,
            due_update="",
        ),
    )

    assert response.status_code == 200
    assert b"Due date is required." in response.data

    mock_update_dependencies["save"].assert_not_called()

# ==========================================
# Task-name validation and protection
# ==========================================

def test_u_upd_14_update_task_rejects_nonexistent_item_name(
    logged_in_client,
    mock_update_dependencies,
):
    """A manually entered task name must belong to the logged-in user."""
    url = "/manage-tasks"
    csrf_token = get_update_form_token(logged_in_client, url)

    response = logged_in_client.post(
        url,
        data=valid_update_data(
            csrf_token,
            task_update="Nonexistent Task",
        ),
    )

    assert response.status_code == 200

    # The form should display an error rather than updating another task.
    assert (
        b"Task not found" in response.data
        or b"could not be found" in response.data
    )

    mock_update_dependencies["save"].assert_not_called()


def test_u_upd_15_edit_task_prevents_item_name_from_being_changed(
    logged_in_client,
    mock_update_dependencies,
):
    """The item name cannot be changed from a task-specific edit URL."""
    url = "/manage-tasks/Complete Lab 3"
    csrf_token = get_update_form_token(logged_in_client, url)

    response = logged_in_client.post(
        url,
        data=valid_update_data(
            csrf_token,
            task_update="Study Chemistry",
        ),
    )

    assert response.status_code == 200
    assert b"Task name cannot be changed here." in response.data

    mock_update_dependencies["save"].assert_not_called()


def test_u_upd_16_edit_task_does_not_allow_access_to_another_users_task(
    logged_in_client,
):
    """A task not returned for the logged-in user cannot be accessed."""
    other_user_tasks = [
        {
            "item": "Another User's Task",
            "started": datetime(2026, 11, 1),
            "due": datetime(2026, 11, 25),
            "done": None,
            "status": "in progress",
            "tags": "",
        }
    ]

    with patch(
        "app.fetch_all_tasks",
        return_value=[],
    ):
        response = logged_in_client.get(
            "/manage-tasks/Another User's Task",
            follow_redirects=True,
        )

    assert response.status_code == 200
    assert b"Task not found." in response.data


# ==========================================
# Database update failures
# ==========================================

def test_u_upd_17_update_task_handles_database_update_failure(
    logged_in_client,
    mock_update_dependencies,
):
    """The route reports an error when the database update returns False."""
    url = "/manage-tasks"
    csrf_token = get_update_form_token(logged_in_client, url)

    with patch("app.save_task_for_user", return_value=False):
        response = logged_in_client.post(
            url,
            data=valid_update_data(csrf_token),
        )

    assert response.status_code == 200

    assert (
        b"could not be found or updated" in response.data
        or b"Task not found" in response.data
    )


def test_u_upd_18_update_task_handles_database_exception(
    logged_in_client,
    mock_update_dependencies,
):
    """The route handles a database exception without crashing."""
    from pymysql.err import MySQLError

    url = "/manage-tasks"
    csrf_token = get_update_form_token(logged_in_client, url)

    with patch(
        "app.save_task_for_user",
        side_effect=MySQLError("Database unavailable"),
    ):
        response = logged_in_client.post(
            url,
            data=valid_update_data(csrf_token),
        )

    assert response.status_code == 200
    assert b"database error" in response.data.lower()

# ==========================================
# CSRF security
# ==========================================

@pytest.mark.parametrize(
    "url",
    [
        "/manage-tasks",
        "/manage-tasks/Complete Lab 3",
    ],
)
def test_u_upd_19_update_task_rejects_missing_csrf_token(
    logged_in_client,
    mock_update_dependencies,
    url,
):
    """An update request without a CSRF token is rejected."""
    response = logged_in_client.post(
        url,
        data=valid_update_data(""),
    )

    assert response.status_code == 400
    mock_update_dependencies["save"].assert_not_called()


@pytest.mark.parametrize(
    "url",
    [
        "/manage-tasks",
        "/manage-tasks/Complete Lab 3",
    ],
)
def test_u_upd_20_update_task_rejects_invalid_csrf_token(
    logged_in_client,
    mock_update_dependencies,
    url,
):
    """An update request with an invalid CSRF token is rejected."""
    response = logged_in_client.post(
        url,
        data=valid_update_data("invalid-token"),
    )

    assert response.status_code == 400
    mock_update_dependencies["save"].assert_not_called()

# ==========================================
# Tag handling
# ==========================================

def test_u_upd_21_update_task_saves_multiple_tags(
    logged_in_client,
    mock_update_dependencies,
):
    """Multiple tags are parsed and saved with the updated task."""
    url = "/manage-tasks"
    csrf_token = get_update_form_token(logged_in_client, url)

    with patch("app.save_task_for_user", return_value=True) as mock_save:
        response = logged_in_client.post(
            url,
            data=valid_update_data(
                csrf_token,
                tags_update="School, Personal, Important",
            ),
            follow_redirects=True,
        )

    assert response.status_code == 200

    assert mock_save.call_args.kwargs["tag_names"] == [
        "School",
        "Personal",
        "Important",
    ]

# ==========================================
# Update form autocomplete (Update and Add)
# ==========================================

def test_u_upd_22_update_form_displays_available_tag_suggestions(
    logged_in_client,
    mock_update_dependencies,
):
    """The update form receives available tag suggestions."""
    response = logged_in_client.get("/manage-tasks")

    assert response.status_code == 200

    mock_update_dependencies["tags"].assert_called_with(1)

    assert b"available-tags-data" in response.data


def test_u_upd_23_update_form_displays_available_task_suggestions(
    logged_in_client,
    mock_update_dependencies,
):
    """The update form receives available task-name suggestions."""
    response = logged_in_client.get("/manage-tasks")

    assert response.status_code == 200

    assert b"available-task-items-data" in response.data
    assert b"Complete Lab 3" in response.data
    assert b"Study Chemistry" in response.data

def test_u_upd_24_add_form_displays_available_tag_suggestions(
    logged_in_client,
    mock_update_dependencies,
):
    """The Add Task form receives available tag suggestions."""
    response = logged_in_client.get("/manage-tasks")

    assert response.status_code == 200

    # Verify that the user's tags were retrieved.
    mock_update_dependencies["tags"].assert_called_with(1)

    # Verify that the tag suggestions data is included in the page.
    assert b"available-tags-data" in response.data

    # Verify that the available tags are present.
    assert b"School" in response.data
    assert b"Important" in response.data
    assert b"Personal" in response.data


# ==========================================
# Testing Cancel button
# ==========================================

def test_u_upd_25_edit_page_cancel_link_points_to_manage_tasks(
    logged_in_client,
    mock_update_dependencies,
):
    """The Cancel Update link returns to the manage-tasks page."""
    response = logged_in_client.get("/manage-tasks/Complete%20Lab%203")

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert 'href="/manage-tasks"' in html
    assert "Cancel Update" in html

def test_u_upd_26_cancel_update_destination_loads(
    logged_in_client,
    mock_update_dependencies,
):
    """The manage-tasks page loads successfully after cancelling."""
    response = logged_in_client.get("/manage-tasks")

    assert response.status_code == 200
