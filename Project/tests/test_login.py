import os
import re
import sys
import uuid

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import pytest
from werkzeug.security import check_password_hash


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import app as web_app
from db import get_connection


LOGIN_URL = "/login"
TEST_PASSWORD = "TemporaryTestPassword123!"

@pytest.fixture(scope="session", autouse=True)
def initialize_test_database():
    web_app.initialize_database()

# ============================================================
# HELPERS
# ============================================================

class FormParser(HTMLParser):
    """Extract forms and their fields from HTML."""

    def __init__(self):
        super().__init__()

        self.forms = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "form":
            self.current = {
                "action": attrs.get("action", ""),
                "fields": {},
                "submit": {},
            }

            self.forms.append(self.current)

        elif self.current is not None and tag in ("input", "button"):
            name = attrs.get("name", "")

            if not name:
                return

            field_type = attrs.get("type", "text").lower()

            if field_type in ("submit", "button"):
                self.current["submit"][name] = attrs.get(
                    "value", ""
                )
            else:
                self.current["fields"][name] = field_type

    def handle_endtag(self, tag):
        if tag == "form":
            self.current = None


@pytest.fixture
def client(monkeypatch):
    """Create a Flask test client using the real database."""

    monkeypatch.setitem(
        web_app.app.config,
        "TESTING",
        True,
    )

    monkeypatch.setitem(
        web_app.app.config,
        "WTF_CSRF_ENABLED",
        False,
    )

    monkeypatch.setitem(
        web_app.app.config,
        "SECRET_KEY",
        "auth-integration-test-secret",
    )

    with web_app.app.test_client() as test_client:
        yield test_client


def fetch(sql, params=(), *, all_rows=False):
    """Execute a real read-only MySQL query."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)

            if all_rows:
                return cursor.fetchall()

            return cursor.fetchone()

    finally:
        connection.close()


def first_value(row):
    """Extract a value from a database result."""

    if isinstance(row, dict):
        return next(iter(row.values()))

    return row[0]


def field(row, key, index):
    """Support dictionary and tuple database results."""

    if isinstance(row, dict):
        return row[key]

    return row[index]


def get_user(username):
    """Find an actual user in the MySQL Users table."""

    return fetch(
        """
        SELECT id, username, password_hash
        FROM Users
        WHERE username = %s
        """,
        (username,),
    )


def user_count(username):
    """Count matching users in the actual database."""

    result = fetch(
        """
        SELECT COUNT(*)
        FROM Users
        WHERE username = %s
        """,
        (username,),
    )

    return int(first_value(result))


def authenticated(client):
    """Check whether Flask-Login has authenticated the user."""

    with client.session_transaction() as session:
        return bool(session.get("_user_id"))


def clear_authentication(client):
    """Reset the client's login session."""

    with client.session_transaction() as session:
        session.pop("_user_id", None)
        session.pop("_fresh", None)


def login(client, username, password):
    """Submit a login request through the actual application."""

    return client.post(
        LOGIN_URL,
        data={
            "username": username,
            "user_pw": password,
            "submit": "Log In",
        },
        follow_redirects=False,
    )


def protected_url():
    """Return the application's protected page."""

    return os.environ.get(
        "SE101_TEST_PROTECTED_URL",
        "/dashboard",
    )


def logout_url():
    """Return the application's logout endpoint."""

    return os.environ.get(
        "SE101_TEST_LOGOUT_URL",
        "/logout",
    )


def find_registration_form(client):
    """Find the application's real registration form."""

    explicit_url = os.environ.get("SE101_TEST_SIGNUP_URL")

    if explicit_url:
        pages = [explicit_url]
    else:
        pages = [
            "/signup",
            "/register",
            "/auth",
            "/login",
        ]

    options = []

    for page in pages:
        response = client.get(page)

        if response.status_code != 200:
            continue

        parser = FormParser()
        parser.feed(response.get_data(as_text=True))

        for form in parser.forms:
            names = {
                name.lower()
                for name in form["fields"]
            }

            password_fields = [
                name
                for name in names
                if "pass" in name or "pw" in name
            ]

            if not password_fields:
                continue

            action = form["action"] or page

            action = urlsplit(
                urljoin(
                    "http://localhost" + page,
                    action,
                )
            ).path

            keywords = (
                "signup",
                "register",
                "sign_up",
            )

            score = 0

            if any(
                keyword in (action + " " + page).lower()
                for keyword in keywords
            ):
                score += 10

            if any(
                keyword in name
                for name in names
                for keyword in keywords
            ):
                score += 10

            if any(
                "confirm" in name
                for name in names
            ):
                score += 5

            if len(password_fields) > 1:
                score += 2

            score += len(names)

            options.append(
                (score, action, form)
            )

    assert options, (
        "Registration form not found. "
        "Check the application's signup route."
    )

    _, action, form = max(
        options,
        key=lambda option: option[0],
    )

    return action, form


def registration_data(form, username, password):
    """Populate the application's registration form."""

    result = {}

    found_username = False
    found_password = False

    for name, kind in form["fields"].items():
        lower = name.lower()

        if lower == "csrf_token":
            continue

        if (
            "user" in lower
            and "pass" not in lower
            and "pw" not in lower
        ):
            result[name] = username
            found_username = True

        elif "confirm" in lower and (
            "pass" in lower or "pw" in lower
        ):
            result[name] = password

        elif (
            kind == "password"
            or "pass" in lower
            or "pw" in lower
        ):
            result[name] = password
            found_password = True

        elif "email" in lower:
            result[name] = (
                username + "@example.test"
            )

        elif kind in ("checkbox", "radio"):
            result[name] = "y"

    result.update(form["submit"])

    assert found_username, (
        "Registration form has no recognizable username field"
    )

    assert found_password, (
        "Registration form has no recognizable password field"
    )

    return result


def submit_registration(client, username, password):
    """Register through the application's actual signup endpoint."""

    clear_authentication(client)

    route, form = find_registration_form(client)

    data = registration_data(
        form,
        username,
        password,
    )

    return client.post(
        route,
        data=data,
        follow_redirects=False,
    )


@pytest.fixture
def temporary_username():
    """Generate a unique username and remove it after testing."""

    username = "auth_test_" + uuid.uuid4().hex[:16]

    assert user_count(username) == 0

    try:
        yield username

    finally:
        # Delete only the account created by this test.
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM Users
                    WHERE username = %s
                    """,
                    (username,),
                )

            connection.commit()

        finally:
            connection.close()


def registered_temporary_user(client, username):
    """Register a user and verify the real database record."""

    assert user_count(username) == 0

    submit_registration(
        client,
        username,
        TEST_PASSWORD,
    )

    assert user_count(username) == 1, (
        "Registration did not create a MySQL user"
    )

    return get_user(username)


@pytest.fixture
def existing_user(client, temporary_username):
    """Create a real temporary account for login tests."""

    registered_temporary_user(
        client,
        temporary_username,
    )

    # Registration may automatically log the user in.
    clear_authentication(client)

    return temporary_username, TEST_PASSWORD


# ============================================================
# DATABASE AND LOGIN TESTS (11)
# ============================================================

def test_t_login_01_real_database_connection():
    """Test 1: The application connects to MySQL."""

    assert first_value(fetch("SELECT 1")) == 1


def test_t_login_02_users_table_exists():
    """Test 2: The Users table has required columns."""

    rows = fetch(
        "SHOW COLUMNS FROM Users",
        all_rows=True,
    )

    columns = {
        field(row, "Field", 0)
        for row in rows
    }

    assert {
        "id",
        "username",
        "password_hash",
    } <= columns


def test_t_login_03_login_page_loads(client):
    """Test 3: The login page loads."""

    response = client.get(LOGIN_URL)

    assert response.status_code == 200


def test_t_login_04_login_form_fields(client):
    """Test 4: Login form contains username/password fields."""

    response = client.get(LOGIN_URL)

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert re.search(
        r'name\s*=\s*["\']username["\']',
        html,
        re.IGNORECASE,
    )

    assert re.search(
        r'name\s*=\s*["\']user_pw["\']',
        html,
        re.IGNORECASE,
    )


def test_t_login_05_valid_login_with_real_database(client, existing_user):
    """Test 5: A registered user can log in."""

    username, password = existing_user

    response = login(
        client,
        username,
        password,
    )

    assert response.status_code in (
        200,
        302,
        303,
    )

    assert authenticated(client)


def test_t_login_06_wrong_password_with_real_database(client, existing_user):
    """Test 6: Incorrect passwords are rejected."""

    username, password = existing_user

    assert get_user(username) is not None

    login(
        client,
        username,
        password + "-WRONG",
    )

    assert not authenticated(client)


def test_t_login_07_unknown_username(client):
    """Test 7: Unknown usernames are rejected."""

    username = "missing_" + uuid.uuid4().hex[:16]

    assert get_user(username) is None

    login(
        client,
        username,
        TEST_PASSWORD,
    )

    assert not authenticated(client)


@pytest.mark.parametrize(
    ("username", "password"),
    [
        ("", TEST_PASSWORD),
        ("not_a_real_user", ""),
        ("", ""),
        ("   ", TEST_PASSWORD),
    ],
    ids=["T-LOGIN-08", "T-LOGIN-09", "T-LOGIN-10", "T-LOGIN-11"],
)
def test_t_login_08_11_blank_credentials(client, username, password):
    """Tests 8-11: Invalid empty credentials are rejected."""

    login(
        client,
        username,
        password,
    )

    assert not authenticated(client)


# ============================================================
# REGISTRATION TESTS (5)
# ============================================================

def test_t_reg_01_registration_creates_account(client, temporary_username):
    """Test 12: Valid registration creates a user."""

    registered_temporary_user(
        client,
        temporary_username,
    )


def test_t_reg_02_registration_persists_in_database(client, temporary_username):
    """Test 13: Registration persists in MySQL."""

    row = registered_temporary_user(
        client,
        temporary_username,
    )

    assert field(
        row,
        "username",
        1,
    ) == temporary_username

    assert field(
        row,
        "id",
        0,
    ) is not None


def test_t_reg_03_duplicate_username_is_rejected(client, temporary_username):
    """Test 14: Duplicate registrations are rejected."""

    registered_temporary_user(
        client,
        temporary_username,
    )

    submit_registration(
        client,
        temporary_username,
        "DifferentPassword123!",
    )

    assert user_count(temporary_username) == 1


def test_t_reg_04_registration_missing_fields_rejected(client, temporary_username):
    """Test 15: Registration rejects an empty password."""

    assert user_count(temporary_username) == 0

    submit_registration(
        client,
        temporary_username,
        "",
    )

    assert user_count(temporary_username) == 0


def test_t_reg_05_registration_short_password_rejected(client, temporary_username):
    """Test 16: Registration rejects short passwords."""

    assert user_count(temporary_username) == 0

    submit_registration(
        client,
        temporary_username,
        "short",
    )

    assert user_count(temporary_username) == 0


# ============================================================
# PASSWORD HASHING TESTS (3)
# ============================================================

def test_t_hash_01_registered_password_not_plaintext(client, temporary_username):
    """Test 17: Passwords are not stored in plaintext."""

    row = registered_temporary_user(
        client,
        temporary_username,
    )

    stored_password = field(
        row,
        "password_hash",
        2,
    )

    assert stored_password != TEST_PASSWORD

    assert isinstance(stored_password, str)

    assert len(stored_password) > 20


def test_t_hash_02_registered_password_hash_matches(client, temporary_username):
    """Test 18: Correct password matches the stored hash."""

    row = registered_temporary_user(
        client,
        temporary_username,
    )

    stored_hash = field(
        row,
        "password_hash",
        2,
    )

    assert check_password_hash(
        stored_hash,
        TEST_PASSWORD,
    )


def test_t_hash_03_registered_password_hash_rejects_wrong_password(
    client,
    temporary_username,
):
    """Test 19: Incorrect password fails hash verification."""

    row = registered_temporary_user(
        client,
        temporary_username,
    )

    stored_hash = field(
        row,
        "password_hash",
        2,
    )

    assert not check_password_hash(
        stored_hash,
        "WrongPassword123!",
    )


# ============================================================
# LOGOUT TESTS (3)
# ============================================================

def test_t_logout_01_logout_succeeds(client, existing_user):
    """Test 20: Authenticated users can log out."""

    login(
        client,
        *existing_user,
    )

    assert authenticated(client)

    response = client.get(
        logout_url(),
        follow_redirects=False,
    )

    assert response.status_code in (
        200,
        302,
        303,
    )

    assert not authenticated(client)


def test_t_logout_02_logout_clears_session(client, existing_user):
    """Test 21: Logout clears the authenticated session."""

    login(
        client,
        *existing_user,
    )

    assert authenticated(client)

    client.get(logout_url())

    with client.session_transaction() as session:
        assert not session.get("_user_id")


def test_t_logout_03_protected_page_restricted_after_logout(
    client,
    existing_user,
):
    """Test 22: Protected pages reject logged-out users."""

    login(
        client,
        *existing_user,
    )

    assert authenticated(client)

    client.get(logout_url())

    assert not authenticated(client)

    response = client.get(
        protected_url(),
        follow_redirects=False,
    )

    assert response.status_code in (
        302,
        303,
        401,
        403,
    )


# ============================================================
# PROTECTED PAGE TESTS (3)
# ============================================================

def test_t_access_01_protected_page_denies_anonymous_user(client):
    """Test 23: Anonymous users cannot access protected pages."""

    response = client.get(
        protected_url(),
        follow_redirects=False,
    )

    assert response.status_code in (
        302,
        303,
        401,
        403,
    )


def test_t_access_02_protected_page_allows_logged_in_user(
    client,
    existing_user,
):
    """Test 24: Authenticated users can access protected pages."""

    login(
        client,
        *existing_user,
    )

    assert authenticated(client)

    response = client.get(
        protected_url(),
        follow_redirects=False,
    )

    assert response.status_code == 200


def test_t_access_03_protected_page_requires_login_again(
    client,
    existing_user,
):
    """Test 25: Logout removes access to protected pages."""

    login(
        client,
        *existing_user,
    )

    assert authenticated(client)

    client.get(logout_url())

    assert not authenticated(client)

    response = client.get(
        protected_url(),
        follow_redirects=False,
    )

    assert response.status_code in (
        302,
        303,
        401,
        403,
    )
