import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from werkzeug.datastructures import MultiDict
from werkzeug.security import generate_password_hash, check_password_hash


# Add the src directory to Python's import path.
PROJECT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import app as flask_app


# --------------------------------------------------
# Fixtures and helper functions
# --------------------------------------------------

@pytest.fixture(autouse=True)
def configure_testing():
    # Save the original configuration.
    original_config = flask_app.app.config.copy()

    flask_app.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=False
    )

    yield

    # Restore the original configuration.
    flask_app.app.config.clear()
    flask_app.app.config.update(original_config)


@pytest.fixture
def client():
    with flask_app.app.test_client() as test_client:
        yield test_client

def mock_connection(fetchone_results=None):
    """Create a mock database connection and cursor."""

    connection = MagicMock()
    cursor = MagicMock()

    # Support both cursor() and with connection.cursor().
    connection.cursor.return_value = cursor
    cursor.__enter__.return_value = cursor
    cursor.__exit__.return_value = None

    if fetchone_results is not None:
        cursor.fetchone.side_effect = fetchone_results

    return connection


def valid_signup_data(**overrides):
    data = {
        "username": "testuser",
        "user_pw": "Password!123",
        "confirm_user_pw": "Password!123"
    }
    data.update(overrides)
    return data


def valid_login_data(**overrides):
    data = {
        "username": "testuser",
        "user_pw": "Password!123"
    }
    data.update(overrides)
    return data


# --------------------------------------------------
# DatabaseUser tests
# --------------------------------------------------

def test_u_auth_01_database_user_initialization():
    user = flask_app.DatabaseUser(
        id=1,
        username="testuser",
        password_hash="hashed_password"
    )

    assert user.id == 1
    assert user.username == "testuser"
    assert user.password_hash == "hashed_password"


def test_u_auth_02_database_user_is_authenticated():
    user = flask_app.DatabaseUser(
        id=1,
        username="testuser",
        password_hash="hashed_password"
    )

    assert user.is_authenticated is True
    assert user.is_active is True
    assert user.is_anonymous is False
    assert user.get_id() == "1"


# --------------------------------------------------
# Signup form tests
# --------------------------------------------------

def test_u_auth_03_signup_form_accepts_valid_data():
    with flask_app.app.test_request_context("/signup", method="POST"):
        form = flask_app.userSignUp(
            formdata=MultiDict(valid_signup_data())
        )

        assert form.validate() is True


def test_u_auth_04_signup_form_rejects_empty_username():
    with flask_app.app.test_request_context("/signup", method="POST"):
        form = flask_app.userSignUp(
            formdata=MultiDict(valid_signup_data(username=""))
        )

        assert form.validate() is False
        assert "username" in form.errors


def test_u_auth_05_signup_form_rejects_username_over_50_characters():
    with flask_app.app.test_request_context("/signup", method="POST"):
        form = flask_app.userSignUp(
            formdata=MultiDict(
                valid_signup_data(username="a" * 51)
            )
        )

        assert form.validate() is False
        assert "username" in form.errors


def test_u_auth_06_signup_form_accepts_username_of_exactly_50_characters():
    with flask_app.app.test_request_context("/signup", method="POST"):
        form = flask_app.userSignUp(
            formdata=MultiDict(
                valid_signup_data(username="a" * 50)
            )
        )

        assert form.validate() is True


def test_u_auth_07_signup_form_rejects_short_password():
    with flask_app.app.test_request_context("/signup", method="POST"):
        form = flask_app.userSignUp(
            formdata=MultiDict(
                valid_signup_data(
                    user_pw="Ab!123",
                    confirm_user_pw="Ab!123"
                )
            )
        )

        assert form.validate() is False
        assert "user_pw" in form.errors


def test_u_auth_08_signup_form_rejects_password_without_letter():
    with flask_app.app.test_request_context("/signup", method="POST"):
        password = "12345678!"

        form = flask_app.userSignUp(
            formdata=MultiDict(
                valid_signup_data(
                    user_pw=password,
                    confirm_user_pw=password
                )
            )
        )

        assert form.validate() is False
        assert "user_pw" in form.errors


def test_u_auth_09_signup_form_rejects_password_without_number():
    with flask_app.app.test_request_context("/signup", method="POST"):
        password = "Password!"

        form = flask_app.userSignUp(
            formdata=MultiDict(
                valid_signup_data(
                    user_pw=password,
                    confirm_user_pw=password
                )
            )
        )

        assert form.validate() is False
        assert "user_pw" in form.errors


def test_u_auth_10_signup_form_rejects_password_without_special_character():
    with flask_app.app.test_request_context("/signup", method="POST"):
        password = "Password123"

        form = flask_app.userSignUp(
            formdata=MultiDict(
                valid_signup_data(
                    user_pw=password,
                    confirm_user_pw=password
                )
            )
        )

        assert form.validate() is False
        assert "user_pw" in form.errors


def test_u_auth_11_signup_form_rejects_mismatched_passwords():
    with flask_app.app.test_request_context("/signup", method="POST"):
        form = flask_app.userSignUp(
            formdata=MultiDict(
                valid_signup_data(
                    confirm_user_pw="Different!123"
                )
            )
        )

        assert form.validate() is False
        assert "confirm_user_pw" in form.errors


def test_u_auth_12_signup_form_rejects_empty_password_confirmation():
    with flask_app.app.test_request_context("/signup", method="POST"):
        form = flask_app.userSignUp(
            formdata=MultiDict(
                valid_signup_data(confirm_user_pw="")
            )
        )

        assert form.validate() is False
        assert "confirm_user_pw" in form.errors


# --------------------------------------------------
# Login form tests
# --------------------------------------------------

def test_u_auth_13_login_form_accepts_valid_data():
    with flask_app.app.test_request_context("/login", method="POST"):
        form = flask_app.userLogIn(
            formdata=MultiDict(valid_login_data())
        )

        assert form.validate() is True


def test_u_auth_14_login_form_rejects_empty_username():
    with flask_app.app.test_request_context("/login", method="POST"):
        form = flask_app.userLogIn(
            formdata=MultiDict(valid_login_data(username=""))
        )

        assert form.validate() is False
        assert "username" in form.errors


def test_u_auth_15_login_form_rejects_empty_password():
    with flask_app.app.test_request_context("/login", method="POST"):
        form = flask_app.userLogIn(
            formdata=MultiDict(valid_login_data(user_pw=""))
        )

        assert form.validate() is False
        assert "user_pw" in form.errors


# --------------------------------------------------
# load_user tests
# --------------------------------------------------

def test_u_auth_16_load_user_returns_database_user(monkeypatch):
    connection = mock_connection([
        {
            "id": 1,
            "username": "testuser",
            "password_hash": "hashed_password"
        }
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    user = flask_app.load_user("1")

    assert isinstance(user, flask_app.DatabaseUser)
    assert user.id == 1
    assert user.username == "testuser"
    assert user.password_hash == "hashed_password"

    connection.cursor.return_value.execute.assert_called_once_with(
        "SELECT id, username, password_hash FROM Users WHERE id = %s",
        ("1",)
    )

    connection.cursor.return_value.close.assert_called_once()
    connection.close.assert_called_once()


def test_u_auth_17_load_user_returns_none_when_user_does_not_exist(monkeypatch):
    connection = mock_connection([None])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    user = flask_app.load_user("999")

    assert user is None
    connection.close.assert_called_once()


# --------------------------------------------------
# Signup route tests
# --------------------------------------------------

def test_u_auth_18_signup_route_creates_user_and_logs_them_in(
    client, monkeypatch
):
    connection = mock_connection([
        None,
        {
            "id": 1,
            "username": "testuser",
            "password_hash": "temporary_hash"
        }
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/signup?next=/dashboard",
        data=valid_signup_data()
    )

    assert response.status_code == 302
    assert response.location == "/dashboard"

    # Verify that the database insertion occurred.
    cursor = connection.cursor.return_value

    insert_call = cursor.execute.call_args_list[1]
    sql, parameters = insert_call.args

    assert "INSERT INTO Users" in sql
    assert parameters[0] == "testuser"

    # Password should be hashed rather than stored as plaintext.
    assert parameters[1] != "Password!123"
    assert check_password_hash(parameters[1], "Password!123")

    connection.commit.assert_called_once()
    connection.close.assert_called_once()

    # Verify that the user was logged in.
    with client.session_transaction() as session:
        assert session["_user_id"] == "1"


def test_u_auth_19_signup_route_rejects_existing_username(
    client, monkeypatch
):
    connection = mock_connection([
        {"username": "testuser"}
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/signup",
        data=valid_signup_data()
    )

    assert response.status_code == 302

    cursor = connection.cursor.return_value

    # Only the SELECT query should have executed.
    assert cursor.execute.call_count == 1

    cursor.close.assert_called_once()
    connection.close.assert_called_once()
    connection.commit.assert_not_called()


def test_u_auth_20_signup_route_handles_connection_failure(
    client, monkeypatch
):
    def raise_connection_error():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        flask_app, "get_connection", raise_connection_error
    )

    response = client.post(
        "/signup",
        data=valid_signup_data()
    )

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert any(
            "Database is temporarily unavailable" in message
            for category, message in session["_flashes"]
        )


def test_u_auth_21_signup_route_handles_query_failure(
    client, monkeypatch
):
    connection = mock_connection()
    cursor = connection.cursor.return_value

    cursor.execute.side_effect = Exception("Query failed")

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/signup",
        data=valid_signup_data()
    )

    assert response.status_code == 302
    connection.close.assert_called_once()

    with client.session_transaction() as session:
        assert any(
            "Database error encountered" in message
            for category, message in session["_flashes"]
        )


def test_u_auth_22_signup_route_does_not_connect_for_invalid_form(
    client, monkeypatch
):
    get_connection = MagicMock()

    monkeypatch.setattr(
        flask_app, "get_connection", get_connection
    )

    response = client.post(
        "/signup",
        data=valid_signup_data(user_pw="weak")
    )

    assert response.status_code == 200
    get_connection.assert_not_called()


def test_u_auth_23_signup_route_handles_missing_user_after_insert(
    client, monkeypatch
):
    connection = mock_connection([None, None])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/signup",
        data=valid_signup_data()
    )

    assert response.status_code == 200
    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_u_auth_24_signup_route_rejects_external_next_url(
    client, monkeypatch
):
    connection = mock_connection([
        None,
        {
            "id": 1,
            "username": "testuser",
            "password_hash": "temporary_hash"
        }
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/signup?next=https://evil.example",
        data=valid_signup_data()
    )

    assert response.status_code == 302
    with flask_app.app.test_request_context():
        expected = flask_app.url_for("dashboard_page")

    assert response.location == expected

    with client.session_transaction() as session:
        assert session["_user_id"] == "1"


# --------------------------------------------------
# Login route tests
# --------------------------------------------------

def test_u_auth_25_login_route_accepts_correct_credentials(
    client, monkeypatch
):
    password_hash = generate_password_hash("Password!123")

    connection = mock_connection([
        {
            "id": 1,
            "username": "testuser",
            "password_hash": password_hash
        }
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/login?next=/dashboard",
        data=valid_login_data()
    )

    assert response.status_code == 302
    assert response.location == "/dashboard"

    with client.session_transaction() as session:
        assert session["_user_id"] == "1"

    connection.close.assert_called_once()


def test_u_auth_26_login_route_rejects_incorrect_password(
    client, monkeypatch
):
    password_hash = generate_password_hash("Correct!123")

    connection = mock_connection([
        {
            "id": 1,
            "username": "testuser",
            "password_hash": password_hash
        }
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/login",
        data=valid_login_data(user_pw="Wrong!123")
    )

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert "_user_id" not in session


def test_u_auth_27_login_route_rejects_nonexistent_username(
    client, monkeypatch
):
    connection = mock_connection([None])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/login",
        data=valid_login_data()
    )

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert "_user_id" not in session


def test_u_auth_28_login_route_handles_connection_failure(
    client, monkeypatch
):
    def raise_connection_error():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        flask_app, "get_connection", raise_connection_error
    )

    response = client.post(
        "/login",
        data=valid_login_data()
    )

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert any(
            "Database is temporarily unavailable" in message
            for category, message in session["_flashes"]
        )


def test_u_auth_29_login_route_handles_query_failure(
    client, monkeypatch
):
    connection = mock_connection()
    cursor = connection.cursor.return_value

    cursor.execute.side_effect = Exception("Query failed")

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/login",
        data=valid_login_data()
    )

    assert response.status_code == 302
    connection.close.assert_called_once()

    with client.session_transaction() as session:
        assert any(
            "Database error encountered" in message
            for category, message in session["_flashes"]
        )


def test_u_auth_30_login_route_does_not_connect_for_invalid_form(
    client, monkeypatch
):
    get_connection = MagicMock()

    monkeypatch.setattr(
        flask_app, "get_connection", get_connection
    )

    response = client.post(
        "/login",
        data=valid_login_data(username="")
    )

    assert response.status_code == 200
    get_connection.assert_not_called()


def test_u_auth_31_login_route_rejects_external_next_url(
    client, monkeypatch
):
    password_hash = generate_password_hash("Password!123")

    connection = mock_connection([
        {
            "id": 1,
            "username": "testuser",
            "password_hash": password_hash
        }
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    response = client.post(
        "/login?next=https://evil.example",
        data=valid_login_data()
    )

    assert response.status_code == 302
    with flask_app.app.test_request_context():
        expected = flask_app.url_for("dashboard_page")

    assert response.location == expected

    with client.session_transaction() as session:
        assert session["_user_id"] == "1"


# --------------------------------------------------
# Landing and authorization page tests
# --------------------------------------------------

def test_u_auth_32_landing_redirects_to_authentication_page(client):
    response = client.get("/")

    assert response.status_code == 302
    assert response.location.endswith("/auth")


def test_u_auth_33_auth_page_displays_forms_when_logged_out(client):
    response = client.get("/auth")

    assert response.status_code == 200
    assert b"Username" in response.data
    assert b"Password" in response.data


def test_u_auth_34_auth_page_redirects_authenticated_user(
    client, monkeypatch
):
    connection = mock_connection([
        {
            "id": 1,
            "username": "testuser",
            "password_hash": "hashed_password"
        }
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    with client.session_transaction() as session:
        session["_user_id"] = "1"
        session["_fresh"] = True

    response = client.get("/auth")

    assert response.status_code == 302
    assert response.location == flask_app.url_for(
        "dashboard_page",
        _external=False
    )
    
# --------------------------------------------------
# Logout tests
# --------------------------------------------------

def test_u_auth_35_logout_logs_user_out_and_redirects(client, monkeypatch):
    connection = mock_connection([
        {
            "id": 1,
            "username": "testuser",
            "password_hash": "hashed_password"
        }
    ])

    monkeypatch.setattr(
        flask_app, "get_connection", lambda: connection
    )

    with client.session_transaction() as session:
        session["_user_id"] = "1"
        session["_fresh"] = True

    response = client.get("/logout")

    assert response.status_code == 302
    assert response.location.endswith("/")

    with client.session_transaction() as session:
        assert "_user_id" not in session