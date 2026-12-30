# To-Do List

## 1. Introduction

This is a local Flask web to-do app for anyone who wants help organizing personal tasks. Users can create an account, manage their own personal to-do list, organize tasks with tags, see or filter all their stored tasks, and access specialized views of tasks due today, tomorrow, and over the coming week. It runs on your computer and uses a MySQL database. The web app is not hosted for public access.

### The team
This project was created as a first year team project for SE101 at the University of Waterloo by Team 08, consisting of: Ayesha Siddique, Bernie Liu, Claire Zheng, David Wang, and Srujan Chilukoti.

| Member | Authored |
| --- | --- |
| Ayesha Siddique | <ol><li>task storage (database)</li><li>user authentication, signup, and login system on Authentication page (frontend and backend)</li><li>Manage Tasks page (frontend)</li><li>Update Task form on Manage Tasks page (backend)</li><li>Dashboard page (frontend)</li><li>Upcoming Tasks section of Dashboard page (backend)</li></ol> |
| Bernie Liu | <ol><li>base.html (frontend)</li> <li>Today section of Dashboard page (backend)</li></ol> |
| Claire Zheng | <ol><li>user account information storage (database)</li><li>database auto-cleanup (database)</li><li>Next Task suggestion section of Dashboard page (backend)</li><li>All Tasks table view on All Tasks page (frontend and backend)</li></ol> |
| David Wang | <ol><li>Add Task form on Manage Tasks page (backend)</li><li>Tomorrow section of Dashboard page (backend)</li><li>`edit` and `finish` buttons on All Tasks page (backend and frontend)</li></ol> |
| Srujan Chilukoti | <ol><li>tag storage (database)</li><li>Delete Task form on Manage Tasks page (backend)</li><li>filter view in All Tasks page (frontend and backend)</li></ol> |


### Demo Video
Link to YouTube demo video: https://youtu.be/Koq-MXW2gPc

## 2. How to run it

### Prerequisites

- Python 3.10 or newer and Git.
- A MySQL database, its connection details, and its CA certificate (for example, from the Aiven service page). The database account needs permission to create tables and the scheduled cleanup event, as well as read and write data.
- The database host, port, user, password, and database name. Ask the team or your database administrator for these; do not put real credentials in source control.

### Dependencies
| Package | Used for | License |
| --- | --- | --- |
| `flask` | the web app | BSD-3-Clause License |
| `flask-login` | accessing Flask's builtin LoginManager system | BSD-3-Clause License |
| `flask-wtf` | creating Flask forms for UI | BSD-3-Clause License |
| `python-dotenv` | loading an optional `.env` file | BSD 3-Clause |
| `pymysql` | talking to MySQL | MIT license |
| `pytest` | running the tests | MIT license |


### Linux, macOS, or WSL

From a terminal, copy and run:

```bash
git clone https://git.uwaterloo.ca/se101-fall2026/projects/project-team-08.git
cd project-team-08/Project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install flask python-dotenv pymysql flask-wtf flask-login pytest
```

Create a `.env` file in the `Project` directory with your own database values:

```dotenv
SE101_DB_HOST=your-mysql-host
SE101_DB_PORT=your-mysql-port
SE101_DB_USER=your-mysql-user
SE101_DB_PASSWORD=your-mysql-password
SE101_DB_NAME=your-database-name
SE101_DB_CA=/absolute/path/to/ca.pem
FLASK_SECRET_KEY=replace-with-a-long-random-value
```
Make sure `.gitignore` lists `.env` so the password is never committed.

Replace every example value before starting. Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Keep `.env` and your CA certificate private; do not commit them. Start the app from the `Project` directory:

```bash
python src/app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Stop the server with `Ctrl+C`. The app creates its tables when it starts.

### Windows PowerShell

Copy and run:

```powershell
git clone https://git.uwaterloo.ca/se101-fall2026/projects/project-team-08.git
Set-Location project-team-08\Project
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install flask python-dotenv pymysql flask-wtf flask-login pytest
```
Your prompt starts with `(venv)` when the virtual environment is active. Do not commit `venv/`.

Create `.env` with your own values as shown above.
Make sure `.gitignore` lists `.env` so the password is never committed, then start the app:

```powershell
python src\app.py
```

## 3. How to use it

1. Open the app and sign up or log in if you already have an account.
2. Use **Dashboard** to review tasks due today and tomorrow, see the upcoming week, finish a task, or view a suggested next task.
3. Use **Manage Tasks** to add, edit, or delete tasks and manage tags. Tasks can have start and due dates, a progress status, and optional comma-separated tags.
4. Use **All Tasks** to review your list, finish a task, or filter by one or more tags.
5. Use **Log Out** when finished.

Each account sees and manages its own tasks and tags.

## 4. How to test it

Configure the same environment variables as for running the app, but point them at a **dedicated disposable test database**. The integration tests create and drop database tables and modify data; never point them at a shared, production, or personal database containing data you need. 

Some tests require the database values to be exported in the shell as a safety check, so make sure to have these variables exported before running the test suites.Put the lines in a file outside the repository, for example `~/se101/se101env_lab5`, and run `source` on it in each new terminal:

```
export SE101_DB_HOST="your-service.aivencloud.com"
export SE101_DB_PORT=12345
export SE101_DB_USER="avnadmin"
export SE101_DB_PASSWORD="your-password"
export SE101_DB_NAME="se101_lab5"
export SE101_DB_CA=/home/you/se101/ca.pem
export FLASK_SECRET_KEY="your-random-string"
```

On Windows PowerShell, set each one with `$env:SE101_DB_HOST = "..."`.


With the virtual environment active and the terminal in `Project`, run:

```bash
python -m pytest tests -v
```

To run only the smoke tests, run:
```bash
python -m pytest -m smoke -v
```

## 5. Licence

**Licence:** MIT License
