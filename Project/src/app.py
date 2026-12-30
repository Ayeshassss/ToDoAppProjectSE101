
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf import FlaskForm
from flask_wtf.csrf import generate_csrf, validate_csrf, CSRFProtect
from flask_login import LoginManager, current_user, login_user, logout_user, login_required, UserMixin
from urllib.parse import urlsplit

from wtforms import StringField, PasswordField, SubmitField, DateField, SelectField, HiddenField
from wtforms.fields import SelectChoice
from wtforms.validators import DataRequired, EqualTo, InputRequired, Length, Optional, Regexp, ValidationError
from flask_login import UserMixin

from db import get_connection, finish_task_in_db, save_task_for_user
from db import create_cleanup_event
from datetime import datetime


from todo import add, delete, fetch_all_tasks, today_for_user, tomorrow_for_user, upcoming, parse_tags, all_tasks_for_user, fetch_user_tags, next_for_user, tags_of, filter_tasks_by_tags

import os, pymysql
from pathlib import Path
from dotenv import load_dotenv

import logging
from pymysql import MySQLError

# Set up logging to track connection errors
logging.basicConfig(level=logging.ERROR)

# Set up the path to the Project/.env file
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

# Setting up the app
app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]
csrf = CSRFProtect(app)

# Make CSRF tokens available in Jinja templates.
app.jinja_env.globals["csrf_token"] = generate_csrf

# The sign up form as a class
class userSignUp(FlaskForm):
    username = StringField('Username',
                           validators=[DataRequired(),
                                       Length(max=50)])
    user_pw = PasswordField('Password',
                            validators=[DataRequired(),
                                        Length(min=8),
                                        Regexp(r"^(?=.*[A-Za-z])(?=.*\d)(?=.*[^A-Za-z0-9\s]).+$",
                                               message="Your password must contain at least one letter, one number, and one special character.")])
    confirm_user_pw = PasswordField('Confirm Password',
                                    validators=[DataRequired(),
                                                EqualTo('user_pw',
                                                    message='Passwords must match!')])

    submit = SubmitField('Sign Up')

# The log in form as a class
class userLogIn(FlaskForm):
    username = StringField('Username',
                           validators=[DataRequired()])
    user_pw = PasswordField('Password',
                           validators=[DataRequired()])

    submit = SubmitField('Log In')

# Creating a class for the users by taking the stored database row and adding UserMixin to work nicely with Flask's Login Manager
# UserMixin includes things like activation status (logged in or not), allows to log in, etc
class DatabaseUser(UserMixin):
    def __init__(self, id, username, password_hash):
        self.id = id
        self.username = username
        self.password_hash = password_hash

# A date field that gives the same clear message for any date that isn't YYYY-MM-DD.
class IsoDateField(DateField):
    def process_formdata(self, valuelist):
        try:
            super().process_formdata(valuelist)
        except ValueError:
            raise ValueError("Dates must be in YYYY-MM-DD format.")

# Add Task Form as a class
class addTaskForm(FlaskForm):
    task_add = StringField('Task',
                           validators=[DataRequired(message="Task name is required."),
                                       Length(max=255)])
    tags_add = StringField('Tags (comma-separated, optional)')

    # The values are the exact strings stored in the database's status column.
    status_add = SelectField('Status',
                         choices=[SelectChoice("not started", "Not Started"),
                                  SelectChoice("in progress", "In Progress"),],
                         default = "not started",)
    start_add = IsoDateField('Start Date (optional)', validators=[Optional()])
    # InputRequired (not DataRequired) so a badly formatted date gets the format message, not "required".
    due_add = IsoDateField('Due Date',
                           validators=[InputRequired(message="Due date is required.")])
    submit = SubmitField('Add Task!')

    def validate_due_add(self, field):
        if self.start_add.data and field.data and field.data < self.start_add.data:
            raise ValidationError("The due date cannot be before the start date.")

    def validate_tags_add(self, field):
        for name in parse_tags(field.data):
            if len(name) > 25:
                raise ValidationError("Each tag can be at most 25 characters.")



class updateTaskForm(FlaskForm):
    task_search = StringField(
        "Task",
        render_kw={
            "id": "task-search",
            "class": "form-control search-box",
            "placeholder": "Search for a task...",
            "autocomplete": "off",
        },
    )
    
    task_update = HiddenField(
        "Task",
        validators=[
            DataRequired(message="Task name is required."),
            Length(max=255),
        ],
        render_kw={"id": "task-update-input"},
    )

    tags_update = StringField("Tags (comma-separated, optional)")

    status_update = SelectField(
        "Status",
        choices=[
            SelectChoice("not_started", "Not Started"),
            SelectChoice("in_progress", "In Progress"),
            SelectChoice("finished", "Finished"),
        ],
        validators=[DataRequired()],
    )

    start_update = IsoDateField(
        "Start Date (optional)",
        validators=[Optional()],
    )

    due_update = IsoDateField(
        "Due Date",
        validators=[InputRequired(message="Due date is required.")]
    )

    finished_update = IsoDateField(
        "Finished Date (if not today)",
        validators=[Optional()],
    )

    submit = SubmitField("Update Task!")

    def validate_due_update(self, field):
        if (
            self.start_update.data
            and field.data
            and field.data < self.start_update.data
        ):
            raise ValidationError(
                "The due date cannot be before the start date."
            )

    def validate_tags_update(self, field):
        for name in parse_tags(field.data):
            if len(name) > 25:
                raise ValidationError(
                    "Each tag can be at most 25 characters."
                )

    def validate_finished_update(self, field):
        if field.data and self.status_update.data != "finished":
            raise ValidationError(
                "Please change the task status to Finished when entering a finished date."
            )
    


# Delete Task Form as a class
class deleteTaskForm(FlaskForm):
    task_delete = StringField('Task',
                              validators=[DataRequired(message="Task name is required."),
                                          Length(max=255)])
    submit = SubmitField('Delete Task')

# The names of the logged-in user's tasks, for the Delete form's searchable list.
# Templates call task_names() only on the Manage Tasks page, so other pages don't query for it.
# If the database is unavailable the list is empty; the Delete route still refuses unknown names.
@app.context_processor
def provide_task_names():
    def task_names():
        if not current_user.is_authenticated:
            return []
        try:
            return sorted((task["item"] for task in fetch_all_tasks(int(current_user.id))),
                          key=str.casefold)
        except MySQLError:
            logging.exception("Database error while loading task names")
            return []
    return {"task_names": task_names}

def process_task_update(form, user_id, item=None):
    """Validate and save a task update."""

    submitted_item = (form.task_update.data or "").strip()

    # If editing through a task-specific URL, prevent renaming.
    if item is not None and submitted_item != item:
        form.task_update.errors.append(
            "Task name cannot be changed here."
        )
        return False

    # Verify that the submitted task belongs to this user.
    tasks = fetch_all_tasks(user_id)

    task = next(
        (task for task in tasks if task["item"] == submitted_item),
        None
    )

    if task is None:
        form.task_update.errors.append("Task not found.")
        return False

    # Validate dates.
    if form.due_update.data is None:
        form.due_update.errors.append("Due date is required.")
        return False

    if (
        form.start_update.data is not None
        and form.due_update.data < form.start_update.data
    ):
        form.due_update.errors.append(
            "Due date cannot be before the start date."
        )
        return False

    status = form.status_update.data.replace("_", " ")
    started = form.start_update.data
    due = form.due_update.data
    chosen_date = form.finished_update.data

    if chosen_date and status != "finished":
        form.finished_update.errors.append(
            "Please change the task status to Finished when entering a finished date."
        )
        return False

    done = (
        datetime.combine(chosen_date, datetime.min.time())
        if chosen_date else None
    )

    tags = parse_tags(form.tags_update.data)

    if any(len(tag) > 25 for tag in tags):
        form.tags_update.errors.append(
            "Each tag can be at most 25 characters."
        )
        return False

    updated = save_task_for_user(
        user_id=user_id,
        item=submitted_item,
        started=started,
        due=due,
        status=status,
        done=done,
        tag_names=tags,
    )

    return updated    


# Initialize the database
def initialize_database():
    """Create the Users, tasks, Tags and TaskTags tables if they do not exist."""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    password_hash VARCHAR(255) NOT NULL
                )
                """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ToDoData (
                    item VARCHAR(255) NOT NULL,
                    started DATETIME,
                    due DATETIME,
                    done DATETIME,
                    status ENUM('not started', 'in progress', 'finished') NOT NULL DEFAULT 'not started',
                    user_id INT NOT NULL,
                    PRIMARY KEY (user_id, item),
                    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE,
                    CONSTRAINT chk_done_date CHECK ((status = 'finished' AND done IS NOT NULL) OR (status !='finished' AND done IS NULL))
                )
                """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Tags (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    name VARCHAR(50) NOT NULL,
                    UNIQUE (user_id, name),
                    UNIQUE (id, user_id),
                    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
                )
                """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS TaskTags (
                    user_id INT NOT NULL,
                    item VARCHAR(255) NOT NULL,
                    tag_id INT NOT NULL,
                    PRIMARY KEY (user_id, item, tag_id),
                    FOREIGN KEY (user_id, item) REFERENCES ToDoData(user_id, item) ON DELETE CASCADE,
                    FOREIGN KEY (tag_id, user_id) REFERENCES Tags(id, user_id) ON DELETE CASCADE
                )
                """)
        connection.commit()
    finally:
        connection.close()

    # Issue #24: set up the daily MySQL event that removes old finished tasks.
    create_cleanup_event()

def get_user_tag_suggestions(user_id):
    """Return all tags belonging to the logged-in user."""
    return fetch_user_tags(user_id)

# Login manager set up. This uses Flask's builtin login feature so we don't have to do everything from scratch.
login_manager = LoginManager(app)
login_manager.login_view = 'log_in'

# Loading users from the database using the DatabaseUser class from above
@login_manager.user_loader
def load_user(user_id):
    # Getting the connection and selecting the row with the correct username.
    connection = get_connection()
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute(
        "SELECT id, username, password_hash FROM Users WHERE id = %s",
        (user_id,)
    )
    user_row = cursor.fetchone()

    cursor.close()
    connection.close()

    # If the select from above found a row, create a DatabaseUser with that information.
    if user_row:
        return DatabaseUser(
            id = user_row['id'],
            username = user_row['username'],
            password_hash = user_row['password_hash']
        )
    # If no row was found, return None.
    return None

# Logging the user out
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('landing'))

# Landing page (auto direct to authorization page)
@app.route("/", methods=["GET"])
def landing():
    return redirect(url_for("auth_page"))

# Authorization page
@app.route("/auth", methods=["GET"])
def auth_page():
    # If the user is already logged in, they can't navigate to the login page
    if current_user.is_authenticated:
        return redirect(url_for('dashboard_page'))

    # Display the signup and login forms
    signup_form = userSignUp()
    login_form = userLogIn()
    return render_template("auth.html", signup_form = signup_form, login_form = login_form)

# Signup route to validate sign up form and insert new users to the db
@app.route("/signup", methods=["POST"])
def add_user():
    signup_form = userSignUp()
    if signup_form.validate_on_submit():
        # Validate the the sign up username is not already used

        # Open the db connection and let the user know if there was a connection error.
        try:
            connection = get_connection()
        except(MySQLError, Exception) as e:
            logging.error(f"Database connection failed during signup: {e}")
            flash('Database is temporarily unavailable. Please try again later.')
            return redirect(url_for('auth_page', next=request.args.get('next')))

        try:
            # Checking if the username already exists
            cursor = connection.cursor(pymysql.cursors.DictCursor)
            cursor.execute(
                "SELECT username FROM Users WHERE username = %s",
                (signup_form.username.data,)
            )
            user = cursor.fetchone()

            # If the username already exists, flash to tell the user so
            if user is not None:
                cursor.close()
                connection.close()
                flash('Username already exists.')
                return redirect(url_for('auth_page', next = request.args.get('next')))

            # hash the password if all validation passed.
            hash = generate_password_hash(signup_form.user_pw.data)

            # Add the user to the database.
            cursor.execute(
                "INSERT INTO Users (username, password_hash) VALUES (%s, %s)",
                (signup_form.username.data, hash,)
            )

            connection.commit()

            # Now, we need to create the DatabaseUser for the user.
            # First, select the user's row from the db.
            cursor.execute(
                "SELECT id, username, password_hash FROM Users WHERE username = %s",
                (signup_form.username.data,)
            )
            user_data = cursor.fetchone()

            cursor.close()
            connection.close()
        except (MySQLError, Exception) as e:
            # If there was a db connection error, say so.
            logging.error(f"Database query failed during signup execution: {e}")
            if 'connection' in locals() and connection.open:
                connection.close()
            flash('Database error encountered. Please try again.')
            return redirect(url_for('auth_page', next=request.args.get('next')))

        # If the row of user information was found, make the DatabaseUser class
        if user_data:
            logged_in_user = DatabaseUser(
                id = user_data['id'],
                username = user_data['username'],
                password_hash = user_data['password_hash']
            )

            # Login the user and send them to the next page.
            # If the user was trying to access a protected page before being directed to authorizatin page,
            #   return them to that page, else sent them to the dashboard
            login_user(logged_in_user)

            next_page = request.args.get('next')
            if not next_page or urlsplit(next_page).netloc != '':
                next_page = url_for('dashboard_page')
            return redirect(next_page)
        else:
            login_form = userLogIn(formdata=None)
            flash('Something went wrong during account creation...')
            return render_template('auth.html', signup_form = signup_form, login_form = login_form)

    # If there were validation issues, don't go anywhere
    login_form = userLogIn(formdata=None)
    return render_template('auth.html', signup_form = signup_form, login_form = login_form)

# Login route to validate log in form and actually log in the user
@app.route("/login", methods=["GET", "POST"])
def log_in():
    # Displaying the login form
    login_form = userLogIn()
    if login_form.validate_on_submit():
            try:
                # Getting the db connection.
                connection = get_connection()
            except (MySQLError, Exception) as e:
                # If there was a connection error, say so.
                logging.error(f"Database connection failed during login: {e}")
                flash('Database is temporarily unavailable. Please try again later.')
                return redirect(url_for('auth_page', next=request.args.get('next')))

            try:
                # Selecting the user's row from the db.
                cursor = connection.cursor(pymysql.cursors.DictCursor)
                cursor.execute(
                    "SELECT id, username, password_hash FROM Users WHERE username = %s",
                    (login_form.username.data,)
                )
                user_row = cursor.fetchone()

                cursor.close()
                connection.close()
            except (MySQLError, Exception) as e:
                # If there was a connection error, say so.
                logging.error(f"Database query failed during login execution: {e}")
                if 'connection' in locals() and connection.open:
                    connection.close()
                flash('Database error encountered. Please try again.')
                return redirect(url_for('auth_page', next=request.args.get('next')))

            # Verifying the username and password exist in the db if the validation passed
            # If there is any issue, flash to tell the user so
            if user_row is None or not check_password_hash(user_row['password_hash'], login_form.user_pw.data):
                flash('Invalid username or password')
                return redirect(url_for('auth_page', next = request.args.get('next')))

            # Setting up the user's DatabaseUser if all validation passed.
            logged_in_user = DatabaseUser(
                id=user_row['id'],
                username=user_row['username'],
                password_hash=user_row['password_hash']
            )

            # Set the login_user and redirect to next page like above.
            login_user(logged_in_user)

            next_page = request.args.get('next')
            if not next_page or urlsplit(next_page).netloc != '':
                next_page = url_for('dashboard_page')
            return redirect(next_page)

    # If the login_form failed validation, stay on the same page
    signup_form = userSignUp(formdata = None)
    return render_template('auth.html', signup_form = signup_form, login_form = login_form)


def prepare_update_task_data(tasks):
    """Prepare existing task information for the update form."""
    return {
        task["item"]: {
            "tags": task["tags"] or "",
            "status": task["status"].replace(" ", "_"),
            "started": (
                task["started"].strftime("%Y-%m-%d")
                if task["started"] else ""
            ),
            "due": (
                task["due"].strftime("%Y-%m-%d")
                if task["due"] else ""
            ),
            "finished": (
                task["done"].strftime("%Y-%m-%d")
                if task["done"] else ""
            )
        }
        for task in tasks
    }

# Manage Tasks page
@app.route("/manage-tasks", methods=["GET", "POST"])
@login_required
def manage_tasks():
    user_id = int(current_user.id)

    # Initialize the forms.
    add_task_form = addTaskForm()
    update_task_form = updateTaskForm()
    delete_task_form = deleteTaskForm()

    tasks = fetch_all_tasks(user_id)
    available_task_items = [task["item"] for task in tasks]
    available_tags = get_user_tag_suggestions(user_id)
    update_task_data = prepare_update_task_data(tasks)

    # POST: Process Update Task submissions.
    if request.method == "POST" and "task_update" in request.form:

        if update_task_form.validate_on_submit():
            try:
                updated = process_task_update(
                    update_task_form,
                    user_id
                )

                if updated:
                    flash("Task updated successfully!")
                    return redirect(url_for("manage_tasks"))

                if updated is False:
                    # Validation or task lookup failed.
                    flash("The task could not be found or updated.")
                    pass

            except MySQLError:
                logging.exception(
                    "Database error while editing a task."
                )
                flash("Database error. Nothing was saved.")

        # Re-render the same page, preserving submitted values.
        return render_template(
            "manage.html",
            add_task_form=add_task_form,
            update_task_form=update_task_form,
            delete_task_form=delete_task_form,
            edit_item=None,
            available_tags=available_tags,
            available_task_items=available_task_items,
            update_task_data=update_task_data,
        )

    # GET: Prefill Update Task form if fields were passed in.
    if request.method == "GET" and "item" in request.args:
        update_task_form.task_update.data = request.args.get("item")
        update_task_form.tags_update.data = request.args.get("tags")

        status_val = request.args.get("status")
        if status_val:
            update_task_form.status_update.data = status_val.replace(
                " ", "_"
            )

        # Parse date strings into Python date objects.
        start_str = request.args.get("start", "").strip()

        if start_str:
            try:
                update_task_form.start_update.data = datetime.strptime(
                    start_str, "%Y-%m-%d"
                ).date()
            except ValueError:
                update_task_form.start_update.data = None
                flash("Invalid start date format. Please use YYYY-MM-DD.")

        due_str = request.args.get("due", "").strip()

        if due_str:
            try:
                update_task_form.due_update.data = datetime.strptime(
                    due_str, "%Y-%m-%d"
                ).date()
            except ValueError:
                update_task_form.due_update.data = None
                flash("Invalid due date format. Please use YYYY-MM-DD.")

    # Render the template.
    return render_template(
        "manage.html",
        add_task_form=add_task_form,
        update_task_form=update_task_form,
        delete_task_form=delete_task_form,
        edit_item=request.args.get("item") if request.method == "GET" else None,
        available_tags=available_tags,
        available_task_items=available_task_items,
        update_task_data=update_task_data,
    )

# Dashboard Page
@app.route("/dashboard", methods=["GET"])
@login_required
def dashboard_page():
    upcoming_tasks = upcoming(current_user.get_id())
    # Reuse the Upcoming query to render Today without a second DB query.
    today_tasks = [task for task in upcoming_tasks if task["state"] == "Today"]
    # Same for Tomorrow (US14).
    tomorrow_tasks = [task for task in upcoming_tasks if task["state"] == "Tomorrow"]
    # Next Task Suggestion (issue #26): it needs every unfinished task,
    # not only this week's, so it uses its own query.
    next_task = next_for_user(int(current_user.id))
    return render_template(
        "dashboard.html",
        upcoming_tasks=upcoming_tasks,
        today_tasks=today_tasks,
        tomorrow_tasks=tomorrow_tasks,
        next_task=next_task,
    )


@app.get("/dashboard/today")
@login_required
def today_fragment():
    """Refresh the Today section without refreshing the entire dashboard."""
    return render_template(
        "_today_tasks.html",
        today_tasks=today_for_user(int(current_user.id)),
    )


@app.get("/dashboard/tomorrow")
@login_required
def tomorrow_fragment():
    """Refresh the Tomorrow section without refreshing the entire dashboard (US14-A3)."""
    return render_template(
        "_tomorrow_tasks.html",
        tomorrow_tasks=tomorrow_for_user(int(current_user.id)),
    )


@app.route('/finish-task', methods=['POST'])
@login_required
def finish_task():

    # Pages that offer a Finish button can ask to be returned to afterwards.
    # Only known endpoints are allowed, so this can't become an open redirect.
    destination = (
        "all_tasks_page"
        if request.form.get("return_to") == "all_tasks"
        else "dashboard_page"
    )

    # Validate the CSRF token before performing any database operation.
    try:
        validate_csrf(request.form.get("csrf_token"))

    except ValidationError:
        flash("Invalid or expired form submission. Please try again.")
        return redirect(url_for(destination))

    user_id = current_user.get_id()
    task_item = request.form.get("item")

    if task_item and finish_task_in_db(user_id, task_item):
        flash(f"Marked '{task_item}' as finished!")

    else:
        flash("Could not update task status.")

    return redirect(url_for(destination))

# Shared Edit route for both Today and Upcoming Week
@app.route(
    "/manage-tasks/<path:item>",
    methods=["GET", "POST"],
)
@login_required
def edit_today_task(item):
    user_id = int(current_user.id)

    # Verify that the task exists and belongs to this user.
    tasks = fetch_all_tasks(user_id)

    task = next(
        (task for task in tasks if task["item"] == item),
        None,
    )

    if task is None:
        flash("Task not found.")
        return redirect(url_for("manage_tasks"))

    available_task_items = [task["item"] for task in tasks]
    available_tags = get_user_tag_suggestions(current_user.id)
    update_task_data = prepare_update_task_data(tasks)

    # GET: Load the task's existing values.
    if request.method == "GET":
        tasks = fetch_all_tasks(user_id)

        task = next(
            (
                task
                for task in tasks
                if task["item"] == item
            ),
            None,
        )

        if task is None:
            abort(404)

        form = updateTaskForm(formdata=None)

        form.task_update.data = task["item"]

        form.tags_update.data = (
            task.get("tags") or ""
        )

        form.status_update.data = (
            task["status"].replace(" ", "_")
        )

        form.start_update.data = (
            task["started"].date()
            if task["started"]
            else None
        )

        form.due_update.data = (
            task["due"].date()
            if task["due"]
            else None
        )

        form.finished_update.data = (
            task["done"].date()
            if task["done"]
            else None
        )

        return render_template(
            "manage.html",
            add_task_form=addTaskForm(formdata=None),
            update_task_form=form,
            delete_task_form=deleteTaskForm(formdata=None),
            edit_item=item,
            available_tags=available_tags,
            available_task_items=available_task_items,
            update_task_data=update_task_data,
        )

        # POST: Process the user's changes.
    form = updateTaskForm()

    if form.validate_on_submit():
        try:
            updated = process_task_update(
                form,
                user_id,
                item=item,
            )

            if updated:
                flash("Task updated successfully!")
                return redirect(url_for("manage_tasks"))

            if not any(form.errors.values()):
                flash("Task not found.")
                return redirect(url_for("manage_tasks"))
            # Validation or task lookup failed.
        except MySQLError:
            logging.exception(
                "Database error while editing a task."
            )
            flash("Database error. Nothing was saved.")

    return render_template(
        "manage.html",
        add_task_form=addTaskForm(formdata=None),
        update_task_form=form,
        delete_task_form=deleteTaskForm(formdata=None),
        edit_item=item,
        available_tags=available_tags,
        available_task_items=available_task_items,
        update_task_data=update_task_data,
    )


@app.route("/add", methods=["POST"])
@login_required
def add_task():
    add_task_form = addTaskForm()
    available_tags = get_user_tag_suggestions(current_user.id)

    if add_task_form.validate_on_submit():
        try:
            add(current_user.id,
                add_task_form.task_add.data.strip(),
                add_task_form.start_add.data,
                add_task_form.due_add.data,
                add_task_form.status_add.data,
                parse_tags(add_task_form.tags_add.data))
        except ValueError as error:
            # This user already has a task with that name.
            add_task_form.task_add.errors.append(str(error))
        except MySQLError as error:
            # Database problem: nothing was saved (the insert is one transaction).
            logging.error(f"Database error while adding a task: {error}")
            flash('Database error encountered. Nothing was saved. Please try again.')
        else:
            flash("Task added successfully!")
            return redirect(url_for("manage_tasks"))

    available_task_items = [
        task["item"] for task in fetch_all_tasks(current_user.id)
    ]

    tasks = fetch_all_tasks(current_user.id)
    update_task_data = prepare_update_task_data(tasks)

    # Validation or database failure: show the page again with the errors, keeping what was typed.
    return render_template("manage.html",
                           add_task_form = add_task_form,
                           update_task_form = updateTaskForm(formdata=None),
                           delete_task_form = deleteTaskForm(formdata=None),
                           available_tags=available_tags,
                           available_task_items=available_task_items,
                           update_task_data=update_task_data,)

@app.route("/delete", methods=["POST"])
@login_required
def delete_task():
    add_task_form = addTaskForm()
    update_task_form = updateTaskForm()
    delete_task_form = deleteTaskForm()

    user_id = int(current_user.id)
    available_tags = []
    available_task_items = []

    try:
        tasks = fetch_all_tasks(user_id)
        update_task_data = prepare_update_task_data(tasks)
    except pymysql.err.OperationalError:
        flash("Database error encountered. Nothing was deleted. Please try again.")
        return render_template("manage.html",
                                   add_task_form=add_task_form,
                                    update_task_form=update_task_form,
                                    delete_task_form=delete_task_form,
                                    edit_item=None,
                                    available_tags=available_tags,
                                    available_task_items=available_task_items,
                                    update_task_data=update_task_data,)
    available_task_items = [task["item"] for task in tasks]
    available_tags = get_user_tag_suggestions(user_id)

    if delete_task_form.validate_on_submit():
        try:
            delete(current_user.id, delete_task_form.task_delete.data.strip())
        except ValueError as error:
            # This user has no task with that name.
            delete_task_form.task_delete.errors.append(str(error))
        except MySQLError as error:
            # Database problem: nothing was deleted (the delete is one statement).
            logging.error(f"Database error while deleting a task: {error}")
            flash('Database error encountered. Nothing was deleted. Please try again.')
        else:
            flash("Task deleted successfully!")
            return redirect(url_for("manage_tasks"))


    tasks = fetch_all_tasks(current_user.id)
    update_task_data = prepare_update_task_data(tasks)

    # Validation or database failure: show the page again with the errors.
    return render_template("manage.html",
                           add_task_form=add_task_form,
                            update_task_form=update_task_form,
                            delete_task_form=delete_task_form,
                            edit_item=None,
                            available_tags=available_tags,
                            available_task_items=available_task_items,
                            update_task_data=update_task_data,)


@app.route("/tasks", methods=["GET"])
@login_required
def all_tasks_page():
    """Show the logged-in user's tasks in one table, optionally only those with chosen tags (UC12)."""
    load_failed = False
    try:
        every_task = all_tasks_for_user(int(current_user.id))
        # All of the user's tags are offered, including ones no task uses any more.
        user_tags = [entry["name"] if isinstance(entry, dict) else str(entry)
                     for entry in get_user_tag_suggestions(int(current_user.id))]
    except MySQLError:
        logging.exception("Database error while loading All Tasks")
        flash("Could not load your tasks because of a database error. Please try again.")
        every_task = []
        user_tags = []
        load_failed = True

    # Only this user's own tags can be chosen. A tag in the address that the user doesn't have
    # (for example one that was removed meanwhile) is ignored.
    available_tags = tags_of(every_task, user_tags)
    asked_for = {name.strip().casefold() for name in request.args.getlist("tag")}
    selected_tags = [name for name in available_tags if name.casefold() in asked_for]

    return render_template("all_tasks.html",
                           tasks=filter_tasks_by_tags(every_task, selected_tags),
                           has_tasks=bool(every_task),
                           available_tags=available_tags,
                           selected_tags=selected_tags,
                           load_failed=load_failed)

if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
