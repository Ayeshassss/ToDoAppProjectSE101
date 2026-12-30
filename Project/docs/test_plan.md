# Test Plan — Team 08

## Title, authors, date

Combined test plan for Team 08's To-Do web app (Flask, MySQL) | Compiled for issue #60 by Srujan Chilukoti (@schiluko1) | Date: 2026-11-30, updated 2026-12-01 | Status: final

Each feature's own title, authors and date follow, in issue order.

### Users in the database structure (issue #16)

Test plan for issue 16, Add users to the db structure | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-11 | Status: draft v2

Test plan for the 'Add users to the db structure' change (issue 16, branch 16-adding-users-to-the-database-structure, merge request !12, reverted by !13). Author: Srujan Chilukoti (@schiluko1). Date: 2026-11-11.

### User authentication (issue #17)

**Course:** SE 101 — Fall 2026  
**Team:** Team 08  
**Tester:** Bernie Liu  
**Date:** November 11, 2026  
**Issue:** #17 — Login Page and User Authentication  
**Branch:** `issue-17-login-page`  
**Test File:** `Project/tests/test_login.py`

#### 11. AI Assistance Disclosure

AI assistance was used to help develop and organize the automated authentication tests and prepare the test plan.

The tests were executed locally using pytest against the configured real MySQL database. Test results are documented based on the tester's reported execution outcomes.

### Tags in the database (issue #18)

Test plan for issue #18 | Author: David Wang | Date: 2026-11-11 | Status: draft v1

Test plan for 'Add multiple task types (tags) option to the database' (issue #18, branch issue-18-tags-in-db, merge request !17). Author: David Wang. Date: 2026-11-11.

### Upcoming Week dashboard (issue #19)

Test plan for Upcoming Week Dashboard (feature issue #19) | Tester: @b384liu1 | Date: 2026-11-29 | Status: draft v1; execution results to be recorded

Test plan for the Upcoming Week section on `/dashboard`, covering `upcoming()` in `src/todo.py`, the Dashboard route in `src/app.py`, and the Edit and Finished controls. Related feature issue: #19. Prepared by @b384liu1 on 2026-11-29.

### Today dashboard (issue #20)

Test plan for the Today section of the Dashboard and the shared Edit page (issue #20) | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-30 | Status: v1

Test plan for the 'Today dashboard' change (issue #20): the Today section of `/dashboard`, its refresh fragment `/dashboard/today`, the shared Edit page `/manage-tasks/<item>` that Today and Upcoming Week open, and `today_for_user()` and `save_task()` behind them. The tests were written by the developers (Claire Zheng and Ayesha Siddique, per the git history). This plan was written afterwards, from the requirements, the code and those tests.

Claire Zheng (@c94zheng1) wrote a separate Today plan on 2026-11-30 (draft v2) together with the integration tests in `tests/test_today_integration.py` (T-TOD-33 to T-TOD-39). Its integration cases, scope notes, risks and environment are merged into the Today sections of this document. Her plan numbered the mocked tests T-TOD-01 to T-TOD-32; here they keep the U-TODAY IDs in their function names.

### View all tasks (UC6)

Test plan for UC6, View all tasks (`/tasks`, `tests/test_all_tasks_view_integration.py`) | Author: Team 08 | Date: 2026-11-19 | Status: draft v2

Test plan for the 'View all tasks' integration test suite covering UC6 (View all tasks) and US8 (All tasks), along with related privacy, access, security, dependability, performance, and capacity checks (US2-A2, US2-A3, Q3, Q4, Q5, Q6, Q7, Q11).
Author: David Wang. Date: 2026-11-19.
V2 Author: Ayesha Siddique. Date: 2026-11-29.

### Filter all tasks by tags (UC12)

Test plan for UC12, View and filter all tasks, the filtering part (`/tasks?tag=...`, `tests/test_tag_filter_integration.py`) | Author: David Wang | Date: 2026-11-29 | Status: draft v1

Test plan for the 'Filter by tags' integration test suite covering UC12 (View and filter all tasks) and US13 (Filter by tags), along with related privacy, access, security, dependability, performance, and no-side-effect checks (US8-A1, US8-A2, US2-A2, US2-A3, Q4, Q5, Q6, Q11). Author: David Wang. Date: 2026-11-29.

### Add task on the Edit Task page (issue #23)

Test plan for issue #23, Include the add() function in the Edit Task page | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-16 | Status: draft v6 (written against the developer's change, the Manage Tasks template and the dev's unit tests)

Test plan for the 'Include the add() function in the Edit Task page' change (issue #23, branch issue-23-add-fcn, merge request !23, implemented by David Wang, reviewed by Bernie Liu). Author: Srujan Chilukoti (@schiluko1). Date: 2026-11-16.

### Automatic database cleanup (issue #24)

**Title:** Integration Test Plan — Automatic Database Cleanup (Issue #24)  
**Team:** Team 08  
**Author:** Ayesha Siddique
**Date:** November 28, 2026

### Next Task suggestion (issue #26)

Test plan for the Next Task suggestion on the Dashboard (issue #26) | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-30 | Status: v1

Test plan for the 'Dashboard Next Task' change (issue #26): the Next Task Suggestion section of `/dashboard` and `next_for_user()` in `src/todo.py`. The tests were written by Bernie Liu and Ayesha Siddique (per the git history). This plan was written afterwards, from the requirements, the code and those tests.

### Update a task (issue #27)

Test plan for updating a task on Manage Tasks and on a task's Edit page (issue #27) | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-30 | Status: v1

Test plan for the 'Update a task' change (issue #27): the Update form on Manage Tasks (`/manage-tasks`), a task's own Edit page (`/manage-tasks/<item>`), and the update functions behind them. The unit tests were written by Ayesha Siddique and Claire Zheng, and the integration tests by Claire Zheng (per the git history). This plan was written afterwards, from the requirements, the code and those tests. T-UPD-19 to T-UPD-27 (`tests/test_update_prefill_integration.py`) were added on 2026-12-02 by Srujan Chilukoti for the issue #63 fix.

### Delete a task (UC10)

Test plan for UC10, Delete a task (`/delete`, Manage Tasks page, `tests/test_delete_integration.py`) | Author: David Wang | Date: 2026-11-26 | Status: draft v1

Test plan for the 'Delete a task' integration test suite covering UC10 (Delete a task) and US10 (Delete), along with related privacy, access, security, and dependability checks (US2-A2, US2-A3, Q3, Q4, Q5, Q11). Author: David Wang. Date: 2026-11-26.

### Tomorrow dashboard (issue #29)

Test plan for the Tomorrow section of the Dashboard (issue #29) | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-30 | Status: v1

Test plan for the 'Tomorrow dashboard' change (issue #29): the Tomorrow section of `/dashboard`, its refresh fragment `/dashboard/tomorrow` and `tomorrow_for_user()`. The unit tests were written by David Wang and the integration tests by Bernie Liu (per the git history). This plan was written afterwards, from the requirements, the code and those tests.

## Introduction

### This document

This document is the team's single test plan, in the course's test plan format. Each heading of the format appears once, and under it every feature has its own subsection, in issue order. The text under each feature is as its author wrote it. Where a feature's plan used a heading that is not in the format, its text sits under the closest heading with the original heading kept: test cases under "Scope: what is covered", risks and known issues under "Scope: what is NOT covered, and why", and open items under "Entry and exit criteria". Each feature's smoke tests and regression suite are in the test report, under the report's "Smoke test" and "Regression suite" headings. Requirements are in the requirements doc and are cited by ID, not repeated.

| Feature | Requirements | Plan author | Test files | Report |
|---|---|---|---|---|
| Users in the database structure (issue #16) | US1-A4, US1-A7, US2-A1, US2-A2, US10-A3, US11-A4, UC1 E3, Q10 | Srujan Chilukoti | `test_users_integration.py`, `test_database_schema.py` | Yes |
| User authentication (issue #17) | US1-A1 to A6, US2-A1, US2-A3, UC1 E3, Q1, Q2 | Bernie Liu | `test_login.py`, `test_auth.py` | Results only |
| Tags in the database (issue #18) | US4-A1 to A3 | David Wang | `test_tags_integration.py`, `test_tags_schema.py` | No |
| Upcoming Week dashboard (issue #19) | US6, UC4 | Bernie Liu | `test_upcoming_dashboard.py`, `test_upcoming_unit.py` | No |
| Today dashboard (issue #20) | US7, UC5 | Srujan Chilukoti | `test_today_dashboard.py`, `test_dashboard_integration.py`, `test_today_integration.py` | Yes |
| View all tasks (UC6) | US8, UC6 | David Wang (v1), Ayesha Siddique (v2) | `test_all_tasks_view_integration.py` | No |
| Filter all tasks by tags (UC12) | US13, UC12 | David Wang | `test_tag_filter_integration.py`, `test_tag_filter_unit.py` | No |
| Add task on the Edit Task page (issue #23) | US5, US4, US15-A2, UC3, UC8 | Srujan Chilukoti | `test_add_integration.py`, `test_add_unit.py` | Yes |
| Automatic database cleanup (issue #24) | US12, UC14 | Ayesha Siddique | `test_db_cleanup_integration.py` | Yes |
| Next Task suggestion (issue #26) | US9, UC11 | Srujan Chilukoti | `test_next_dashboard_integration.py` | Yes |
| Update a task (issue #27) | US11, UC7, US15-A3 | Srujan Chilukoti | `test_update_integration.py`, `test_update_prefill_integration.py`, `test_update_unit.py`, `test_update_task.py`, `test_update_bug_fix.py` | Yes |
| Delete a task (UC10) | US10, UC10 | David Wang | `test_delete_integration.py`, `test_delete_unit.py` | No |
| Tomorrow dashboard (issue #29) | US14, UC13 | Srujan Chilukoti | `test_tomorrow_dashboard_integration.py`, `test_dashboard_tomorrow_unit.py` | Yes |

All test files are in `Project/tests/`. "Plan author" is the person who wrote that feature's plan; the people who wrote the tests are named in each feature's title section.

The first plans cited data and login rules R1 to R22 from an appendix of the requirements doc. That appendix has since been removed and its rules folded into the user stories, use cases and quality requirements, so this document cites those IDs instead. For example, a unique username is US1-A4 (it was R1) and setup that can run twice is Q10 (it was R5).

### Users in the database structure (issue #16)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the change that adds a Users table and links every task to a user (a required user_id with a foreign key). The issue asked for the database structure only. Signup, login and password hashing belong to the login issue, and changes to the add, update, delete and fetch logic belong to their own issues. The change supports the charter objectives that the app supports more than one user and that users cannot see each other's tasks (US1 and US2 in the requirements doc).

The change was merged as !12 and reverted by !13, so the code under test is branch 16, not main. The plan checks that the database structure behaves as designed.

Requirements are in the requirements doc. This plan cites them by ID and does not repeat them.

### User authentication (issue #17)

#### 1. Introduction

The purpose of this test plan is to verify that the To-Do application's user authentication system functions correctly when integrated with the actual MySQL database.

The tests cover the complete authentication workflow, including user registration, account creation, password hashing, login, logout, and access restrictions on protected pages.

The objective is to ensure that users can securely create accounts, authenticate using valid credentials, and access protected functionality while unauthorized users are prevented from doing so.

A total of **25 automated integration test cases** have been implemented using pytest and Flask's test client.

#### 2. Testing Methodology

##### 2.1 Black-Box Functional Testing

Black-box testing is used to evaluate authentication functionality from the user's perspective.

Tests submit HTTP requests through Flask's test client and verify the application's responses without directly calling the internal authentication functions.

Examples include:

- Registering accounts using valid and invalid information
- Attempting login with correct or incorrect credentials
- Logging out of an authenticated session
- Attempting to access protected pages without authentication

##### 2.2 Database Integration Testing

The tests use the application's actual database connection to communicate with the MySQL database.

Unlike mock-based testing, no simulated database connections or fake user records are used.

Database queries are performed to verify that accounts are created correctly, password hashes are stored, and authentication data is persisted.

##### 2.3 Implementation-Aware Verification

Some tests also inspect the database directly or examine Flask-Login session state.

Therefore, the overall test suite combines black-box functional testing with implementation-aware integration checks.

### Tags in the database (issue #18)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the change that adds each user's own list of tags and lets a task carry any number of them. It adds two tables: Tags (a user's available tag names) and TaskTags (which tags are on which task). The old single type column on ToDoData is replaced by this. The issue asked for the database structure only. Tag functions, tag management screens, showing tags in the task table and filtering by tag belong to later issues. The change supports US4 Tags (UC3, UC6, UC9) in the requirements doc, and prepares US8-A1 (tags shown in the table) and US13 (filter by tags).

The plan checks that the database structure behaves as designed: tags are saved and shown with their task, each user's tag list is separate, and removing a tag that is in use removes it from the tasks without deleting them.

Requirements are in the requirements doc. This plan cites the acceptance criteria by ID (US4-A1 to US4-A3) and the use case exceptions by number (for example UC9 3b), and does not repeat them. The tag criteria have no R number, because Appendix A covers the users change.

### Upcoming Week dashboard (issue #19)

The system is Team 08's To-Do web app (Flask, MySQL). This plan verifies that a signed-in user sees their own unfinished tasks due in the coming week, including overdue tasks under UC4; the table is sorted correctly, labels due dates appropriately, and allows tasks to be edited or marked finished.

It follows US6 (Upcoming Week), US2 (Security and privacy), UC4 (View the dashboard – upcoming tasks), and related action requirements US11 and US15. The test plan cites existing requirements by ID rather than reproducing them.

The earlier project snapshot contains 13 real-MySQL integration tests in `tests/test_upcoming_dashboard.py` and separate mocked/unit tests in `tests/test_upcoming_unit.py`. This plan documents those test scenarios. It is not a claim that the tests have passed against the latest branch.

### Today dashboard (issue #20)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the Today section of the Dashboard: a signed-in user sees exactly their unfinished tasks due today, can open a task's Edit page with its values filled in, can mark it finished, and sees the section refresh on its own every 15 seconds. It follows US7 (Today), UC5 (View the dashboard, today's tasks), the Edit parts of UC7 and US11 that the shared Edit page serves, UC9 Al1 (Finished from a list) and US2 (Security and privacy). Requirements are cited by ID and not repeated.

The Dashboard reads one list of this week's tasks and takes Today from it (the tasks labelled `Today` by `upcoming()`), while the refresh fragment calls `today_for_user()` directly. Both paths are covered.

There are two kinds of tests. The unit tests replace the database with mocks, so they show that the right functions are called with the right values. The integration tests in `tests/test_today_integration.py` (T-TOD-33 to T-TOD-39, written by Claire Zheng) put tasks into the real MySQL database, request the pages through Flask's test client and read the Today table out of the HTML, so they show that MySQL returns the right rows.

### View all tasks (UC6) (v2)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the `/tasks` (All Tasks) view integration tests (`T-ALL-01` to `T-ALL-16`) that request `/tasks` through Flask's test client and compare rendered HTML against rows inserted directly into a real MySQL database.

The objective is to verify that logged-in users see all of their own tasks (including finished tasks) with accurate columns, blank cells where optional fields are absent, proper ordering, empty-state messaging when no tasks exist, per-user isolation, redirect protection when logged out, safe HTML escaping of hostile input, clear error handling without stack traces when the database connection fails, acceptable response timing and capacity scale, and expected behavior for row actions (`Edit` and `Finished`).

Requirements are in the requirements doc. This plan cites user stories, acceptance criteria, use cases, and quality requirements by ID without repeating their full text.

### Filter all tasks by tags (UC12)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the tag filter on the `/tasks` (All Tasks) page. The integration tests (`T-FLT-01` to `T-FLT-26`) request `/tasks` with one `tag=...` query pair per chosen tag, through Flask's test client, and compare the rendered HTML against users, tasks and tags inserted directly into a real MySQL database.

The objective is to verify that choosing one or more tags shows only the tasks that have at least one of them, that no chosen tag shows every task, that a filter with no matches gives its own message, and that the filter only ever works with the signed-in user's own tags. The tests also check what happens when a chosen tag has been removed meanwhile, when the user is signed out, and when the database is unreachable. They check that hostile tag names and hostile addresses are escaped and never echoed, that filtering changes nothing in the database, and that a filtered page of 100 tasks loads in time.

Requirements are in the requirements doc. This plan cites user stories, acceptance criteria, use cases, and quality requirements by ID without repeating their full text. It adds to the View all tasks plan (`T-ALL-01` to `T-ALL-18`), which listed tag filtering as not covered. That exclusion is now replaced by this plan.

Unit tests for the same feature already exist in `tests/test_tag_filter_unit.py` (the helper functions `tags_of` and `filter_tasks_by_tags`, and the page with all database reads faked). They are reviewed, not rewritten. This plan covers only the integration level.

### Add task on the Edit Task page (issue #23)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the change that puts the add() function on the Edit Task (Manage Tasks) page, so a user can add a task from the same page where they update one. The issue's stories are US5 (add tasks) and US4 (assign tags to tasks). The change also touches US15-A2 (add a task with the status "not started" or "in progress") and the add use case UC3, with tag handling from UC8.

The developer has already written 14 unit tests for the change (test file tests/test_add_unit.py). They test each layer on its own with the layer below it replaced by a mock, so no database is used. This plan covers what mocks cannot show: that the page, the form, the route and a real MySQL database work together, and that the rest of the page is not disturbed.

Requirements are in the requirements doc. This plan cites them by ID (US5-A1 to US5-A6, US4-A1 to US4-A3, US15-A2, UC3 and UC8) and does not repeat them.

#### What the change does, and what is still open (v6)

This is read from the developer's app.py, db.py, todo.py, manage.html and unit tests, taken as the working copy of branch issue-23-add-fcn (merge request !23, still a draft, 3 commits). The merge request text names a MAX_TAG_LENGTH setting for the tag limit, which the code read here does not have (it uses 25 directly), so the files read may be an earlier commit. Expected results below still come from the requirements, not from the code, so a difference between the two is a finding.
- The add form on Manage Tasks posts to the add route (/add). The route checks the form, then calls add() with the signed-in user's id, the trimmed task name, start date, due date, status and tags. The task and its tags are saved in one database transaction that is rolled back on any error, so either everything is saved or nothing is. On success the user sees a confirmation and lands back on Manage Tasks.
- The add form requires a task name (at most 255 characters) and a due date, with its own message for each. The start date is optional. A due date before the start date is refused. Dates must be YYYY-MM-DD, with one message for every bad format. The status is limited to "not started" and "in progress", and defaults to "not started". Each tag may be at most 25 characters. Blank tags, and repeats that differ only in letter case, are dropped.
- A duplicate task name for the same user puts a message on the name field that points to Update. A database error shows a "nothing was saved" message and the form is shown again with what was typed.
- Open when v6 was written, since resolved on main (checked at commit `d4d0517`, 2026-12-01): (1) The update and delete forms on the same page posted to the Manage Tasks route, which only showed the page again, and the update and delete routes and the code behind All Tasks, Tomorrow, Next and Clear were the old versions that used the removed type column and ignored the signed-in user. Now the update form is saved by the Manage Tasks route, delete has its own route, and All Tasks, Tomorrow and Next each read only the signed-in user's tasks, with status and tags. (2) The update form's status values use underscores ("not_started"), while the add form and the database use spaces ("not started"). The update code now turns underscores into spaces before saving, so the database only receives the spaced values.

If the branch changes, re-read these files and update this list before running.

### Automatic database cleanup (issue #24)

This test plan describes the integration testing strategy for the automatic database cleanup feature (Issue #24) in the team's Flask To-Do application.

The feature uses a MySQL stored procedure and the MySQL Event Scheduler to automatically delete tasks that have been marked as finished for more than six months. Before deleting a task, its associated records in the `TaskTags` table must also be removed to maintain referential integrity. The corresponding records in the `Tags` table must be retained.

The purpose of this plan is to verify that the stored procedure, scheduled event, and MySQL Event Scheduler work together correctly. Testing will use a real MySQL test database because the behaviour of a scheduled SQL event cannot be meaningfully verified using mocked database operations alone.

No unit tests are included because the feature's core behaviour depends on MySQL-specific functionality, including stored procedures, event scheduling, and database execution privileges, which cannot be tested without a connection.

### Next Task suggestion (issue #26)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the suggestion of one task to work on next: the unfinished task with the earliest due date, ties broken by the earlier start date and then the name, tasks with no due date last, finished tasks never suggested, and an empty-state message when there is nothing to do. It follows US9 (Next task), UC11 (View the dashboard, Next Task) and US2 (Security and privacy). Requirements are cited by ID and not repeated.

### Update a task (issue #27)

The system is the team's To-Do web app (Flask, MySQL). This plan covers updating an existing task: changing its dates, status and tags from Manage Tasks or from its Edit page, with validation, per-user scoping, and the done date set or cleared to match the status. It follows US11 (Update), UC7 (Update a task), US15-A3 (update the status), the update part of UC9 (finish through the form) and US2 (Security and privacy). Requirements are cited by ID and not repeated.

### Delete a task (UC10)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the Delete Task integration tests (`T-DEL-01` to `T-DEL-28`). They submit the Delete Task form on the Manage Tasks page (`POST /delete`) through Flask's test client and compare the result with rows that were inserted into, and read back from, a real MySQL test database. The route, `todo.delete`, `db._delete_task` and the database are all exercised together; only the failure tests (`T-DEL-26`, `T-DEL-27`) replace the connection.

The objective is to verify that a logged-in user can delete one of their own tasks by name and that the task, with its tag links, is then gone from the database and from every list; that an unknown or invalid name tells the user and changes nothing; that deleting one user's task never affects another user's task of the same name; that a logged-out visitor or a forged request cannot delete anything; that hostile names are treated as text; and that a database failure gives a clear message and deletes nothing.

Requirements are in the requirements doc. This plan cites user stories, acceptance criteria, use cases, and quality requirements by ID without repeating their full text. The mocked unit tests for the same feature are in `tests/test_delete_unit.py` (issue 28) and are not repeated here.

### Tomorrow dashboard (issue #29)

The system is the team's To-Do web app (Flask, MySQL). This plan covers the Tomorrow section of the Dashboard: a signed-in user sees exactly their unfinished tasks due tomorrow, with Edit and Finished controls, and the section refreshes on its own every 15 seconds. It follows US14 (Tomorrow), UC13 (View the dashboard, Tomorrow), UC9 Al1 (Finished from a list) and US2 (Security and privacy). Requirements are cited by ID and not repeated.

## Scope: what is covered

### Levels and test IDs

- **Unit:** one layer at a time with the layer below it mocked, mostly the database. IDs start with `U-`.
- **Integration:** the app, its routes and a real MySQL database together, through Flask's test client. IDs start with `T-`.
- **System:** the running app in a browser, used by a person the way a user would. IDs start with `S-`. A test client cannot run the pages' JavaScript or judge layout and wording, so these checks are manual. The whole-project system run below covers every feature with a screen; some features also have their own system cases.

Every test in `Project/tests/` has an ID, and every test function's name starts with that ID (for example T-ADD-05 is `test_t_add_05_...`). To find a test from this plan, search the test files for its ID in lower case with underscores (`t_add_05`).

- The users, tags, add, all tasks, filter, cleanup, delete and update integration tests already had their IDs in their function names.
- The login and Upcoming Week tests had IDs in their plans but not in the code. Their functions were renamed to start with them, in the order of each plan's table. T-LOGIN-08 to T-LOGIN-11 are one parametrized function, and each case carries its own ID.
- Unit test files that the plans referred to only by file name were given IDs: U-AUTH, U-UP, U-FLT, U-DEL, U-TODAY, U-DASH, U-TMRW and U-UPD. The Tomorrow and Next Task integration tests kept the numbers they already had (T-TMRW, T-NEXT).
- T-REG-01 to T-REG-05 under User authentication (registration) are not the same as the T-REG-01 mentioned under Users in the database structure, which was removed from that plan before it was run and has no test.
- The Today integration tests (T-TOD-33 to T-TOD-39, by Claire Zheng) kept the IDs from their own plan. That plan also numbered the mocked Today tests T-TOD-01 to T-TOD-32; here those are U-TODAY and U-DASH, matching their function names.
- Planned cases that are not yet written have IDs so the report can track them.

### System level (whole project)

One manual run of the whole app in a browser, by a person who did not write the feature being checked, on the branch about to be released. It uses the dedicated test database and two new accounts made for the run, and the tester deletes both accounts afterwards. Results are recorded in the test report's "Results by category", in the table "System run (whole project)".

| ID | Req | Steps | Expected |
|---|---|---|---|
| S-SYS-01 | US1-A1, A5, US2-A3 | Sign up a new account, log out, log in again | Each step succeeds; after logging in, the Dashboard opens |
| S-SYS-02 | US5-A1, US4-A1, US15-A2 | On Manage Tasks, add four tasks with tags: due today, due tomorrow, due in three days with no start date, and due next month | Each is confirmed and appears on All Tasks with its tags, dates and status |
| S-SYS-03 | US6-A1, US7-A1, US9-A1, US14-A1 | Open the Dashboard | Today, Tomorrow and Upcoming Week each show the right tasks; Next Task suggests the task due today |
| S-SYS-04 | US6-A2, US11-A1 | Press Edit on a Dashboard task, change its due date and tags, save; then change another task from Manage Tasks | The Edit page opens filled in; the new values show on the Dashboard and All Tasks |
| S-SYS-05 | US6-A3, US15-A1, US8-A1 | Press Finished on the task due today | It leaves Today and Next Task, and All Tasks shows it as Finished with no Finished button |
| S-SYS-06 | US13-A1 to A3 | On All Tasks, choose one tag, then two, then a tag on no task, then clear the filter | Only matching tasks show; the no-match message shows; clearing shows every task |
| S-SYS-07 | US10-A1, A2 | Delete a task by name, then try a name that does not exist | The task is gone from every page; the unknown name gives a message and nothing changes |
| S-SYS-08 | US2-A2, Q4 | Sign up a second account in another browser and open every page | None of the first account's tasks or tags appear |
| S-SYS-09 | US2-A3, US3-A3, Q3 | Log out, then open each protected page by its address | Each redirects to the login page; the navigation shows no protected pages |
| S-SYS-10 | US3-A2, Q9 | Visit every page, and cause one error on each form | Same layout and navigation everywhere; every error message says what to fix |
| S-SYS-11 | US7-A2, US14-A3 | Keep the Dashboard open; in a second tab add a task due tomorrow and finish the task due today; wait 15 seconds without reloading | Tomorrow shows the new task and Today drops the finished one |
| S-SYS-12 | Q11, UC5, UC11, UC13 E2 | Run the app with a wrong database password and open the Dashboard, All Tasks and Manage Tasks | A clear message on every page, no stack trace (the Dashboard is expected to fail this today; see the Dashboard features) |
| S-SYS-13 | US3-A1, Q8 | A person who has not used the app adds, updates and deletes a task with no help | Done in under 10 minutes |

### Users in the database structure (issue #16)

- Unit: the dev's mocked tests of initialize_database() and schema.sql (U-01 to U-06). They exist only on the branch, because the revert deletes them from main. They are reviewed, not rewritten.
- Integration: the schema run against a real MySQL test database. Tests T-DB-01 to T-DB-12 cover the database side of US1-A4, US1-A7, US2-A1, US2-A2, US10-A3, US11-A4, UC1 E3 and Q10.
- System: none for this issue, since no user-facing feature exists yet.
- Requirements covered: the database-level parts of US1-A4 (unique, required username), US1-A7 (letter case), US2-A1 (room for the hash), US2-A2 (every task belongs to one user; deleting a user deletes only their tasks), US10-A3 and US11-A4 (task names unique per user), UC1 E3 (50-character username) and Q10 (setup can run repeatedly).
- All integration tests put users and tasks into the database directly. None of them goes through the add, update, delete or fetch functions or through user input.

#### Scope decision (v2)

Version 1 of this plan also covered two tests that go through the existing add, update, delete and fetch functions (T-DB-13 and T-REG-01). Those functions are the subject of separate issues, and on 2026-11-11 the team agreed (Ayesha, Product Owner) that tests through them are out of scope for this issue. They are removed from this plan.

For the record, a first run before the removal showed that the existing add-task path fails on a database created fresh from the new schema (MySQL error 1364, Field 'user_id' doesn't have a default value), because the insert never supplies a user_id. This is not a defect in the structure. It is a note for the issue that rewires add and update, and the evidence is kept in the test report.

#### System level

- None: this change has no screen of its own. The whole-project system run (S-SYS-01, S-SYS-08) exercises users and their tasks end to end.

#### Test cases

Each test function's name starts with its ID (for example test_t_db_05_...), and its docstring names the requirement. Expected results are decided from the requirements before any test is run.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| U-01 | US1-A4, US2-A2 | Setup sends the Users statement before ToDoData | Order correct | Unit (dev) |
| U-02 | US1-A4 | Users statement contains the intended columns and rules | Text present | Unit (dev) |
| U-03 | US2-A2, US10-A3, US11-A4 | ToDoData statement contains user_id, composite key and cascade | Text present | Unit (dev) |
| U-04 | Q10 | Setup commits and closes the connection | Both called once | Unit (dev) |
| U-05 | Q10 | A failing query still closes and never commits | Closed, not committed | Unit (dev) |
| U-06 | US1-A4, US2-A2, US10-A3 | schema.sql matches the setup code | Identical statements | Unit (dev) |
| T-DB-01 | Q10 | Setup creates both tables | Users and ToDoData exist | Integration |
| T-DB-02 | US1-A4 | Second user with the same username | Rejected as duplicate | Integration |
| T-DB-03 | US1-A4 | User with no username, or no password hash | Rejected | Integration |
| T-DB-04 | US10-A3, US11-A4 | Two users, same task name | Both allowed | Integration |
| T-DB-05 | US10-A3, US11-A4 | One user, same task name twice | Second rejected | Integration |
| T-DB-06 | US2-A2 | Task with no user | Rejected | Integration |
| T-DB-07 | US2-A2 | Task for a user id that does not exist | Rejected | Integration |
| T-DB-08 | US2-A2 | Delete a user who has tasks | Their tasks vanish, other users' tasks stay | Integration |
| T-DB-09 | UC1 E3 | Username of 50 characters, then 51 | 50 accepted, 51 rejected | Integration, boundary |
| T-DB-10 | US1-A7 | 'Alice' then 'alice' | Second rejected (same username) | Integration |
| T-DB-11 | Q10 | Run setup twice with data present | No error, no data lost | Integration |
| T-DB-12 | US2-A1 | Password hash of 255 characters, then 256 | 255 accepted, 256 rejected | Integration, boundary |
| T-SMOKE-01 | US1-A4, US2-A2 | Insert a user and a task, read them back | Task returned | Integration |

Removed in v2 (see Scope decision): T-DB-13 (existing read, update and delete still work, now US10-A1 and US11-A1) and T-REG-01 (adding a task still works, now US5-A1). Those operations are now tested in the Add, Update and Delete plans.

T-DB-09 and T-DB-10 follow the requirements doc: a username is at most 50 characters (UC1 E3), and usernames that differ only in letter case are the same username (US1-A7).

### User authentication (issue #17)

#### 3. Scope of Testing

##### In Scope

**Database Connectivity**
- Establishing a connection to the MySQL database
- Verifying the required structure of the `Users` table

**User Registration and Account Creation**
- Registering users with valid credentials
- Confirming new accounts are stored in MySQL
- Rejecting duplicate usernames
- Rejecting missing registration information
- Enforcing password-length requirements

**Password Security**
- Verifying passwords are not stored in plaintext
- Verifying correct passwords against stored password hashes
- Rejecting incorrect passwords during hash verification

**Login**
- Displaying the login page
- Verifying required login form fields
- Authenticating registered users
- Rejecting incorrect passwords
- Rejecting nonexistent usernames
- Rejecting empty or whitespace-only credentials

**Logout**
- Logging out authenticated users
- Clearing authenticated sessions
- Restricting access after logout

**Protected Page Access**
- Denying access to unauthenticated users
- Allowing access to authenticated users
- Requiring authentication again after logout

#### System level

- Whole-project system run: S-SYS-01 (sign up, log out, log in in a browser) and S-SYS-09 (logged-out navigation and redirects).

#### 4. Test Cases

##### 4.1 Database Connectivity and Login

**Total: 11 test cases**

| Test ID | Test Case | Expected Result |
|---|---|---|
| T-LOGIN-01 | Connect to the real MySQL database | Database connection succeeds and `SELECT 1` returns `1` |
| T-LOGIN-02 | Verify the `Users` table | Table contains the required `id`, `username`, and `password_hash` columns |
| T-LOGIN-03 | Load login page | `GET /login` returns HTTP 200 |
| T-LOGIN-04 | Verify login form fields | Username and password input fields are present |
| T-LOGIN-05 | Log in with correct credentials | Authentication succeeds and an authenticated session is created |
| T-LOGIN-06 | Log in with incorrect password | Authentication is rejected |
| T-LOGIN-07 | Log in with nonexistent username | Authentication is rejected |
| T-LOGIN-08 | Submit an empty username | Authentication is rejected |
| T-LOGIN-09 | Submit an empty password | Authentication is rejected |
| T-LOGIN-10 | Submit both fields empty | Authentication is rejected |
| T-LOGIN-11 | Submit a whitespace-only username | Authentication is rejected |

The successful-login and incorrect-password tests use a temporary registered account created through the application's actual registration functionality.

This ensures that authentication is tested against a real record stored in MySQL.

##### 4.2 Registration and Account Creation

**Total: 5 test cases**

| Test ID | Test Case | Expected Result |
|---|---|---|
| T-REG-01 | Register an account with valid credentials | A new user account is created successfully |
| T-REG-02 | Verify account persistence | The newly registered user exists in the `Users` table with an ID and correct username |
| T-REG-03 | Register with an existing username | Duplicate registration is rejected and no second account is created |
| T-REG-04 | Register with an empty password | Registration is rejected and no account is created |
| T-REG-05 | Register with a password shorter than the required minimum | Registration is rejected and no account is created |

These tests submit registration requests through the actual Flask application.

After registration, the tests query the MySQL database to verify whether the corresponding user record exists.

##### 4.3 Password Hashing and Security

**Total: 3 test cases**

| Test ID | Test Case | Expected Result |
|---|---|---|
| T-HASH-01 | Inspect the stored password of a registered account | Stored password hash differs from the plaintext password |
| T-HASH-02 | Verify the correct password against the stored hash | Hash verification succeeds |
| T-HASH-03 | Verify an incorrect password against the stored hash | Hash verification fails |

These tests create temporary accounts through registration, retrieve their password hashes directly from the database, and use Werkzeug's `check_password_hash()` function to verify password storage and matching.

##### 4.4 Logout Functionality

**Total: 3 test cases**

| Test ID | Test Case | Expected Result |
|---|---|---|
| T-LOGOUT-01 | Log out an authenticated user | Logout request succeeds and the user is no longer authenticated |
| T-LOGOUT-02 | Inspect authentication state after logout | Flask-Login session no longer contains an authenticated user |
| T-LOGOUT-03 | Access a protected page after logout | Access is denied or redirected |

Each logout test begins by registering and authenticating a temporary user before testing the logout functionality.

##### 4.5 Protected Page Access

**Total: 3 test cases**

| Test ID | Test Case | Expected Result |
|---|---|---|
| T-ACCESS-01 | Access `/dashboard` without authentication | Access is denied or redirected |
| T-ACCESS-02 | Access `/dashboard` after successful login | Access is granted and HTTP 200 is returned |
| T-ACCESS-03 | Access `/dashboard` after logging out | Authentication is required again |

The tests verify access restrictions using the application's protected `/dashboard` route.

##### 4.6 Unit tests (`tests/test_auth.py`)

**Total: 35 test cases.** Mocked tests of the sign-up and login forms, the user loader and the sign-up, login, landing and logout routes. No database is used.

| ID | Test function | Checks | Level |
|---|---|---|---|
| U-AUTH-01 | `test_u_auth_01_database_user_initialization` | Database user initialization | Unit |
| U-AUTH-02 | `test_u_auth_02_database_user_is_authenticated` | Database user is authenticated | Unit |
| U-AUTH-03 | `test_u_auth_03_signup_form_accepts_valid_data` | Signup form accepts valid data | Unit |
| U-AUTH-04 | `test_u_auth_04_signup_form_rejects_empty_username` | Signup form rejects empty username | Unit |
| U-AUTH-05 | `test_u_auth_05_signup_form_rejects_username_over_50_characters` | Signup form rejects username over 50 characters | Unit |
| U-AUTH-06 | `test_u_auth_06_signup_form_accepts_username_of_exactly_50_characters` | Signup form accepts username of exactly 50 characters | Unit |
| U-AUTH-07 | `test_u_auth_07_signup_form_rejects_short_password` | Signup form rejects short password | Unit |
| U-AUTH-08 | `test_u_auth_08_signup_form_rejects_password_without_letter` | Signup form rejects password without letter | Unit |
| U-AUTH-09 | `test_u_auth_09_signup_form_rejects_password_without_number` | Signup form rejects password without number | Unit |
| U-AUTH-10 | `test_u_auth_10_signup_form_rejects_password_without_special_character` | Signup form rejects password without special character | Unit |
| U-AUTH-11 | `test_u_auth_11_signup_form_rejects_mismatched_passwords` | Signup form rejects mismatched passwords | Unit |
| U-AUTH-12 | `test_u_auth_12_signup_form_rejects_empty_password_confirmation` | Signup form rejects empty password confirmation | Unit |
| U-AUTH-13 | `test_u_auth_13_login_form_accepts_valid_data` | Login form accepts valid data | Unit |
| U-AUTH-14 | `test_u_auth_14_login_form_rejects_empty_username` | Login form rejects empty username | Unit |
| U-AUTH-15 | `test_u_auth_15_login_form_rejects_empty_password` | Login form rejects empty password | Unit |
| U-AUTH-16 | `test_u_auth_16_load_user_returns_database_user` | Load user returns database user | Unit |
| U-AUTH-17 | `test_u_auth_17_load_user_returns_none_when_user_does_not_exist` | Load user returns none when user does not exist | Unit |
| U-AUTH-18 | `test_u_auth_18_signup_route_creates_user_and_logs_them_in` | Signup route creates user and logs them in | Unit |
| U-AUTH-19 | `test_u_auth_19_signup_route_rejects_existing_username` | Signup route rejects existing username | Unit |
| U-AUTH-20 | `test_u_auth_20_signup_route_handles_connection_failure` | Signup route handles connection failure | Unit |
| U-AUTH-21 | `test_u_auth_21_signup_route_handles_query_failure` | Signup route handles query failure | Unit |
| U-AUTH-22 | `test_u_auth_22_signup_route_does_not_connect_for_invalid_form` | Signup route does not connect for invalid form | Unit |
| U-AUTH-23 | `test_u_auth_23_signup_route_handles_missing_user_after_insert` | Signup route handles missing user after insert | Unit |
| U-AUTH-24 | `test_u_auth_24_signup_route_rejects_external_next_url` | Signup route rejects external next url | Unit |
| U-AUTH-25 | `test_u_auth_25_login_route_accepts_correct_credentials` | Login route accepts correct credentials | Unit |
| U-AUTH-26 | `test_u_auth_26_login_route_rejects_incorrect_password` | Login route rejects incorrect password | Unit |
| U-AUTH-27 | `test_u_auth_27_login_route_rejects_nonexistent_username` | Login route rejects nonexistent username | Unit |
| U-AUTH-28 | `test_u_auth_28_login_route_handles_connection_failure` | Login route handles connection failure | Unit |
| U-AUTH-29 | `test_u_auth_29_login_route_handles_query_failure` | Login route handles query failure | Unit |
| U-AUTH-30 | `test_u_auth_30_login_route_does_not_connect_for_invalid_form` | Login route does not connect for invalid form | Unit |
| U-AUTH-31 | `test_u_auth_31_login_route_rejects_external_next_url` | Login route rejects external next url | Unit |
| U-AUTH-32 | `test_u_auth_32_landing_redirects_to_authentication_page` | Landing redirects to authentication page | Unit |
| U-AUTH-33 | `test_u_auth_33_auth_page_displays_forms_when_logged_out` | Auth page displays forms when logged out | Unit |
| U-AUTH-34 | `test_u_auth_34_auth_page_redirects_authenticated_user` | Auth page redirects authenticated user | Unit |
| U-AUTH-35 | `test_u_auth_35_logout_logs_user_out_and_redirects` | Logout logs user out and redirects | Unit |

Each test function's name starts with its ID. T-LOGIN-08 to T-LOGIN-11 are one parametrized function (`test_t_login_08_11_blank_credentials`), and each case carries its own ID in the pytest output.

#### 8. Requirement Coverage

| Requirement | Description | Related Test Cases |
|---|---|---|
| US1-A1 | Login using valid credentials | T-LOGIN-05 |
| US1-A2 | Reject incorrect passwords | T-LOGIN-06 |
| US1-A3, Q2 | Reject nonexistent usernames | T-LOGIN-07 |
| US1-A4 to A6 | Registration and account validation | T-REG-01 through T-REG-05 |
| US2-A1, Q1 | Secure password storage | T-HASH-01 through T-HASH-03 |
| US2-A3 | Authentication required for protected pages | T-ACCESS-01 through T-ACCESS-03 |
| UC1 E3 | Reject invalid or empty credentials | T-LOGIN-08 through T-LOGIN-11 |

Logout functionality is additionally covered by T-LOGOUT-01 through T-LOGOUT-03.

### Tags in the database (issue #18)

- Unit: mocked tests of the Tags, TaskTags and status parts of initialize_database() (U-TAG-01 to U-TAG-09, file test_tags_schema.py). They check the SQL text and the order of calls only, so they cannot prove that MySQL enforces the rules. They are reviewed, not rewritten.
- Integration: the schema run against a real MySQL test database. Tests T-TAG-01 to T-TAG-08 (file test_tags_integration.py) cover US4-A1 to US4-A3, and the database-level part of UC9 exceptions 3b and 3a (exact duplicate name, missing name).
- System: none for this issue, since no user-facing tag feature exists yet.
- All integration tests put users, tasks and tags into the database directly. None of them goes through the app's functions or through user input.

#### Scope decision

No code for tags exists above the database yet: there are no functions to add, remove or assign a tag, no routes and no template changes. The integration tests therefore follow the rule of the users test plan. They put users, tasks and tags into the database directly and check that MySQL enforces the rules and the cascades. None of them goes through the app's functions or through user input. Tests through the app belong to the issues that build the tag features.

US4-A4 (finishing a task replaces its status tag) is no longer in the requirements. The finished status is now US15 (Status Marker) and is stored in the status column of ToDoData, not as a tag. The status column is checked in this plan by a unit test only (U-TAG-08), as part of the same schema change. Behaviour tests for US15 belong to its own issue.

#### System level

- None: this change has no screen of its own. Tags are exercised end to end through S-SYS-02 and S-SYS-06 in the whole-project system run.

#### Test cases

Each test function's name starts with its ID (for example test_t_tag_05_...), and its docstring names the requirement. Expected results are decided from the requirements before any test is run.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| U-TAG-01 | US4 | Setup creates Tags and TaskTags after Users and ToDoData | Order correct | Unit |
| U-TAG-02 | US4-A2 | Tags statement contains the id, owner and name columns | Text present | Unit |
| U-TAG-03 | US4-A2 | Tag name is unique per user | Text present | Unit |
| U-TAG-04 | US4-A2 | Tags are deleted with their user | Text present | Unit |
| U-TAG-05 | US4-A1 | Tags expose the id and owner pair for the link table | Text present | Unit |
| U-TAG-06 | US4-A1, US4-A3 | Link table points at the task and the tag, with cascade | Text present | Unit |
| U-TAG-07 | US4-A1, Q4 | Link table ties a tag to the same owner as the task | Text present | Unit |
| U-TAG-08 | US15 (schema only) | Status column has the three values and a default | Text present | Unit |
| U-TAG-09 | US4 | Task table keeps the finished date and drops type | Text present | Unit |
| T-TAG-01 | US4-A1 | Assign three tags to a task, read the task's tags | All three shown with that task, none shown on another task | Integration |
| T-TAG-02 | US4-A1 | Same tag twice on one task; a task that does not exist; another user's tag | All three rejected, only the first assignment saved | Integration |
| T-TAG-03 | US4-A2 | Add a tag for one user, then the same name for another user | Only the owner's list changes; both users may have the name | Integration |
| T-TAG-04 | US4-A2 | Remove a tag, including an attempt with another user's id | Only the owner's list changes; the other user's tag stays | Integration |
| T-TAG-05 | US4-A2, UC9 3a, 3b | Same tag name twice for one user; a tag with no name | Both rejected, list unchanged | Integration |
| T-TAG-06 | US4-A3 | Remove a tag that is on a task | Tag gone from the task, its link rows gone, task kept | Integration |
| T-TAG-07 | US4-A3 | Remove a tag used by two tasks, one of which has a second tag | Gone from both tasks, the second tag stays, both tasks kept | Integration |
| T-TAG-08 | US4-A3, US4-A2 | Remove a tag when another user has a same-named tag on a same-named task | The other user's tag and its link stay | Integration |

Assumptions behind the expected results: T-TAG-05 follows UC9 3b for exact duplicate names. Case-insensitive duplicates and empty names are not decided here (see not covered). T-TAG-04 and T-TAG-08 assume the app scopes every tag query by user_id, as the tests do; the database alone cannot enforce that (see risks).

##### Coverage of the acceptance criteria

| Criterion | Unit | Integration |
|---|---|---|
| US4-A1 Tags assigned to a task are saved and shown with it | U-TAG-05, 06, 07 | T-TAG-01, 02 |
| US4-A2 A user's tag list changes, other users' lists do not | U-TAG-02, 03, 04 | T-TAG-03, 04, 05, 08 |
| US4-A3 Removing a tag in use clears it from the tasks, tasks kept | U-TAG-06 | T-TAG-06, 07, 08 |

### Upcoming Week dashboard (issue #19)

- **Unit**: Existing tests in `tests/test_upcoming_unit.py` check filtering, labels, sorting, and selected Flask/action behavior using mocks. Results are recorded separately because mocked tests do not establish real database correctness.
- **Integration**: The 13 existing scenarios in `tests/test_upcoming_dashboard.py` exercise the real `get_connection()` MySQL database and, where applicable, Flask's test client, authenticated sessions, forms, and persisted task data.
- **Security and privacy**: Per-user visibility and finish authorization, logged-in access, and CSRF rejection (US2-A2, US2-A3, Q3, Q4).
- **Requirement coverage**: US6-A1 to A4, UC4 main flow and alternatives, and related US11/US15 actions. Additional planned cases address gaps not directly covered by the 13 existing tests.

#### System level

- Whole-project system run: S-SYS-03 (the Upcoming Week section with real tasks), S-SYS-04 (Edit from the Dashboard) and S-SYS-05 (Finished from the Dashboard).

#### Test cases

The first 13 entries map to existing test functions in `tests/test_upcoming_dashboard.py`. They describe intended expected results; actual outcomes must be recorded after a run on the selected branch.

Additional proposed cases are explicitly marked as planned.

| ID | Requirements | Checks | Expected result | Status / level |
|---|---|---|---|---|
| T-UP-01 | UC4 | Connect through the application's real MySQL connection | Connection succeeds; `SELECT 1` and selected database match configuration | Existing / integration |
| T-UP-02 | US6-A1, UC4 | Insert overdue, today, tomorrow, day +6 and day +7 tasks | Overdue and days 0–6 included with appropriate `Overdue`, `Today`, `Tomorrow`, `Upcoming` labels; day +7 excluded | Existing / integration, boundary |
| T-UP-03 | US6-A1 | Insert tasks with varying due dates | Results ordered by due date ascending | Existing / integration |
| T-UP-04 | US2-A2, Q4 | Give two users different tasks | `upcoming(user_id)` includes only that user's tasks | Existing / integration |
| T-UP-05 | US6-A1, A3, US15 | Finish a task through Flask | Status becomes `finished`, `done` is populated, and task disappears from Upcoming Week | Existing / integration |
| T-UP-06 | US6-A1, UC4 | Render a real task with tag/status on `/dashboard` alongside another user's task | HTTP 200; Upcoming Week section displays correct task details and excludes another user's task | Existing / integration |
| T-UP-07 | US6-A2, UC4 Al2 | Inspect Edit link for a task in Upcoming Week | Correct task and stored values are carried to its edit destination | Existing / integration; route needs recheck |
| T-UP-08 | US6-A2, US11 | Open Edit action on an existing task | Edit page loads with the correct values pre-filled | Existing / integration; route needs recheck |
| T-UP-09 | US6-A3, US15-A1 | Finish an Upcoming Week task via `/finish-task` | Database status becomes `finished` and completion timestamp is set | Existing / integration |
| T-UP-10 | UC4 postconditions | Submit Finished twice for one task | Second request does not overwrite the original completion timestamp | Existing / integration |
| T-UP-11 | Q3 | Submit Finished without required CSRF token | Request rejected or redirected; task remains unfinished | Existing / integration |
| T-UP-12 | US2-A2, Q4 | Try to finish another user's task | Other user's status and completion timestamp stay unchanged | Existing / integration |
| T-UP-13 | UC4 Al2 | Open edit prefill with malformed date parameters | Page handles bad dates with validation messages rather than a server error | Existing / integration |
| T-UP-14 | US6-A1 | Same due timestamp, different task names | Tasks sorted alphabetically as the tie-breaker | Planned / integration |
| T-UP-15 | US6-A1, A4 | Task with no due date; and a user with no qualifying tasks | Undated task excluded; empty-state message displayed without error | Planned / integration |
| T-UP-16 | US6-A1, A3 | Task with status `finished`, or with non-null `done` independently | Neither appears in Upcoming Week | Planned / integration |
| T-UP-17 | US2-A3, Q3, UC4 | Unauthenticated visitor requests `/dashboard` | Access denied or redirect to authentication; private task data absent | Planned / integration |
| T-UP-18 | UC4 E1, Q11 | Simulate database unavailability in a controlled test | Clear error, no raw traceback or data corruption; record a defect if not implemented | Planned / integration/manual |
| T-UP-19 | Q6 | Render Upcoming Week with 100 tasks on target machine | Page loads within 1.5 seconds under the requirement's stated conditions | Planned / performance |

#### Unit test IDs (`tests/test_upcoming_unit.py`)

The mocked unit tests are recorded separately from the integration cases above. Each test function's name starts with its ID; T-UP-01 to T-UP-13 likewise start the names of the functions in `tests/test_upcoming_dashboard.py`, in the order of the table above.

| ID | Test function | Checks | Level |
|---|---|---|---|
| U-UP-01 | `test_u_up_01_dashboard_requires_login` | Dashboard requires login | Unit |
| U-UP-02 | `test_u_up_02_manage_tasks_requires_login` | Manage tasks requires login | Unit |
| U-UP-03 | `test_u_up_03_manage_tasks_does_not_fetch_upcoming_tasks` | Manage tasks does not fetch upcoming tasks | Unit |
| U-UP-04 | `test_u_up_04_dashboard_renders_empty_upcoming_tasks` | Dashboard renders empty upcoming tasks | Unit |
| U-UP-05 | `test_u_up_05_dashboard_renders_populated_upcoming_tasks` | Dashboard renders populated upcoming tasks | Unit |
| U-UP-06 | `test_u_up_06_dashboard_handles_missing_start_date` | Dashboard handles missing start date | Unit |
| U-UP-07 | `test_u_up_07_dashboard_displays_flashed_messages` | Dashboard displays flashed messages | Unit |
| U-UP-08 | `test_u_up_08_manage_tasks_prefills_form_from_query_params` | Manage tasks prefills form from query params | Unit |
| U-UP-09 | `test_u_up_09_manage_tasks_prefill_with_empty_dates` | Manage tasks prefill with empty dates | Unit |
| U-UP-10 | `test_u_up_10_manage_tasks_invalid_date_format_is_handled` | Manage tasks invalid date format is handled | Unit |
| U-UP-11 | `test_u_up_11_manage_tasks_invalid_due_date_is_handled` | Manage tasks invalid due date is handled | Unit |
| U-UP-12 | `test_u_up_12_finish_task_success_returns_true` | Finish task success returns true | Unit |
| U-UP-13 | `test_u_up_13_finish_task_not_found_returns_false` | Finish task not found returns false | Unit |
| U-UP-14 | `test_u_up_14_finish_task_closes_connection_on_db_error` | Finish task closes connection on db error | Unit |
| U-UP-15 | `test_u_up_15_finish_task_already_finished_returns_false` | Finish task already finished returns false | Unit |
| U-UP-16 | `test_u_up_16_upcoming_filters_and_labels_overdue_vs_upcoming` | Upcoming filters and labels overdue vs upcoming | Unit |
| U-UP-17 | `test_u_up_17_upcoming_sorts_by_due_date_then_item_name` | Upcoming sorts by due date then item name | Unit |
| U-UP-18 | `test_u_up_18_upcoming_returns_empty_list_when_no_tasks` | Upcoming returns empty list when no tasks | Unit |
| U-UP-19 | `test_u_up_19_finish_task_rejects_missing_csrf_token` | Finish task rejects missing csrf token | Unit |
| U-UP-20 | `test_u_up_20_finish_task_rejects_invalid_csrf_token` | Finish task rejects invalid csrf token | Unit |

### Today dashboard (issue #20)

- Unit (`tests/test_today_dashboard.py`, U-TODAY-01 to U-TODAY-29): `today_for_user()` (filtering, order, empty list), `save_task()` (status and tag rules, ownership, done date, tag replacement, rollback), the Today section and fragment, and the shared Edit page (login, ownership, pre-filled form, saving, finishing, invalid changes, a failed save and a database error).
- Unit (`tests/test_dashboard_integration.py`, U-DASH-01 to U-DASH-09): despite its file name, a mock-only check of the combined Dashboard from issues #19 and #20: both tables shown, the fragment refresh, the Edit page reading and saving through mocks, another user's task refused, the shared Finished endpoint, and the user-scoped, transactional update query.
- Requirements covered: US7-A1 to A3, UC5 main flow, Al1 to Al3 and E1, US2-A2 and US2-A3 for the Today section and the Edit page, and the Edit page's part of US11-A1 and US11-A3.
- Integration (`tests/test_today_integration.py`, T-TOD-33 to T-TOD-39): Today against a real MySQL database: the filter and its boundaries, both code paths compared, two users, finishing a task with CSRF protection on, a logged-out visitor, hostile input, a database outage and the 100-task load time. Covers US7-A1 to A2, UC5 main flow, Al3, E1 and E2, US2-A2, US2-A3, Q3, Q4, Q5, Q6 and Q11.
- System: a short manual pass in the browser (S-TODAY-01) for the 15-second refresh, which a test client cannot run.

#### System level

- S-TODAY-01 below, and in the whole-project system run S-SYS-03, S-SYS-05 and S-SYS-11 (the 15-second refresh).

#### Test cases

Each test function's name starts with its ID. Expected results come from the requirements; for the unit tests, "Passes" means the function under test behaves as the requirement says, with the database mocked.

| ID | Req | Checks | Level |
|---|---|---|---|
| U-TODAY-01 | US7-A1 | `today_for_user()` keeps only unfinished tasks due today | Unit |
| U-TODAY-02 | US7-A1 | Tasks are sorted by due time, then name | Unit |
| U-TODAY-03 | US7-A3 | An empty list when nothing is due today | Unit |
| U-TODAY-04 | US15-A3 | `save_task()` rejects a status that is not one of the three | Unit |
| U-TODAY-05 | UC8 E1 | `save_task()` rejects a tag longer than 25 characters | Unit |
| U-TODAY-06 | US2-A2, US11-A4 | `save_task()` returns false when the user does not own the task | Unit |
| U-TODAY-07 | US15-A3 | The done date is cleared unless the status is finished | Unit |
| U-TODAY-08 | UC9 step 3 | Finishing without a done date fills one in | Unit |
| U-TODAY-09 | UC9 step 2 | Finishing with a chosen done date keeps that date | Unit |
| U-TODAY-10 | US4-A1 | Saving replaces the task's tags | Unit |
| U-TODAY-11 | UC7 E4 | A failing statement rolls back and closes the connection | Unit |
| U-TODAY-13 | US2-A3, UC5 E1 | The Today fragment requires login | Unit |
| U-TODAY-14 | US7-A1, UC5 | The Dashboard's Today section shows only tasks due today | Unit |
| U-TODAY-15 | US7-A3, UC5 Al1 | The Today section shows its empty-state message | Unit |
| U-TODAY-16 | US7-A2, US2-A2 | The fragment returns the current user's tasks | Unit |
| U-TODAY-17 | US7-A2 | Each Today row has an Edit link and a Finished form | Unit |
| U-TODAY-18 | US2-A3, UC7 Al3 | The Edit page requires login | Unit |
| U-TODAY-19 | US2-A2, UC7 E1 | The Edit page redirects when the task is not the user's | Unit |
| U-TODAY-20 | US7-A2, UC5 Al2 | The Edit form is pre-filled and posts back to the Edit route | Unit |
| U-TODAY-21 | US8-A1 | The Edit form loads a task with no start date | Unit |
| U-TODAY-22 | US6-A2 | Upcoming Week's Edit link uses the same Edit route | Unit |
| U-TODAY-23 | US11-A1 | Saving changes returns to the Dashboard | Unit |
| U-TODAY-24 | US11-A1 | A task with no start date can be saved (regression test) | Unit |
| U-TODAY-25 | UC9 step 2 | Finished with a date saves that date | Unit |
| U-TODAY-26 | UC9 step 3 | Finished without a date lets the database fill it in | Unit |
| U-TODAY-27 | US11-A3, UC7 E2, E3, UC8 E1 | Invalid changes (rename, due before start, no due date, 26-character tag) are refused with a message | Unit |
| U-TODAY-28 | UC7 E1 | A failed save redirects with a message | Unit |
| U-TODAY-29 | UC7 E4, Q11 | A database error shows a message, not a crash | Unit |
| U-DASH-01 | US7-A1 | Today excludes finished tasks and other dates | Unit |
| U-DASH-02 | UC5, UC4 | The Dashboard shows both the Today and Upcoming Week tables | Unit |
| U-DASH-03 | US7-A2 | The Today fragment can refresh without the full page | Unit |
| U-DASH-04 | UC5 Al2 | Opening Edit pre-fills the task from the database layer | Unit |
| U-DASH-05 | US11-A1 | Saving an unfinished task leaves the done date empty | Unit |
| U-DASH-06 | UC9 | Finishing with a blank date is allowed | Unit |
| U-DASH-07 | US2-A2, Q4 | Another user's task is refused on the Edit page | Unit |
| U-DASH-08 | UC9 Al1 | The Finished button uses the shared `/finish-task` endpoint | Unit |
| U-DASH-09 | US11-A4, UC7 | The update query is limited to the user and runs in one transaction | Unit |
| S-TODAY-01 | US7-A2 | In a browser, finish a Today task in a second tab and wait: the first tab's Today section drops it within 15 seconds, with no reload | System (manual) |

Integration cases in `tests/test_today_integration.py`. Each function's name starts with its ID and its docstring names the requirements. They run on the team's database and touch only two temporary users per test, which they delete afterwards.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| T-TOD-33 | US7-A1, UC5 main flow and postcondition | Unfinished tasks due today at 08:00 (two) and 23:59, yesterday at 23:59, tomorrow at 00:00, with no due date, and a finished task due today | The Today section of `/dashboard` and `/dashboard/today` both show exactly the three unfinished tasks due today, in the same order (due time, then name); viewing changes nothing in the database | Integration, boundary |
| T-TOD-34 | US2-A2, Q4, UC5 postcondition | Two users, each with a task due today named "Homework" (different tags and status); the second also has "Secret plan" | On both pages each user sees only their own tasks, with their own tags and status | Integration |
| T-TOD-35 | US7-A2, UC5 Al3, UC9 Al1, Q3 | CSRF protection on: post the Finished form read off the Today section, with its token; then post another task without a token | With the token: a confirmation, the task leaves Today on both pages, status "finished" and a finished date set. Without the token: nothing changes | Integration |
| T-TOD-36 | US2-A3, Q3, UC5 E1 | Logged-out requests to `/dashboard` and `/dashboard/today` | Both redirect to `/login`; no task names in the responses | Integration |
| T-TOD-37 | Q5 | Tasks due today named `<script>alert(1)</script>` (tag `<b>x</b>`) and `O'Brien's "quoted" task` | Shown as escaped text on both pages; names read back exactly; no other data changes | Integration |
| T-TOD-38 | UC5 E2, Q11 | The task queries lose the database connection while loading `/dashboard` and `/dashboard/today` | A clear message, no stack trace. Currently a server error page: marked `xfail(strict=True)` as a recorded defect | Integration, xfail (defect) |
| T-TOD-39 | Q6 | 100 tasks due today for one user; load `/dashboard` 10 times | All 100 appear in Today; at least 7 of the 10 loads take under 3 seconds | Integration, performance |

### View all tasks (UC6) (v2)

- **Integration (`tests/test_all_tasks_view_integration.py`)**: Tests `T-ALL-01` to `T-ALL-16` executed against Flask's test client and a real MySQL database. Covers UC6 (Main flow, Al1, Al2, Al3, E1, Postconditions), US8-A1 to US8-A3, US2-A2, US2-A3, Q3, Q4, Q5, Q6, Q7, and Q11.
- **Database setup & teardown**: Drops and recreates schema tables once per test session via `flask_app.initialize_database()`, and clears `Users` (cascading to tasks and tags) before and after each test.
- **Controlled fault injection**: `T-ALL-12` patches `db.get_connection` to raise `pymysql.err.OperationalError` to simulate an unreachable database connection without taking down the server.

#### System level

- Whole-project system run: S-SYS-05 (a finished task shown as Finished) and S-SYS-06 (the All Tasks table in a browser).

#### Test cases

Each test function starts with its test ID (for example `test_t_all_01_...`), and its docstring names the ID and requirement(s). Expected results are defined before test execution.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| T-ALL-01 | US8-A1, UC6 | Single task with name, tags, start date, due date, and status (`in progress`) rendered on `/tasks` | HTTP 200; headers `["Task", "Tags", "Start", "Due", "Status", "Actions"]`; row shows task, tag, start date, due date, and `In Progress`; Edit and Finish controls are present | Integration |
| T-ALL-02 | US8-A1, US4-A1, UC6 | Task with multiple tags alongside a second task with no tags | First task shows all assigned tags; second task shows empty tag cell; tags do not leak across tasks | Integration |
| T-ALL-03 | US8-A1, UC6 | Finished task and unfinished task both present | Finished task remains listed with `Finished` status; unfinished task shows `Not Started` | Integration |
| T-ALL-04 | US8-A1, UC6 Al2 | Task with `None` start date and no tags | HTTP 200; blank cells for tags and start date; literal `"None"` does not appear in HTML; Edit and Finish controls are present | Integration |
| T-ALL-05 | US8-A1, UC6 | Tasks with varying due dates, tied due dates, and no due date | Listed in order returned by `all_tasks_for_user` (due date ascending, name tie-breaker, undated last) | Integration |
| T-ALL-06 | US8-A2, UC6 Al1 | Logged-in user with zero tasks | HTTP 200; `"You have no tasks yet."` shown; no table rows; no error | Integration |
| T-ALL-07 | US2-A2, Q4, UC6 | Two users each having tasks and tags | Each user sees only their own tasks and tags; neither user sees the other's data | Integration |
| T-ALL-08 | US2-A2, Q4, UC6 | Two users both having a task named `"Homework"` with different dates, statuses, and tags | Each user's `/tasks` table shows only their own `"Homework"` row with its own attributes | Integration |
| T-ALL-09 | US8-A1, US5-A1, UC6 | View `/tasks` when empty, insert a task in DB, view `/tasks` again | First view shows empty state; second view reflects newly inserted task (no stale caching) | Integration |
| T-ALL-10 | US2-A3, Q3, UC6 Al3 | Unauthenticated client requests `/tasks` while user has a task | HTTP 302 redirect to `/login`; task name does not appear in response body | Integration |
| T-ALL-11 | Q5, UC6 | Task name with `<script>` and SQL-like string, and tag with `<b>bold</b>` | HTTP 200; raw tags/scripts not executed or unescaped; HTML-escaped text present; task name shown safely | Integration |
| T-ALL-12 | UC6 E1, Q11 | `db.get_connection` patched to raise `pymysql.err.OperationalError` | HTTP 200; `"database error"` message shown; no `"Traceback"`; not reported as `"You have no tasks yet."`; empty rows | Integration |
| T-ALL-13 | Q6, UC6 | User with 100 tasks requests `/tasks` | HTTP 200; all 100 rows rendered; total request elapsed time under `2.0` second | Integration |
| T-ALL-14 | Q7, UC6 | 1,000 tasks for target user plus 49 other users with tasks | HTTP 200; 1,000 rows for target user rendered; `"Other user's task"` does not appear | Integration |
| T-ALL-15 | US8-A3, US6-A2, UC6 | Row contains Edit control linking to `/manage-tasks/<task>` | Edit link for the "Essay" task points to `/manage-tasks/Essay` | Integration |
| T-ALL-16 | US8-A3, US6-A3, UC6 | Row contains Finished control posting to `/finish-task` and updates status to `Finished` | Finish form posts to `/finish-task`; after submission, the task's status displays `Finished` | Integration |
| T-ALL-17 | US8-A3, UC9 | Finish a task with different `return_to` values: `all_tasks`, `dashboard`, an invalid value, and no value | HTTP 302; `all_tasks` redirects to `/tasks`; `dashboard`, invalid, and missing values redirect to `/dashboard` | Integration |
| T-ALL-18 | US8-A1, UC6 | A finished task and an unfinished task appear in the same table | Finished task displays `Finished` status and has no `Finish` button; unfinished task displays `Not Started` status and retains its `Finish` button | Integration |

### Filter all tasks by tags (UC12)

- **Integration (`tests/test_tag_filter_integration.py`)**: Tests `T-FLT-01` to `T-FLT-26` executed against Flask's test client and a real MySQL database. Covers UC12 (Main flow, Al1, Al2, Al3, Al4, E1, E2, E3, Postconditions), US13-A1 to US13-A3, US8-A1, US8-A2, US2-A2, US2-A3, Q4, Q5, Q6, and Q11.
- **What is read from the page**: the table rows, the tags offered in the search list (`data-name` of each `tag-search-row`), the tags chosen (hidden `tag` inputs inside `#tag-chips`), the filter form's method and action, and the Clear filter link.
- **Database setup & teardown**: Drops and recreates schema tables once per test session via `flask_app.initialize_database()`, and clears `Users` (cascading to tasks and tags) before and after each test. The same safety checks as the View all tasks suite run before the app is imported: every connection setting must be set in the shell, and the database name must contain `test`.
- **Controlled fault injection**: `T-FLT-22` patches `db.get_connection` to raise `pymysql.err.OperationalError` to simulate an unreachable database without taking down the server.
- **Changes made behind the app's back**: `T-FLT-16`, `T-FLT-17` and `T-FLT-18` remove a tag, or take a tag off a task, directly in the database between two requests, to cover UC12 E2.

#### System level

- Whole-project system run: S-SYS-06 (choosing and clearing tags in the browser, which runs the page's JavaScript that the integration tests cannot).

#### Test cases

Each test function starts with its test ID (for example `test_t_flt_01_...`), and its docstring names the ID and requirement(s). Expected results are defined from the requirements before execution.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| T-FLT-01 | US13-A1, UC12 main flow | Four tasks; `school` chosen, which is on two of them | HTTP 200; only those two tasks are listed | Integration |
| T-FLT-02 | US13-A1 | Several tags chosen, then two tags that are both on one task | Tasks with at least one chosen tag are listed; a task with both tags appears once | Integration |
| T-FLT-03 | US13-A1, US8-A1 | Task with three tags, start date and status, filtered by one of its tags | Task listed with all three tags and its dates and status; other tasks hidden | Integration |
| T-FLT-04 | US13-A1, US8-A1 | Finished and unfinished tasks with the chosen tag, and a finished task without it | Both tasks with the tag listed, with `Finished` and `Not Started`; the other is hidden | Integration |
| T-FLT-05 | US13-A1, US8-A1 | Filtered tasks with tied due dates and one with no due date | Order stays due date, then name, undated last | Integration |
| T-FLT-06 | US13-A1 | Tags `school` and `schoolwork` on different tasks | Each tag finds only its own task; no match on part of a name | Integration |
| T-FLT-07 | US13-A1 | `tag=SCHOOL` for a task tagged `school` | Task listed; the chosen tag is shown with its stored name `school` | Integration |
| T-FLT-08 | US13-A2, UC12 Al1 | No tag chosen, with tagged, untagged and finished tasks | Every task listed; no chips; no Clear filter link; no no-match message | Integration |
| T-FLT-09 | US13-A2 | Empty and spaces-only `tag` values in the address | Treated as no filter; every task listed; no chips | Integration |
| T-FLT-10 | US13-A3, UC12 Al3 | A tag the user has that is on no task | HTTP 200; `"No tasks match the selected tags."` shown; not `"You have no tasks yet."`; no rows; the tag stays chosen | Integration |
| T-FLT-11 | US13-A3 | After a no-match result | Filter form still shown; Clear filter link goes to `/tasks`; that address lists every task | Integration |
| T-FLT-12 | US8-A2, UC12 Al2 | User with no tasks, address has `tag=school` | HTTP 200; `"You have no tasks yet."` shown; not the no-match message; no chips | Integration |
| T-FLT-13 | US13-A2 | User with only untagged tasks | No filter box (`"Filter by tags"` absent); every task listed | Integration |
| T-FLT-14 | UC12 main flow step 3 | Several tasks and tags, plus a tag on no task | Filter is a GET form to `/tasks`; every one of the user's tags is offered once, including the unused one | Integration |
| T-FLT-15 | US13-A1, UC12 step 4 | Two tags chosen | Both come back as chips (hidden `tag` inputs); an unchosen tag does not; Clear filter link shown | Integration |
| T-FLT-16 | UC12 E2 | Filter by a tag, remove the tag in the database, request the same address | HTTP 200; every task listed; the removed tag appears nowhere on the page; not the no-match message | Integration |
| T-FLT-17 | UC12 E2, US13-A1 | A removed tag chosen together with a valid one | Valid tag still filters; only it is kept as a chip | Integration |
| T-FLT-18 | US13-A1, UC12 E2 | Filter, take the tag off one task in the database, filter again | Second result no longer lists that task (nothing cached) | Integration |
| T-FLT-19 | US2-A2, Q4 | Two users who both have a `school` tag with their own task | Each user sees only their own task when filtering by `school` | Integration |
| T-FLT-20 | US2-A2, Q4, UC12 postconditions | A tag that only another user has, put in the address by a user with tasks, and by a user with none | Ignored; the user's own tasks (if any) all listed; the other tag and task never appear; not offered | Integration |
| T-FLT-21 | US2-A3, UC12 Al4, E1 | Signed-out client requests `/tasks?tag=school` while the user has a task | HTTP 302 redirect to `/login`; task name does not appear | Integration |
| T-FLT-22 | UC12 E3, Q11 | `db.get_connection` patched to raise `pymysql.err.OperationalError`, with a tag chosen | HTTP 200; `"database error"` shown; no `"Traceback"`; neither the empty-state nor the no-match message; no rows; no filter box | Integration |
| T-FLT-23 | Q5 | Tag names `<b>bold</b>` and `say "hi"` on a task, both chosen | Escaped in the list, the chips and the row (`&lt;b&gt;` present, raw `<b>` absent); the page parses; right task listed | Integration |
| T-FLT-24 | Q5 | Address with `"><script>alert(1)</script>` and `' OR 1=1 --` as tags | HTTP 200; neither string appears in the page; every own task listed; nothing chosen | Integration |
| T-FLT-25 | UC12 postconditions | Several filters, a no-match filter, a removed-tag filter and no filter, then compare stored rows | Tasks, tags and task-tag links are identical before and after | Integration |
| T-FLT-26 | Q6, UC12 | User with 100 tasks, half tagged `even` and half `odd`; filter by `even` | HTTP 200; 50 rows, all `even`; request time under `2` seconds | Integration |

#### Unit test IDs (`tests/test_tag_filter_unit.py`)

The unit tests are reviewed, not rewritten (see Introduction). Each test function's name starts with its ID.

| ID | Test function | Checks | Level |
|---|---|---|---|
| U-FLT-01 | `test_u_flt_01_tags_of_lists_each_tag_once_alphabetically_ignoring_case` | Tags of lists each tag once alphabetically ignoring case | Unit |
| U-FLT-02 | `test_u_flt_02_tags_of_includes_extra_tags_nobody_uses` | Tags of includes extra tags nobody uses | Unit |
| U-FLT-03 | `test_u_flt_03_filter_keeps_tasks_with_at_least_one_selected_tag` | Filter keeps tasks with at least one selected tag | Unit |
| U-FLT-04 | `test_u_flt_04_filter_with_no_tags_keeps_every_task` | Filter with no tags keeps every task | Unit |
| U-FLT-05 | `test_u_flt_05_filter_ignores_letter_case_in_both_places` | Filter ignores letter case in both places | Unit |
| U-FLT-06 | `test_u_flt_06_filter_returns_nothing_when_no_task_has_the_tag` | Filter returns nothing when no task has the tag | Unit |
| U-FLT-07 | `test_u_flt_07_filter_matches_whole_tags_not_pieces_of_them` | Filter matches whole tags not pieces of them | Unit |
| U-FLT-08 | `test_u_flt_08_filter_does_not_change_the_list_it_is_given` | Filter does not change the list it is given | Unit |
| U-FLT-09 | `test_u_flt_09_page_shows_every_task_and_every_tag_when_nothing_is_selected` | Page shows every task and every tag when nothing is selected | Unit |
| U-FLT-10 | `test_u_flt_10_page_shows_only_tasks_with_the_selected_tag` | Page shows only tasks with the selected tag | Unit |
| U-FLT-11 | `test_u_flt_11_page_shows_tasks_with_any_of_several_selected_tags` | Page shows tasks with any of several selected tags | Unit |
| U-FLT-12 | `test_u_flt_12_page_shows_the_selected_tags_as_chips_and_offers_to_clear` | Page shows the selected tags as chips and offers to clear | Unit |
| U-FLT-13 | `test_u_flt_13_page_ignores_a_selected_tag_the_user_does_not_have` | Page ignores a selected tag the user does not have | Unit |
| U-FLT-14 | `test_u_flt_14_page_ignores_only_the_unknown_tag_when_others_are_valid` | Page ignores only the unknown tag when others are valid | Unit |
| U-FLT-15 | `test_u_flt_15_page_says_nothing_matches_when_a_tag_is_on_no_task` | Page says nothing matches when a tag is on no task | Unit |
| U-FLT-16 | `test_u_flt_16_page_offers_a_tag_that_no_task_uses_any_more` | Page offers a tag that no task uses any more | Unit |
| U-FLT-17 | `test_u_flt_17_page_for_a_user_without_tasks_shows_the_empty_message_and_no_filter` | Page for a user without tasks shows the empty message and no filter | Unit |
| U-FLT-18 | `test_u_flt_18_page_with_tasks_but_no_tags_has_no_filter_box` | Page with tasks but no tags has no filter box | Unit |
| U-FLT-19 | `test_u_flt_19_page_shows_tag_names_as_text_not_markup` | Page shows tag names as text not markup | Unit |
| U-FLT-20 | `test_u_flt_20_page_shows_an_error_and_no_filter_when_the_database_fails` | Page shows an error and no filter when the database fails | Unit |
| U-FLT-21 | `test_u_flt_21_page_redirects_to_login_when_logged_out` | Page redirects to login when logged out | Unit |
| U-FLT-22 | `test_u_flt_22_page_has_a_tag_search_box_with_a_hidden_list_of_tags` | Page has a tag search box with a hidden list of tags | Unit |

### Add task on the Edit Task page (issue #23)

- Unit: the dev's 14 mocked tests, run and recorded as given. They are reviewed, not rewritten. The table "What the unit tests already cover" below shows what each one checks and what is left for integration.
- Integration: the add form submitted through Flask's test client against a real MySQL test database. Tests T-ADD-01 to T-ADD-30 cover US5-A1 to US5-A6, US4-A1 to US4-A3 (as far as the add form reaches them), US15-A2, UC3 exceptions E1 to E5, UC8 E1 and Q5 (hostile input). Saved data is checked with a direct database query, not only through the pages.
- System: a short manual pass in the browser (S-ADD-01 to S-ADD-03) for the parts a test client cannot judge: the page layout, the wording of messages, and a stopped database (Q9, Q11, UC3 E6).
- Access: T-ADD-22 (a logged-out visitor is refused).

#### System level

- S-ADD-01 to S-ADD-03 below, and S-SYS-02 in the whole-project system run.

#### What the unit tests already cover

The 14 unit tests are, in order: tag parsing; add() passing every value on; add() turning a duplicate-key error into the Update message; the insert's statements and bound values; the insert's rollback; the form's defaults; the form's required-field messages; the form's date and date-order checks; the form's status, name-length and tag-length limits; the route's success path; the route's duplicate message; the route's database-error message; the route's handling of invalid input and escaping; and the route's refusal when logged out or without the security token.

| Behaviour | Unit tests | What integration adds |
|---|---|---|
| Required fields and their messages (US5-A2) | required-field messages | The page and the database show nothing saved (T-ADD-02 to 04) |
| Date format and date order (US5-A3, A5) | date checks | Dates outside what the database can store, and the stored value (T-ADD-05, 06, 09, 10) |
| Status choices and default (US5-A6, US15-A2) | form defaults, limits | The real database accepts the value stored (T-ADD-12 to 14) |
| Tag parsing and the 25-character limit (UC3 E4, UC8 E1) | tag parsing, limits | Real tag rows, per-user lists and letter case (T-ADD-15 to 18, 29) |
| Duplicate name message (US5-A4) | duplicate-key message, route message | The real per-user key, and the same name for a second user (T-ADD-07, 08) |
| Saved under the signed-in user, trimmed name (US5-A1) | route success | The row in the database (T-ADD-01) |
| Bound values, hostile input (Q5) | insert statements | A real database with hostile text (T-ADD-19) |
| Rollback | insert rollback | A real database after a failed tag step (T-ADD-20, 30) |
| Database error message (UC3 E6) | route database-error message | A real failed connection and a stopped database (T-ADD-25, S-ADD-02) |
| Logged out, security token (US2-A3, Q3) | route refusal | The page request too, and what the user sees (T-ADD-22) |
| Escaped output, typed values kept | route invalid input | A real page in the browser (S-ADD-01) |
| The form posts to /add | route invalid input | A submission of the rendered form's own fields (T-ADD-23) |

Not covered by the unit tests at all: a name with trailing spaces near the length limit (T-ADD-24), other users' data (T-ADD-08, 16), and the rest of the page after an add (T-ADD-21, 26).

#### Test cases

Each test function's name starts with its ID (for example test_t_add_05_...), and its docstring names the requirement. Expected results are decided from the requirements before any test is run.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| U-ADD-01 | US4, US5, UC3 | Parse tags trims drops blanks and repeats (`test_u_add_01_parse_tags_trims_drops_blanks_and_repeats`) | Passes | Unit (dev) |
| U-ADD-02 | US4, US5, UC3 | Add passes every value to the insert (`test_u_add_02_add_passes_every_value_to_the_insert`) | Passes | Unit (dev) |
| U-ADD-03 | US4, US5, UC3 | Add turns a duplicate key error into a message pointing to update (`test_u_add_03_add_turns_a_duplicate_key_error_into_a_message_pointing_to_update`) | Passes | Unit (dev) |
| U-ADD-04 | US4, US5, UC3 | Insert task runs task then tag statements with bound parameters (`test_u_add_04_insert_task_runs_task_then_tag_statements_with_bound_parameters`) | Passes | Unit (dev) |
| U-ADD-05 | US4, US5, UC3 | Insert task rolls back and closes when a statement fails (`test_u_add_05_insert_task_rolls_back_and_closes_when_a_statement_fails`) | Passes | Unit (dev) |
| U-ADD-06 | US4, US5, UC3 | Form accepts name and due date and fills the defaults (`test_u_add_06_form_accepts_name_and_due_date_and_fills_the_defaults`) | Passes | Unit (dev) |
| U-ADD-07 | US4, US5, UC3 | Form names the missing required field (`test_u_add_07_form_names_the_missing_required_field`) | Passes | Unit (dev) |
| U-ADD-08 | US4, US5, UC3 | Form checks the date format and that due is not before start (`test_u_add_08_form_checks_the_date_format_and_that_due_is_not_before_start`) | Passes | Unit (dev) |
| U-ADD-09 | US4, US5, UC3 | Form limits status name length and tag length (`test_u_add_09_form_limits_status_name_length_and_tag_length`) | Passes | Unit (dev) |
| U-ADD-10 | US4, US5, UC3 | Route adds the task for the logged in user and redirects (`test_u_add_10_route_adds_the_task_for_the_logged_in_user_and_redirects`) | Passes | Unit (dev) |
| U-ADD-11 | US4, US5, UC3 | Route shows the duplicate name message on the page (`test_u_add_11_route_shows_the_duplicate_name_message_on_the_page`) | Passes | Unit (dev) |
| U-ADD-12 | US4, US5, UC3 | Route shows a database error message instead of crashing (`test_u_add_12_route_shows_a_database_error_message_instead_of_crashing`) | Passes | Unit (dev) |
| U-ADD-13 | US4, US5, UC3 | Route does not call add for invalid input and escapes what it echoes (`test_u_add_13_route_does_not_call_add_for_invalid_input_and_escapes_what_it_echoes`) | Passes | Unit (dev) |
| U-ADD-14 | US4, US5, UC3 | Route is refused when logged out or without a csrf token (`test_u_add_14_route_is_refused_when_logged_out_or_without_a_csrf_token`) | Passes | Unit (dev) |
| T-ADD-01 | US5-A1, UC3 | Submit a name and a due date, using the field names the rendered page uses | Confirmation shown on Manage Tasks; exactly one new row under this user's id (checked in the database); the stored due date is the date typed | Integration |
| T-ADD-02 | US5-A2, UC3 E1 | Submit with the name missing | Nothing saved; the message says the name is required | Integration |
| T-ADD-03 | US5-A2, UC3 E1 | Submit with the due date missing | Nothing saved; the message says the due date is required | Integration |
| T-ADD-04 | US5-A2 | Submit a name of only spaces | Treated as missing; nothing saved | Integration |
| T-ADD-05 | US5-A3, UC3 E2 | Start date later than the due date | Rejected with a message; nothing saved | Integration |
| T-ADD-06 | US5-A3 | Start date equal to the due date | Accepted (boundary) | Integration, boundary |
| T-ADD-07 | US5-A4, UC3 E3 | Add a task whose name the user already has | Rejected with a message pointing to Update; the original row unchanged | Integration |
| T-ADD-08 | US2-A2 | Same task name for a second user | Accepted; the first user's task unchanged | Integration |
| T-ADD-09 | US5-A5, UC3 E5 | One badly formatted due date and one badly formatted start date | Each rejected with a message that says the format is YYYY-MM-DD; nothing saved | Integration |
| T-ADD-10 | US5-A5 | A well-formed but impossible date (2026-02-30), and a date outside what the database can store (0001-01-01) | Rejected or handled with a message; no server error page; nothing half-saved | Integration, boundary |
| T-ADD-11 | UC3 Al1 | Add with a start date, then with the start date left empty as a browser sends it (an empty value) | Both saved; the start date is empty when none was given | Integration |
| T-ADD-12 | US5-A6, US15-A2, UC3 Al3 | Add with the status "not started", then "in progress" | Each saved with the chosen status (checked in the database) | Integration |
| T-ADD-13 | US5-A6 | Add with no status sent | Saved as "not started" | Integration |
| T-ADD-14 | US5-A6, US15-A2 | Check the page's status choices, then post a status of "finished" directly | The page offers only "not started" and "in progress"; a posted "finished" is rejected, not saved | Integration |
| T-ADD-15 | US4-A1, UC3 Al2 | Add with one tag, then with several | The tags are saved and linked to that task only, and exist in this user's tag list (checked in the database) | Integration |
| T-ADD-16 | US4-A2, UC8 | Add with a tag name the user does not have yet, then with one they already have | A new tag joins this user's list once; an existing tag is reused, not duplicated; another user's list is unchanged | Integration |
| T-ADD-17 | UC3 E4 | A tag of 25 characters, then 26 | 25 accepted; 26 rejected with a message; nothing saved in the 26 case | Integration, boundary |
| T-ADD-18 | UC8 E1 | Tags typed as an empty field, as "work,, ,home", and as only commas | No empty tag is added; the task is saved with only the real tags | Integration |
| T-ADD-19 | Q5 | Names and tags with quotes, SQL fragments and markup | Saved as plain text or rejected; no other data changes; no crash; markup is shown as text, not run | Integration |
| T-ADD-20 | UC3 postcondition | A valid task with an invalid tag (26 characters) | The whole add is rejected; no task row and no tag saved | Integration |
| T-ADD-21 | Page integration | Make an add that succeeds and one that fails, then open the page | The update and delete forms are still shown and empty; the add does not change them | Integration |
| T-ADD-22 | US2-A3, Q3 | Request the page and post to the add route while logged out | Both refused and redirected to login; nothing saved | Integration |
| T-ADD-23 | UC3 main flow | Open the Manage Tasks page, read where the add form posts and the field names it uses, then submit exactly that | The submission reaches the add handling and saves | Integration |
| T-ADD-24 | US5 (item is VARCHAR(255)) | A task name of 255 characters, then 256, and one with trailing spaces | 255 accepted; 256 rejected with a message, not a server error; record how trailing spaces are counted | Integration, boundary |
| T-ADD-25 | UC3 E6, Q11 | Make the database call fail (wrong database password in the test environment), then submit | A clear message that nothing was saved, no stack trace, and what was typed is still in the form. S-ADD-02 repeats this by hand | Integration |
| T-ADD-26 | UC3, Page integration | Post to the add route with only the update form's field names | Rejected with the required-field messages; nothing saved | Integration |
| T-ADD-27 | US5-A1 to A5 | Whether an older add form is still on the index page | Not applicable: all add, update and delete forms are on Manage Tasks | Not applicable |
| T-ADD-29 | US4-A2 | Tags "work, Work" in one add, then "WORK" in a second task for the same user | One tag "work" in the user's list, linked to both tasks; no error (depends on the database's case handling, recorded with the environment) | Integration |
| T-ADD-30 | UC3 postcondition | In the test database only, remove the TaskTags table, then add a task with a tag | A database error message; no task row and no tag row remain. Setup recreates the table afterwards | Integration |
| S-ADD-01 | US3-A2, A3, Q9 | Open the page in a browser, signed in and signed out | Same base layout and navigation as the other pages; navigation shows protected pages only when signed in; add, update and delete forms are clearly separate; every error message says what to fix; typed values stay after a failed add | System (manual) |
| S-ADD-02 | UC3 E6, Q11 | Stop the database, then submit the form | A clear error message, no stack trace, nothing corrupted | System (manual) |
| S-ADD-03 | US3-A1 | A person who has not seen the app adds a task using only the page | Done without help | System (manual) |

Overlap with the unit tests: T-ADD-02 to 06, 09, 14 and 17 repeat checks the unit tests already make on the form alone. They stay as end-to-end checks, through the page and a real session, with the database showing nothing was saved. Each runs with one or two inputs, not the full list of variants the unit tests use.

Assumptions behind the expected results, awaiting Product Owner confirmation:
1. A task added with no status gets "not started". US5-A6 does not say, but the form and the table both default to it.
2. "Finished" is not allowed when adding. The form offers only the other two statuses, which matches US5-A6 and US15-A2.
3. Duplicate task names and tag names are compared the way the database compares them. On the tester's service, letter case is ignored, so "Report" and "report" collide. The team's service may differ (see environment), so T-ADD-07 uses an exact duplicate only.
4. The add form and the update form use the same per-user tag list, which the Tags table gives by design (UC8). The update form's tag handling is not written yet.

### Automatic database cleanup (issue #24)

#### Integration testing

All tests will run against a real MySQL test database. The tests will verify the interaction between the stored procedure, scheduled event, and database tables.

The following areas are covered:

**1. Stored procedure creation**
- Verify that the `remove_old_finished_tasks`  My SQL PROCEDURE is successfully created.
- Verify that it is registered as a stored procedure in the current database.
- Verify that it removes finished tasks whose completion timestamps are more than six months old.
- Verify that it also removes the corresponding `TaskTags` relationships.
- Verify that it retains tasks finished within the last six months.
- Verify that it does not delete unfinished tasks, regardless of their age.
- Verify that it retains tag records after deleting old tasks.
- Verify that the procedure can be executed without leaving incomplete or inconsistent database changes if an SQL error occurs.

**2. Scheduled event creation and configuration**
- Verify that the `remove_old_finished_tasks_daily` event is successfully created.
- Verify that the event is enabled.
- Verify that the event is configured as a recurring event with an interval of one day.
- Verify that the event invokes the `remove_old_finished_tasks()` stored procedure.
- Verify that the MySQL Event Scheduler is enabled.
- Verify that calling the event-creation function more than once does not reset the schedule of an existing event.

**3. Automatic event execution**
- Create test data containing a finished task with a completion timestamp older than six months.
- Create a temporary test event that invokes the cleanup procedure every second.
- Verify that the scheduled event executes automatically without manually calling the stored procedure.
- Verify that the expired task is eventually deleted.
- Verify that the event can be removed after testing and that the test data is cleaned up.

**4. Database integrity**
- Verify that deleting an expired task also deletes its associated `TaskTags` records.
- Verify that unrelated tasks and tag records remain unchanged.
- Verify that the cleanup procedure handles multiple eligible tasks correctly.
- Verify that the cleanup operation does not leave orphaned task-tag relationships.

#### System level

- None: the cleanup runs inside MySQL on a schedule and has no screen. A browser cannot show it within a test session.

#### Test cases

The test file is `tests/test_db_cleanup_integration.py`. Each test function's name starts with its ID. The cases cover the areas listed under "Scope: what is covered".

| ID | Test function | Checks | Level |
|---|---|---|---|
| T-CLEANUP-01 | `test_t_cleanup_01_procedure_is_created` | Stored procedure is created and registered in the current database | Integration |
| T-CLEANUP-02 | `test_t_cleanup_02_event_is_created_and_enabled` | Daily event is created and enabled | Integration |
| T-CLEANUP-03 | `test_t_cleanup_03_event_runs_every_24_hours` | Event is configured to run every 24 hours | Integration |
| T-CLEANUP-04 | `test_t_cleanup_04_event_scheduler_is_enabled` | MySQL Event Scheduler is enabled | Integration |
| T-CLEANUP-05 | `test_t_cleanup_05_creating_event_twice_does_not_reset_schedule` | Creating the event twice does not reset its schedule | Integration |
| T-CLEANUP-06 | `test_t_cleanup_06_event_automatically_executes_procedure` | A temporary one-second event runs the procedure on its own and the expired task is deleted | Integration |
| T-CLEANUP-07 | `test_t_cleanup_07_event_calls_correct_procedure` | Event invokes `remove_old_finished_tasks()` | Integration |
| T-CLEANUP-08 | `test_t_cleanup_08_retains_tasks_finished_within_six_months` | Tasks finished within the last six months are kept | Integration |
| T-CLEANUP-09 | `test_t_cleanup_09_retains_old_unfinished_tasks` | Unfinished tasks are kept, whatever their age | Integration |
| T-CLEANUP-10 | `test_t_cleanup_10_retains_tags_after_deleting_old_tasks` | Tag records are kept after old tasks are deleted | Integration |

### Next Task suggestion (issue #26)

- Integration (`tests/test_next_dashboard_integration.py`, T-NEXT-01 to T-NEXT-18): `next_for_user()` and the Dashboard against the real MySQL database through `get_connection()` and Flask's test client, with nothing mocked. Covers US9-A1 to A4, UC11 main flow, Al1, E1 and its postconditions, US2-A2, US2-A3, and the suggestion's Edit and Finished controls (UC9 Al1).
- Unit: none. `next_for_user()` is a short sort over the user's tasks, and the integration tests cover each of its ordering rules on real rows.

#### System level

- Whole-project system run: S-SYS-03 (the Next Task section with real tasks) and S-SYS-05 (Finished on the suggestion).

#### Test cases

Each test function's name starts with its ID.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| T-NEXT-01 | UC11 | Connect through the app's connection | Connected to the configured database | Integration |
| T-NEXT-02 | US9-A1 | Several unfinished tasks with different due dates | The earliest due date is suggested | Integration |
| T-NEXT-03 | US9-A1 | An overdue task and a future task | The overdue task is suggested | Integration |
| T-NEXT-04 | US9-A2 | Same due date, different start dates | The earlier start date wins | Integration |
| T-NEXT-05 | US9-A2 | Same due and start dates | Alphabetical by name | Integration |
| T-NEXT-06 | US9-A2 | Same due date, one task with no start date | The task with no start date comes last | Integration |
| T-NEXT-07 | US9-A2 | One task with no due date and one with a due date | The task with no due date comes last | Integration |
| T-NEXT-08 | US9-A2 | Only an undated task | That task is suggested | Integration |
| T-NEXT-09 | US9-A3 | A finished task with the earliest due date | Never suggested | Integration |
| T-NEXT-10 | US9-A4 | No unfinished tasks | `None` returned | Integration |
| T-NEXT-11 | US2-A2, Q4 | Another user has an earlier task | Only this user's tasks are considered | Integration |
| T-NEXT-12 | US9-A1, UC11 | Dashboard with a suggestion | Name, dates, status and tags shown in the Next section | Integration |
| T-NEXT-13 | US9-A4, UC11 Al1 | Dashboard with nothing to do | The "all caught up" message, not an error | Integration |
| T-NEXT-14 | US2-A3, UC11 E1 | Dashboard while logged out | Redirected to login | Integration |
| T-NEXT-15 | UC9 Al1, US15-A1 | Press Finished on the suggestion | The task is finished in MySQL and the next one is suggested | Integration |
| T-NEXT-16 | UC11 postconditions | View the Dashboard | Stored tasks unchanged | Integration |
| T-NEXT-17 | US6-A2 | Follow the suggestion's Edit link | Opens that task's Edit page | Integration |
| T-NEXT-18 | US9-A2 | Suggested task with no due date | Shown with a clear "No due date" label | Integration |

### Update a task (issue #27)

- Unit (`tests/test_update_unit.py`, U-UPD-01 to U-UPD-26, and `tests/test_update_task.py`, U-UPD-27 to U-UPD-38): the forms on both pages, pre-filling, CSRF tokens, validation messages, the read-only name on the Edit page, the done date, tags, autocomplete data and its escaping, and the route's handling of a failed or broken database call, all with the database mocked.
- Integration (`tests/test_update_integration.py`, T-UPD-01 to T-UPD-18): forms submitted through Flask's test client and the results checked in the real MySQL database, nothing mocked. Covers US11-A1 to A4, UC7 main flow, Al1 to Al3, E1 to E3 and its postconditions, US15-A3, UC9 main flow, US2-A2, US2-A3, Q4 and Q5.
- Unit (`tests/test_update_bug_fix.py`, T-UPD-DATA-01 to T-UPD-DATA-07, by Ayesha Siddique with the issue #63 fix): `prepare_update_task_data()` (formats, blank dates, finished date, tasks kept separate, an empty list) and the Manage Tasks page receiving that data, with the database mocked. Their IDs start with `T-` although they are mocked, as written by the developer.
- Integration (`tests/test_update_prefill_integration.py`, T-UPD-19 to T-UPD-27): the issue #63 fix for the problem found in S-SYS-04. Manage Tasks and the Edit page hand each task's current values to the page's script in a JSON block (`update-task-data`), which fills in the Update form when a task is chosen. The test client cannot run the script, so these tests check that block against the real database (every field, blank optional fields, only the signed-in user's tasks, hostile names kept inside the block) and then post the form exactly as the filled-in browser form would, checking that changing one field keeps the others and that clearing a field on purpose still clears it.

#### System level

- Whole-project system run: S-SYS-04 (Edit from the Dashboard and from Manage Tasks, with the new values shown everywhere). The Manage Tasks step should be repeated by a person once the issue #63 fix is merged, because only a browser runs the script that fills in the form.

#### Test cases

Each test function's name starts with its ID.

| ID | Req | Checks | Level |
|---|---|---|---|
| U-UPD-01 | UC7 step 1 | Manage Tasks shows the Update form | Unit |
| U-UPD-02 | Q3 | The Update form has a CSRF token | Unit |
| U-UPD-03 | UC7 | Manage Tasks passes the user's task names to autocomplete | Unit |
| U-UPD-04 | UC7 Al1 | A task's Edit page shows the update form | Unit |
| U-UPD-05 | UC7 Al1, US6-A2 | The Edit page is pre-filled with the task's values | Unit |
| U-UPD-06 | Q3 | The Edit page's form has a CSRF token | Unit |
| U-UPD-07 | US11-A2, UC7 E1 | A task that does not exist cannot be opened | Unit |
| U-UPD-08 | US11-A1 | A valid update succeeds from either page | Unit |
| U-UPD-09 | US15-A3, UC9 | A finished task is saved with its finished date | Unit |
| U-UPD-10 | US11-A1 | A task can be updated with no start date | Unit |
| U-UPD-11 | US11-A3, UC7 E2, E3, UC8 E1 | Invalid data (no due date, due before start, finished date without finished status, long tag) is refused | Unit |
| U-UPD-12 | UC9 | Finished without a date is allowed; the database supplies it | Unit |
| U-UPD-13 | UC7 E3 | The Edit page refuses a missing due date | Unit |
| U-UPD-14 | US11-A2, US2-A2 | A typed name must belong to the user | Unit |
| U-UPD-15 | UC7 | The name cannot be changed on the Edit page | Unit |
| U-UPD-16 | US2-A2, Q4 | Another user's task cannot be opened | Unit |
| U-UPD-17 | UC7 E4 | A failed database update is reported | Unit |
| U-UPD-18 | UC7 E4, Q11 | A database exception is handled without a crash | Unit |
| U-UPD-19 | Q3 | An update with no CSRF token is refused | Unit |
| U-UPD-20 | Q3 | An update with an invalid CSRF token is refused | Unit |
| U-UPD-21 | US4-A1 | Several tags are parsed and saved | Unit |
| U-UPD-22 | UC8 | The Update form offers the user's tags | Unit |
| U-UPD-23 | UC7 | The Update form offers the user's task names | Unit |
| U-UPD-24 | UC8 | The Add form offers the user's tags | Unit |
| U-UPD-25 | UC7 Al2 | Cancel on the Edit page links to Manage Tasks | Unit |
| U-UPD-26 | UC7 Al2 | Manage Tasks loads after Cancel | Unit |
| U-UPD-27 | UC7 E3 | No due date says it is required, on both pages | Unit |
| U-UPD-28 | Q9 | Each form error is shown once | Unit |
| U-UPD-29 | UC7 | The name box is read-only on the Edit page | Unit |
| U-UPD-30 | UC7 step 2 | The name box is editable on Manage Tasks | Unit |
| U-UPD-31 | US5-A5 | A badly formatted due date is refused | Unit |
| U-UPD-32 | UC7 E3 | A task name is required | Unit |
| U-UPD-33 | UC7 | A name longer than 255 characters is refused | Unit, boundary |
| U-UPD-34 | US15-A3 | Reopening a finished task clears the done date | Unit |
| U-UPD-35 | US2-A3, UC7 Al3 | Updating from Manage Tasks requires login | Unit |
| U-UPD-36 | US2-A2, Q4 | Autocomplete uses only the user's tasks and tags | Unit |
| U-UPD-37 | Q5 | Autocomplete data escapes hostile names and tags | Unit |
| U-UPD-38 | US2-A2, Q4 | The tag query returns only the user's tags | Unit |

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| T-UPD-01 | US11-A1, UC7 | Valid update on Manage Tasks | New dates and status saved; confirmation shown | Integration |
| T-UPD-02 | US11-A1, UC7 Al1 | Valid update on a task's Edit page | Saved; returns to Manage Tasks | Integration |
| T-UPD-03 | UC7 Al1, US6-A2 | Open the Edit page | Shows the saved values and posts back to the Edit route | Integration |
| T-UPD-04 | UC7 | Read the real form off the Edit page, change the due date, post it where it points | Saved | Integration |
| T-UPD-05 | US4-A1, US4-A2 | Change the tags | The task's tags become exactly the new list; an existing tag is reused, not duplicated | Integration |
| T-UPD-06 | US4-A1 | Clear the tags field | The task's tags are removed | Integration |
| T-UPD-07 | US11-A4 | Change one task's tags | The user's other tasks keep theirs | Integration |
| T-UPD-08 | UC9, US15-A1 | Finished without a date | The current time is recorded as the done date | Integration |
| T-UPD-09 | UC9 step 2 | Finished with a date | That date is saved | Integration |
| T-UPD-10 | US15-A3 | Reopen a finished task | The done date is cleared | Integration |
| T-UPD-11 | US11-A3, UC7 E2, E3 | Invalid updates | A message each time; the task and its tags unchanged | Integration |
| T-UPD-12 | US11-A2, UC7 E1 | A name that does not exist | Nothing created | Integration |
| T-UPD-13 | US11-A4, US2-A2, Q4 | Update another user's task from Manage Tasks | Refused; that task unchanged | Integration |
| T-UPD-14 | US2-A2, Q4 | Open or post another user's task on the Edit page | Refused; that task unchanged | Integration |
| T-UPD-15 | US11-A4 | Post a different name to a task's Edit page | Refused; neither task changes | Integration |
| T-UPD-16 | US2-A3, UC7 Al3 | Logged-out visitor opens or posts | Refused and redirected | Integration |
| T-UPD-17 | Q5 | Names with quotes, markup and SQL-like text | Only that task changes | Integration |
| T-UPD-18 | UC7 Al2 | Cancel Update on the Edit page | Plain Manage Tasks, every update field empty, form posts to `/manage-tasks`; nothing saved | Integration |
| T-UPD-19 | US11-A1, UC7 step 2 | Manage Tasks with a task that has tags, a status and a start date, and a finished task | The page's update data holds each task's tags, status (form format, for example `in_progress`), start, due and finished dates as `YYYY-MM-DD` | Integration |
| T-UPD-20 | US8-A1, UC7 step 2 | A task with no tags, no start date and no finished date | Those values are blank strings, not "None"; the page loads | Integration |
| T-UPD-21 | US2-A2, Q4 | A second user with a task of the same name (different values) and another private task | Only the signed-in user's tasks and values are in the data; none of the other user's names, tags or dates appear | Integration |
| T-UPD-22 | Q5 | A task named `</script><script>alert(1)</script>` with the tag `<b>x</b>` | The data block contains no raw `<` or `>`, and the name and tag read back exactly | Integration |
| T-UPD-23 | UC7 Al1 | The same task on Manage Tasks and on its Edit page | Both pages hand over identical values | Integration |
| T-UPD-24 | US11-A1, UC7, S-SYS-04 | Choose a task, change only its due date, save | Only the due date changes; tags, status and start date are kept; confirmation shown | Integration |
| T-UPD-25 | US15-A3, UC7 | Change only the status | Status changes; tags and dates are kept | Integration |
| T-UPD-26 | US4-A3, US11-A1 | Empty the tags box and the start date on purpose | Tags and start date are removed; due date and status are kept | Integration |
| T-UPD-27 | US11-A1 | Update a task, then reload Manage Tasks | The data holds the new values, so a second change starts from the saved task | Integration |

### Delete a task (UC10)

- **Integration (`tests/test_delete_integration.py`)**: Tests `T-DEL-01` to `T-DEL-28` executed against Flask's test client and a real MySQL database. Covers UC10 (Main flow, Al1, Al2, E1, E2, Postconditions), US10-A1 to US10-A3, US2-A2, US2-A3, Q3, Q4, Q5, and Q11.
- **Pages checked after a delete**: Manage Tasks (confirmation message), All Tasks (`/tasks`) and the Dashboard (`/dashboard`).
- **Database setup & teardown**: Drops and recreates the schema tables once per test session via `flask_app.initialize_database()`, and clears `Users` (cascading to tasks and tags) before and after each test.
- **Controlled fault injection**: `T-DEL-26` patches `db.get_connection` to raise `pymysql.err.OperationalError` (server unreachable). `T-DEL-27` wraps a real connection so the `DELETE` statement itself fails (connection lost mid-statement), then checks that the task and its tag links are still in the database.
- **Safety guard**: The suite refuses to run unless every connection setting is exported and `SE101_DB_NAME` contains `"test"`.

#### System level

- Whole-project system run: S-SYS-07 (delete a task in the browser and check it is gone from every page).

#### Test cases

Each test function starts with its test ID (for example `test_t_del_01_...`), and its docstring names the ID and requirement(s). Expected results are defined before test execution.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| T-DEL-01 | US10-A1, UC10 steps 4-5 | Post an existing task's name to `/delete` | HTTP 302 to `/manage-tasks`; no row left for that task in the database; Manage Tasks then shows `Task deleted successfully!` | Integration |
| T-DEL-02 | US10-A1, UC10 postcondition | Two tasks on `/tasks`; delete one | The deleted task no longer appears on All Tasks; the other still does | Integration |
| T-DEL-03 | US10-A1 | Task due today shows on `/dashboard`; delete it | Task shown on the Dashboard before the delete and not after | Integration |
| T-DEL-04 | US10-A1 | Tasks with status `finished`, `in progress` and `not started`; delete the first two | Both deleted whatever their status; the `not started` task remains | Integration |
| T-DEL-05 | US10-A1 | Three tasks, two sharing a tag; delete one | Only the named task is gone; the others keep their status, due date and tag links | Integration |
| T-DEL-06 | US10-A1, UC10 postcondition | Task with two tags, and a second task sharing one of them; delete the first | No `TaskTags` rows remain for the deleted task; the second task keeps its tag | Integration |
| T-DEL-07 | US10-A1 | Post `"  Essay  "` for a task named `Essay` | Surrounding spaces ignored; HTTP 302; task deleted | Integration |
| T-DEL-08 | US10-A1 | Delete a task with a tag, then insert a task with the same name | The name is free again; the new task has no tag links (none come back) | Integration |
| T-DEL-09 | US10-A2, UC10 E1 | Post a name the user does not have | HTTP 200 (page shown again); message says the task `does not exist` and names it; no success message; user's task and tags unchanged | Integration |
| T-DEL-10 | UC10 E1 | Delete the same task twice | First post gives HTTP 302; second gives HTTP 200 with the `does not exist` message | Integration |
| T-DEL-11 | US10-A2 | Post a missing, empty and spaces-only name | HTTP 200 each time; `Task name is required.` shown; nothing deleted | Integration |
| T-DEL-12 | US10-A2 | Post a 256-character name, then a 255-character name that exists | 256 refused and the task stays; 255 deletes the task (limit matches the `item` column) | Integration |
| T-DEL-13 | US10-A3, US2-A2, Q4 | Two users both have `Homework` with different tags, status and due date; one deletes theirs | The other user's `Homework` is intact: same tag, status and due date | Integration |
| T-DEL-14 | US10-A3, US2-A2, Q4 | A name that only another user has | `does not exist` shown; the other user's task and tag are untouched | Integration |
| T-DEL-15 | US10-A3 | 3 users with 4 tasks each (12 rows); one user deletes one task | 11 rows remain in the whole table; the other two users still have all 4 tasks | Integration |
| T-DEL-16 | UC10 Al2, US2-A3, Q3 | Logged-out client posts to `/delete` while the user has a task | HTTP 302 to `/login`; task still in the database | Integration |
| T-DEL-17 | Q3 | CSRF protection turned on: post without a token, then with the token from the rendered form | Post without token deletes nothing and shows no success message; post with the form's token gives HTTP 302 and deletes the task | Integration |
| T-DEL-18 | UC10 step 1 | Read the Delete Task section of Manage Tasks | Form has `method="post"`, `action="/delete"` and a `task_delete` field; posting that field deletes the task | Integration |
| T-DEL-19 | UC10 Al1 | Open Manage Tasks (also with `?item=` in the URL) and All Tasks without submitting | Task and tag links unchanged | Integration |
| T-DEL-20 | Q3 | `GET /delete?task_delete=Homework` | HTTP 405; task unchanged (a link or image cannot delete) | Integration |
| T-DEL-21 | UC10 E1 | Failed delete, then read the page | The Add, Update and Delete Task sections are all still shown | Integration |
| T-DEL-22 | Q5 | Task named `x'); DROP TABLE ToDoData;--` plus a second task; delete the first | HTTP 302; only that task deleted; table and second task still there | Integration |
| T-DEL-23 | Q5 | Post `%`, `Home%`, `' OR '1'='1` and a name with `OR user_id = user_id --` | Each gives `does not exist`; no task deleted | Integration |
| T-DEL-24 | Q5 | Post `<script>alert(1)</script>` for a task that does not exist | HTTP 200; raw script tag not in the page; `&lt;script&gt;` shown | Integration |
| T-DEL-25 | Q5, US10-A1 | Tasks named with markup, quotes and non-ASCII text (`<b>bold</b>`, `O'Brien's "report"`, `Café ☕ 日本語`) | Each deletes like any other name | Integration |
| T-DEL-26 | UC10 E2, Q11 | `db.get_connection` patched to raise `OperationalError` | HTTP 200; `Database error encountered. Nothing was deleted.` shown; no `Traceback`; no success message; not reported as `does not exist`; task and tags still there once the database is back | Integration |
| T-DEL-27 | UC10 E2 | Real connection whose `DELETE` raises `OperationalError` (connection lost mid-statement) | HTTP 200; database error message shown; task and its tag links still in the database | Integration |
| T-DEL-28 | UC10 step 2, US10-A1 | Delete Task form carries a confirmation step (for example a JavaScript `confirm(`) | The Delete Task form asks the user to confirm before it is sent (`manage.html` calls `confirm(` after checking the name) | Integration |

#### Unit test IDs (`tests/test_delete_unit.py`)

The unit tests are not repeated in this plan (see Introduction). Each test function's name starts with its ID.

| ID | Test function | Checks | Level |
|---|---|---|---|
| U-DEL-01 | `test_u_del_01_delete_passes_the_user_and_name_to_the_database_layer` | Delete passes the user and name to the database layer | Unit |
| U-DEL-02 | `test_u_del_02_delete_turns_a_missing_task_into_a_message_pointing_to_add` | Delete turns a missing task into a message pointing to add | Unit |
| U-DEL-03 | `test_u_del_03_delete_task_removes_only_that_users_task_with_bound_parameters` | Delete task removes only that users task with bound parameters | Unit |
| U-DEL-04 | `test_u_del_04_delete_task_reports_false_when_the_user_has_no_such_task` | Delete task reports false when the user has no such task | Unit |
| U-DEL-05 | `test_u_del_05_delete_task_rolls_back_and_closes_when_the_statement_fails` | Delete task rolls back and closes when the statement fails | Unit |
| U-DEL-06 | `test_u_del_06_form_accepts_a_task_name` | Form accepts a task name | Unit |
| U-DEL-07 | `test_u_del_07_form_names_the_missing_task_name` | Form names the missing task name | Unit |
| U-DEL-08 | `test_u_del_08_form_limits_the_name_to_255_characters` | Form limits the name to 255 characters | Unit |
| U-DEL-09 | `test_u_del_09_route_deletes_the_task_for_the_logged_in_user_and_redirects` | Route deletes the task for the logged in user and redirects | Unit |
| U-DEL-10 | `test_u_del_10_route_shows_the_does_not_exist_message_on_the_page` | Route shows the does not exist message on the page | Unit |
| U-DEL-11 | `test_u_del_11_route_shows_a_database_error_message_instead_of_crashing` | Route shows a database error message instead of crashing | Unit |
| U-DEL-12 | `test_u_del_12_route_does_not_call_delete_for_a_blank_name` | Route does not call delete for a blank name | Unit |
| U-DEL-13 | `test_u_del_13_route_shows_markup_in_a_message_as_text` | Route shows markup in a message as text | Unit |
| U-DEL-14 | `test_u_del_14_route_is_refused_when_logged_out` | Route is refused when logged out | Unit |
| U-DEL-15 | `test_u_del_15_page_delete_form_posts_to_the_delete_route` | Page delete form posts to the delete route | Unit |

### Tomorrow dashboard (issue #29)

- Unit (`tests/test_dashboard_tomorrow_unit.py`, U-TMRW-01 to U-TMRW-09): `tomorrow_for_user()` filtering, order and empty list; the Dashboard section and fragment, their empty states, login on the fragment, and the refresh script.
- Integration (`tests/test_tomorrow_dashboard_integration.py`, T-TMRW-01 to T-TMRW-21): the real MySQL database through `get_connection()` and Flask's test client. Covers US14-A1 to A3, UC13 main flow, Al1 to Al4 and E1, the postcondition that viewing changes nothing, US2-A2, US2-A3 and Q3 (CSRF on Finished).
- System: a short manual pass in the browser (S-TMRW-01) for the 15-second refresh.

#### System level

- S-TMRW-01 below, and in the whole-project system run S-SYS-03 and S-SYS-11 (the 15-second refresh).

#### Test cases

Each test function's name starts with its ID. The integration tests' expected results are in their docstrings.

| ID | Req | Checks | Expected | Level |
|---|---|---|---|---|
| U-TMRW-01 | US14-A1 | `tomorrow_for_user()` with tasks on several days, some finished | Only unfinished tasks due tomorrow | Unit |
| U-TMRW-02 | US14-A1 | Several tasks due tomorrow | Sorted by due time, then name | Unit |
| U-TMRW-03 | US14-A2 | Nothing due tomorrow | Empty list | Unit |
| U-TMRW-04 | US14-A1, UC13 | Dashboard with tasks due tomorrow | Shown in the Tomorrow section | Unit |
| U-TMRW-05 | US14-A2, UC13 Al1 | Dashboard with nothing due tomorrow | Empty-state message | Unit |
| U-TMRW-06 | US14-A3, US2-A2 | `/dashboard/tomorrow` | Lists the current user's tasks | Unit |
| U-TMRW-07 | US14-A2 | Fragment with nothing due | Empty-state message | Unit |
| U-TMRW-08 | US2-A3, UC13 E1 | Fragment while logged out | Refused | Unit |
| U-TMRW-09 | US14-A3 | Dashboard page | Polls the Tomorrow fragment | Unit |
| T-TMRW-01 | UC13 | Connect through the app's connection | Connected to the configured database | Integration |
| T-TMRW-02 | US14-A1 | Tasks due yesterday, today, tomorrow and later | Only tomorrow's tasks returned | Integration |
| T-TMRW-03 | US14-A1 | A task with no due date | Not returned | Integration |
| T-TMRW-04 | US14-A1 | A finished task due tomorrow | Not returned | Integration |
| T-TMRW-05 | US14-A1 | Several tasks due tomorrow at different times | Sorted by due time, then name | Integration |
| T-TMRW-06 | US14-A1 | Tasks due at 00:00:00 and 23:59:59 tomorrow | Both returned (boundary) | Integration, boundary |
| T-TMRW-07 | US2-A2, Q4 | Two users with tasks due tomorrow | Each gets only their own | Integration |
| T-TMRW-08 | US14-A2 | Nothing due tomorrow | Empty list | Integration |
| T-TMRW-09 | US14-A1, UC13 | Dashboard with tasks on several dates | Tomorrow section shows only tomorrow's | Integration |
| T-TMRW-10 | US2-A2, Q4 | Dashboard with another user's task due tomorrow | Not shown | Integration |
| T-TMRW-11 | US14-A3 | `/dashboard/tomorrow` | Returns the section only, not the whole Dashboard | Integration |
| T-TMRW-12 | US2-A2, Q4 | Fragment with another user's task | Not shown | Integration |
| T-TMRW-13 | US14-A2, UC13 Al1 | Nothing due tomorrow, Dashboard and fragment | Empty-state message on both | Integration |
| T-TMRW-14 | US14-A3 | A task with tags and a status | Tags, status, Edit and Finished shown | Integration |
| T-TMRW-15 | US14-A3, UC13 Al2 | Follow the Edit link | Opens that task's Edit page | Integration |
| T-TMRW-16 | US14-A3, UC13 Al3, US15-A1 | Press Finished | Status `finished` and done date set in MySQL; task leaves the section | Integration |
| T-TMRW-17 | Q3 | Finished with an invalid CSRF token | Refused; task unchanged | Integration |
| T-TMRW-18 | US2-A3, UC13 Al4 | Fragment while logged out | Redirected; no task data | Integration |
| T-TMRW-19 | US2-A3, UC13 E1 | Dashboard while logged out | Redirected; no task data | Integration |
| T-TMRW-20 | UC13 postconditions | View the Dashboard and fragment | Stored tasks unchanged | Integration |
| T-TMRW-21 | US14-A3 | Dashboard page | Contains the 15-second refresh script | Integration |
| S-TMRW-01 | US14-A3 | In a browser, add a task due tomorrow in a second tab and wait | The first tab's Tomorrow section shows it within 15 seconds, with no reload | System (manual) |

## Scope: what is NOT covered, and why

### Users in the database structure (issue #16)

- Upgrading a database that already has tasks: removed from the requirements on 2026-11-11 (it was R11 and Q12), because database upgrades are out of scope. Risk noted below.
- Usability beyond the whole-project system run: S-SYS-13 is the recorded usability check. Team members also had other people try the interface as users, but those sessions were not recorded, so they are not counted as evidence here.

#### Risks and known issues

- Sequence: the issue #16 change (merge request !12) was merged before it was tested and then reverted (!13). Git treats a reverted merge as already merged, so re-merging branch 16 unchanged brings nothing back.
- An existing database with the old ToDoData table is not upgraded by setup (database upgrades are out of scope, see above).

### User authentication (issue #17)

#### Out of Scope

- Password reset and account recovery
- Email verification
- Multi-factor authentication
- CSRF protection testing
- Performance and load testing
- Database outage recovery
- User-specific To-Do item isolation (tested in each task feature's own plan and in the whole-project system run, S-SYS-08)
- Detailed verification of authentication error-message wording

#### 9. Limitations

Although all planned test cases reportedly pass, the suite has several limitations:

- Tests interact directly with a real MySQL database and depend on database availability.
- Automated test accounts are temporarily written to the configured database.
- The registration form is located using HTML inspection, which may require updates if the application's form structure changes.
- Some tests depend on Flask-Login session implementation details.
- CSRF protection is disabled during automated requests.
- The tests do not verify exact authentication error-message wording.
- The tests do not cover password reset, email verification, or account recovery.
- Tests verify the presence and matching behaviour of password hashes, but do not provide a comprehensive assessment of cryptographic security.

### Tags in the database (issue #18)

- US4-A4, the finished tag: removed from the requirements. Status is US15 and is a column, not a tag. Only the column definition is checked (U-TAG-08).
- Tag behaviour above the database (adding, removing and assigning a tag through functions, routes and screens, UC3 A2, UC9): no such code exists yet. Rules the schema cannot enforce become tests when it lands.
- An empty tag name (UC9 3a): MySQL accepts an empty string, so the app must reject it. Only a missing (NULL) name is tested here.
- Case differences in tag names (UC9 3b): whether 'Urgent' and 'urgent' collide depends on the collation. Only exact duplicates are tested.
- Tag name length (50 characters), and a tag with no owner or an owner that does not exist: the same mechanisms as the boundary, missing-user and unknown-user tests on Users and tasks (T-DB-09, T-DB-06, T-DB-07 in the users plan), so not repeated for tags. Accepted risk.
- Deleting a user removes their tags, and deleting a task keeps its tags: the first uses the same cascade mechanism as T-DB-08 in the users plan and is checked as SQL text by U-TAG-04; the second is not a US4 criterion.
- US8-A1 (tags shown in the All Tasks table), US13 (filter by tags) and UC8 exception 4a (a selected tag was removed meanwhile): they need the features or a running interface.
- UC9 exception 3c (database unreachable) and quality requirements Q4, Q5 and Q11 as they apply to tags: they need the features or a running interface.
- Per-user scoping of future tag queries: no tag queries exist yet. Listed as a risk.
- Performance, security and usability testing: nothing in this change affects them yet.

#### Risks and known issues

- The database stops a tag being linked to another user's task, but it cannot stop an unscoped query such as `DELETE FROM Tags WHERE id = ?` from deleting another user's tag. Future tag code must filter every query by user_id. T-TAG-04 only shows that a scoped delete leaves other users alone.
- When this plan was written, the code in db.py still read and wrote a type column that ToDoData no longer has, and its task queries ignored user_id, so tags could not be wired into the task functions. That code has since been replaced: on main (checked at `d4d0517`, 2026-12-01) the task functions are scoped by user_id and save and read tags. The tag tests do not depend on that code.
- The tag integration tests go straight to the database, so they will not catch mistakes in the future tag functions, routes or screens.
- Requirements doc inconsistencies: the traceability matrix still lists US4-A1 to A4, and UC6's postcondition still says the task has "the finished tag", while US15 says status is a marker on its own. The criteria used in this plan are US4-A1 to US4-A3.
- An existing database with the old ToDoData table is not upgraded by setup, so the tag tables need the new ToDoData too (database upgrades are out of scope; see the users plan).

### Upcoming Week dashboard (issue #19)

- Tomorrow, Today, Next Task Suggestion, All Tasks, and tag filtering each have separate feature tests. This plan focuses on Upcoming Week.
- Browser visual appearance, accessibility, and real-time interactive behavior require a separate manual browser check.
- Login/signup internals, automatic cleanup of old completed tasks, and database migrations are covered elsewhere.
- Database outage behavior (UC4 E1, Q11), the 100-task response-time target (Q6), and all optional-field boundaries are not established by the existing 13 tests. These require additional verification rather than an unsupported claim of coverage.

#### Risks, limitations and open items

1. **Requirements mismatch:** US6-A1 says tasks are due from today through day +6, while UC4 explicitly includes overdue tasks. The implementation and existing boundary test include overdue tasks. The Product Owner should confirm the expected behavior so the requirements can be aligned.

2. **Potential outdated Edit-route assumptions:** Older integration tests expect `/manage-tasks` query-parameter Edit links. Another project snapshot uses a shared `/dashboard/edit/<item>` route. Tests must be checked against the current implementation before T-UP-07 and T-UP-08 can be considered passing or failing.

3. **Coverage gaps:** Tests for missing due dates, exact alphabetical ties, independently finished `done`/`status` fields, no qualifying tasks, logged-out Dashboard access, outage messaging, and Q6 performance require separate evidence.

4. **Execution evidence:** The 13 integration and 20 unit tests were run on 2026-12-02 at commit `175cb7e`: 33 passed. The results are in the test report.

### Today dashboard (issue #20)

- The Edit page's save against a real database: the Today tests show it only with mocks. The Update plan's integration tests (`tests/test_update_integration.py`) save through the same Edit page on the real database.
- The Upcoming Week, Tomorrow and Next Task sections of the same page: their own plans.
- The Update form on plain Manage Tasks (`/manage-tasks`): the Update plan.
- The `/finish-task` route itself (UC9 Al1, E1 to E3): the Upcoming Week and All Tasks plans. Today only has to show the Finished form correctly; T-TOD-35 checks the round trip from Today once.
- Returning to the Dashboard after login (second half of the login redirect): the login feature (UC2 Al1). This plan checks only that a logged-out visitor is redirected to login (U-TODAY-13, T-TOD-36).
- Layout and wording (US3, Q8, Q9): manual review only.

#### Risks and known issues

- UC5 E2: a database error on the Dashboard or the fragment is not caught, so the user would see a server error page instead of a clear message. T-TOD-38 records this as `xfail(strict=True)`; once the Dashboard handles the error, the test starts passing and the marker must be removed.
- The Dashboard takes Today from the Upcoming Week list, while the fragment uses `today_for_user()`. If the two ever disagree (for example on overdue tasks), the section could change on its first refresh.
- UC9 E1 says finishing an already finished task shows no error. The shared Finished endpoint flashes "Could not update task status." in that case (see Upcoming Week T-UP-10).
- Order is not in the requirements: US7 does not say how Today is ordered. U-TODAY-02 and T-TOD-33 check the order the code uses (due time, then name), which matches US6-A1 for Upcoming Week.
- "The user is told" is not checked: US11-A2 and UC7 E1 say the user is told when the task does not exist. U-TODAY-19 and U-TODAY-28 check only the redirect to `/manage-tasks`, not that a message is shown.
- Not fully isolated: U-TODAY-22 does not replace the database calls that `/manage-tasks` makes, so it reads one user's task list and tags from the configured database (read only). The unit file therefore needs a reachable database even though most of it is mocked.
- Template coupling: the `today_section()` helper cuts the page between `id="today-tasks"` and `id="tomorrow"`. If the Tomorrow section is moved or removed, U-TODAY-14 and U-TODAY-15 fail for a reason that has nothing to do with Today.
- Date and network dependence: the integration tests build their data from today's date, so a run that crosses midnight can fail once, and T-TOD-39's timings include round trips to Aiven and can vary.
- The finished date from the Finished button is written with the database's clock, which may be in another time zone from the app's. Time zones are out of scope (requirements doc), so T-TOD-35 only checks that a finished date was set.

### View all tasks (UC6) (v2)

- **Tag filtering on All Tasks (US13-A1 to US13-A3, UC12)**: Belongs to the tag-filtering feature/issue rather than baseline UC6 view rendering.
- **Interactive browser layout, visual styling, and usability timing (US3-A1 to US3-A3, Q8, Q9)**: Not evaluated by Flask test client HTML parsing alone; requires browser/usability testing.
- **Automatic cleanup of old finished tasks (US12-A1 to US12-A3, UC14)**: Scheduled/background retention logic is outside UC6 view integration tests.

Full end-to-end `Edit` and `Finished` controls on `all_tasks.html` (US8-A3) was removed in v2 as these functionalities were added.

#### Risks and known issues

- **Destructive test cleanup**: Each test runs `DELETE FROM Users` against the configured `SE101_DB_NAME`.
- **Network/environment variance on `T-ALL-13`**: Remote database round-trips can cause `elapsed < 2.0`s to fluctuate depending on connection latency.
- **Session helper coupling**: `sign_in()` writes Flask-Login session keys (`_user_id`, `_fresh`) directly rather than going through `/login`.

### Filter all tasks by tags (UC12)

- **Choosing tags in the browser (search box, chips, keyboard use, Remove button, Filter button)**: This is JavaScript inside `all_tasks.html`. A Flask test client does not run it, so it needs browser testing. The integration tests only send the address the form would produce and check the markup the server returns. (US3-A1 to US3-A3, Q8, Q9 are likewise left to usability testing.)
- **Tag choice rules at the unit level** (alphabetical order of the list, case-insensitive merge of tag names, tag lists with `None`): covered by `tests/test_tag_filter_unit.py`, not repeated here.
- **Whether the filter is kept after Edit or Finished**: The requirements do not say. US8-A3 only says the list updates without a manual reload. No test asserts either behaviour; this is open for the team to decide.
- **Adding, renaming or removing tags through the app (UC3, UC7, UC8)**: Those are other issues. Here tags are put into and removed from the database directly.
- **Capacity of a filtered page above 100 tasks (Q7)**: Q7 is tested without a filter in `T-ALL-14`. The filter itself runs in Python on the task list, so it is not expected to change the scaling, but it is not measured.
- **Tags that differ only in letter case at database level**: Whether 'Work' and 'work' are one tag in the database depends on the collation. The filter's own case handling is tested (`T-FLT-07`); the database's is not.
- **Tag names that contain a comma**: The app splits tags on commas when it reads them back, and the add and update forms never create such a tag. A tag written to the database directly with a comma in it is outside these tests.
- **Automatic cleanup of old finished tasks (US12-A1 to US12-A3, UC14)**: Outside UC12.

#### Risks and known issues

- **Destructive test cleanup**: Each test runs `DELETE FROM Users` against the configured `SE101_DB_NAME`. The guard that requires `test` in the database name is active in this file. Point it only at a dedicated test database, never at the service named in `.env`.
- **Tests depend on the page's markup**: The tests read `#tag-filter` (method and action), `.tag-search-row` (`data-name`), hidden `tag` inputs, `a.clear-filter`, and the messages `"No tasks match the selected tags."`, `"You have no tasks yet."`, `"Filter by tags"` and `"database error"`. A rename in `all_tasks.html` will fail these tests even if the feature still works.
- **Filtering in the browser is not tested**: A mistake in the JavaScript that builds the address (for example a chip that is not submitted) would not be found by these tests.
- **Tag list is joined with commas**: The task query uses `GROUP_CONCAT(... SEPARATOR ',')`, and the filter splits on commas again. This is safe while the forms reject commas in tags, but a tag written to the database with a comma in it would be split into two.
- **Network/environment variance on `T-FLT-26`**: Remote database round-trips can make `elapsed < 2` seconds fluctuate. Setup uses bulk inserts, but the request still includes the round trips of the app's own two queries.
- **Session helper coupling**: `sign_in()` writes Flask-Login session keys (`_user_id`, `_fresh`) directly rather than going through `/login`.
- **Evidence the tests can fail**: As a one-off check on a local copy, the app was changed four ways: the filter ignored the selection (13 tests failed), the filter required all tags (1 failed), unknown tags from the address were trusted (5 failed), and the no-match message was replaced by the empty-state message (1 failed). The app files were restored afterwards. This check is not part of the suite.

### Add task on the Edit Task page (issue #23)

- The update form and route, finishing a task, and delete (US10, US11, US15-A3): separate issues, tested in their own plans. This plan only checks that adding leaves those forms alone (T-ADD-21).
- Display on the Dashboard, Today, Tomorrow, Upcoming Week and All Tasks filters (US6 to US9, US13, US14): separate issues, tested in their own plans. All Tasks now shows each user's own tasks, so an added task can be seen there (S-SYS-02 in the whole-project system run).
- Removing a tag (US4-A3, UC8 Al1): there is no remove control on the add form, so this is checked only in the update issue.
- Login, sign-up and hashing (US1, US2-A1): separate issue. Only T-ADD-22 touches them.
- Cleanup (US12), performance and capacity (Q6, Q7) and usability timing (Q8): nothing in this change affects them yet.

#### Risks and known issues

- When this plan was written, the update and delete forms did nothing, and the code behind All Tasks, Tomorrow, Next and Clear still used the old type column and ignored the signed-in user. That is no longer the case on main (checked at `d4d0517`, 2026-12-01): the update and delete forms work, All Tasks, Tomorrow and Next read only the signed-in user's tasks. "Appears in All Tasks for that user only" can now be shown through the page as well as by the database check in T-ADD-01.
- The update form's status values use underscores, while the add form and the database use spaces. The update code turns them into spaces before saving, so this no longer causes a wrong or refused status.
- The name length check counts spaces before they are trimmed, so a 255-character name with trailing spaces may be refused (T-ADD-24). Minor: noted, not a defect to chase.
- A missing or wrong connection setting that is not a database error (for example a missing environment variable) is not caught by the add route and would show a server error page. That is a setup problem, not a requirement case.
- Tags are stored as first typed, and the database decides whether "Work" and "work" are the same tag. A database with different case handling could give different results for T-ADD-29.
- The requirements doc does not say where the user should land after an add. The code sends them back to Manage Tasks, and the plan only checks that the message is visible.
- The dev's unit tests replace the database with mocks, so they show that the right statements are sent, not that MySQL accepts them. The integration tests are the only evidence for the real database.
- The test client cannot judge layout or message wording, so S-ADD-01 and S-ADD-03 depend on a person.

### Automatic database cleanup (issue #24)

**1. Unit testing**

No unit tests are included. The feature relies on MySQL-specific stored procedures and scheduled events. Mocking database connections would not verify that MySQL can create, schedule, or execute these objects.

**2. Production event execution**

The tests do not wait 24 hours to verify that the production daily event runs at its scheduled time, or else the automated test suite would be impractical and unnecessarily slow. Instead, the production event's schedule is verified through MySQL metadata, and a temporary event with a one-second interval is used to verify automatic execution.

**3. Production data**

The tests do not use or modify real user data. They run against a dedicated test database to prevent accidental deletion of production tasks.

**4. MySQL server and Aiven infrastructure**

The tests do not verify the reliability, availability, or internal operation of Aiven's infrastructure or the MySQL server itself. These are managed externally. The tests verify only the database functionality and configuration required by the cleanup feature.

**5. Performance and large-scale database behaviour**

The tests do not benchmark the cleanup procedure against production-scale datasets or measure its impact on a heavily loaded database. The feature is tested for correct deletion and data integrity, rather than large-scale performance.

**6. Event execution under every possible failure condition**

The tests do not simulate every possible server failure, permission change, database outage, or interruption during scheduled execution. These scenarios are outside the scope of the feature's integration tests. The procedure's transaction and error-handling behaviour is tested where practical.

### Next Task suggestion (issue #26)

- UC11 E2 (database unreachable): `dashboard_page()` does not catch a database error. Recorded as a risk, not tested.
- A "Next task" button (US9-A1, UC11 step 3): the Dashboard always shows the suggestion; there is no button to press. The tests check the section as built.
- Response time with 100 tasks (Q6): not measured for the suggestion.
- Layout and wording (US3, Q8, Q9): manual review only.

#### Risks and known issues

- UC11 E2: a database error on the Dashboard is not caught, so the user would see a server error page.
- US9-A1 and UC11 step 3 describe a button; the Dashboard shows the suggestion without one. The requirements or the page should be brought into line.
- UC11's main flow numbers two steps "3". Minor wording issue in the requirements doc.

### Update a task (issue #27)

- UC7 E4 (database unreachable) against a real database: covered only with mocks (U-UPD-17, U-UPD-18). Stopping the real database is not part of the automated run.
- Adding and deleting tasks: their own plans (Add, Delete).
- Response time and capacity (Q6, Q7): not measured for updates.
- Layout and wording (US3, Q8, Q9): manual review only.

#### Risks and known issues

- UC7 E4 is shown only with mocks (U-UPD-17, U-UPD-18).
- The integration file's own comment says it may run on the shared team database. It only touches its own temporary users, but a run interrupted part-way can leave them behind for manual cleanup.
- The Edit page is shared with Today and Upcoming Week, so a change for one can break another; the regression suite runs them together for this reason.
- Found in S-SYS-04 and fixed: choosing a task in the Update form on Manage Tasks filled in only its name, and saving writes every field, so fields the user did not re-enter were cleared. Ayesha Siddique fixed it on `issue-63-update-fields-bug` (commit `91d2bf4`, issue #63) so that choosing a task fills in all its current values. T-UPD-01 to T-UPD-18 always submit every field, so they did not catch this; T-UPD-19 to T-UPD-27 now cover it, and T-UPD-19 and T-UPD-24 fail when run against the code from before the fix.
- The script that fills in the form runs only in a browser. T-UPD-19 to T-UPD-27 check the values it is given and the form it would send, not the script itself; the browser part is checked by repeating the Manage Tasks step of S-SYS-04.

### Delete a task (UC10)

- **The mocked layers of delete (`todo.delete`, `db._delete_task`, `deleteTaskForm`, the route with `delete()` mocked)**: Covered by `tests/test_delete_unit.py`. This suite tests the layers together.
- **The confirmation dialog in a browser (UC10 step 2, US10-A1 "and the user confirms")**: `manage.html` now asks for confirmation before deleting, and `T-DEL-28` checks that the form carries the `confirm(` step. Flask's test client does not run JavaScript, so whether the dialog appears and whether Cancel stops the delete is checked by hand in the whole-project system run (S-SYS-07).
- **Whether names match with or without regard to letter case**: The result depends on the database collation, and the requirements do not say which is wanted. No test fixes a behaviour until the team decides.
- **Two deletes of the same task at the same moment**: Needs concurrent requests, which the test client cannot send. The single `DELETE` statement means one of them reports "does not exist"; this is not checked here.
- **Deleting a tag itself**: The Tags table is not part of UC10. `T-DEL-06` checks only that a task's tag links go with it and that other tasks keep a shared tag.
- **Automatic cleanup of old finished tasks (US12-A1 to US12-A3, UC14) and the Clear route**: Separate features and issues.
- **Updating a task (US11)**: Separate issue. This plan only checks that the other forms are still on the page after a failed delete (`T-DEL-21`).
- **Usability and layout (US3-A1 to US3-A3, Q8, Q9)**: Not evaluated by parsing HTML; requires usability testing.

#### Risks and known issues

- **Destructive test cleanup**: Each test runs `DELETE FROM Users`, and the session fixture drops all four tables, in the configured `SE101_DB_NAME`. The suite refuses to run unless the name contains `"test"`; do not weaken this guard, and never point the suite at the shared working database (`team_08`).
- **Confirmation is only checked as markup**: `T-DEL-28` shows the form carries a `confirm(` step, not that the dialog appears. S-SYS-07 saw the delete happen only after confirming, and nothing deleted after cancelling, but the dialog was answered by script in that run.
- **Case sensitivity of names is undecided**: Whether `homework` deletes `Homework` depends on the database collation. The requirements are silent, so no test fixes it.
- **Test depends on the date**: `T-DEL-03` makes a task due today at midday and checks the Dashboard, so a run that straddles midnight could fail once.
- **Forged-request response is loose**: `T-DEL-17` accepts HTTP 200 or 400 for a post without a token, because Flask-WTF's response depends on how the route handles the failed form. It checks the result (nothing deleted, no success message), not the exact status.
- **Database engine differences**: The suite was developed and dry-run against a local MariaDB. The official run must be on the team's Aiven MySQL, because the schema's `CHECK` constraint and `ON DELETE CASCADE` behaviour are what `T-DEL-06` and `T-DEL-08` rely on.
- **Session helper coupling**: `sign_in()` writes Flask-Login session keys (`_user_id`, `_fresh`) directly rather than going through `/login`.

### Tomorrow dashboard (issue #29)

- UC13 E2 (database unreachable): `dashboard_page()` and `tomorrow_fragment()` do not catch a database error. Recorded as a risk, not tested.
- Running the refresh script: T-TMRW-21 and U-TMRW-09 check that the script is on the page, not that it runs. S-TMRW-01 covers that by hand.
- The Edit page itself and the Finished endpoint's other callers: the Today, Upcoming Week and Update plans.
- Response time with 100 tasks (Q6): not measured for Tomorrow.
- Layout and wording (US3, Q8, Q9): manual review only.

#### Risks and known issues

- UC13 E2: a database error on the Dashboard or the fragment is not caught, so the user would see a server error page.
- The Dashboard takes Tomorrow from the Upcoming Week list, while the fragment uses `tomorrow_for_user()`. T-TMRW-09 and T-TMRW-11 check each path, but not that they agree for every task.
- UC13 Al3 says Finished updates "the Upcoming Tasks section"; the code and tests update the Tomorrow section (US14-A3). The use case wording should be corrected.
- Runs straddling midnight can fail once (dates are relative to now).

## Pass and fail criteria

### Users in the database structure (issue #16)

- Every case has a result recorded. A case passes only if the actual result matches the expected result decided before running.
- Coverage: at least 80% branch coverage of initialize_database() and any new code, with every uncovered line explained (charter definition of done). Overall coverage of src is reported but not judged against 80%, because most of the app belongs to other issues. Most of this change is schema, so the behavioural tests matter more than the number.
- Defects: no open defect of high severity at release. Medium and low defects are allowed if each is recorded with a decision.
- The merge request is reviewed and approved by someone who did not write it (charter).

### User authentication (issue #17)

#### 6.3 Verification

The tests use assertions to compare actual behaviour with expected results.

Verification includes:

- HTTP response status codes
- Form field presence
- MySQL table structure
- Database record creation
- Database record uniqueness
- Password hash verification
- Authentication session state
- Protected-page access
- Logout behaviour

A test passes when its assertions are satisfied.

### Tags in the database (issue #18)

- Every case has a result recorded. A case passes only if the actual result matches the expected result decided before running.
- Coverage: at least 80% branch coverage of initialize_database() and any new code, with every uncovered line explained (charter definition of done). Overall coverage of src is reported but not judged against 80%, because most of the app belongs to other issues. Most of this change is schema, so the behavioural tests matter more than the number.
- Defects: no open defect of high severity at release. Medium and low defects are allowed if each is recorded with a decision.
- The merge request is reviewed and approved by someone who did not write it (charter).

### Upcoming Week dashboard (issue #19)

- Each executed case has its actual result recorded as passed, failed, skipped, or blocked. Planned cases must not be represented as already passing.
- All required behavior in US6-A1 to A4 and UC4 is verified before release. User isolation and unauthorized finish attempts must never alter another user's data.
- Target at least 80% branch coverage of new or changed code where measurable, with uncovered branches explained in accordance with the team charter. Report coverage rather than assuming it.
- No open high-severity privacy or data-integrity defects. Other defects must be documented with their disposition.
- A teammate other than the code author must review the merge request.

### Today dashboard (issue #20)

- Every case has a recorded result. A case passes only if the actual result matches the expected result decided before running. Planned cases are recorded as not run, never as passed.
- T-TOD-38 is an expected failure until the Dashboard handles a database error. It is recorded as xfailed, not as passed.
- Coverage: at least 80% branch coverage of `today_for_user()`, `save_task()`, `today_fragment()` and the Edit route, with every uncovered line explained (charter definition of done).
- Defects: no open high-severity defect at release. Any case in which another user's task is shown or changed (U-TODAY-06, 19, U-DASH-07, 09, T-TOD-34) is high severity.
- The merge request is reviewed and approved by someone who did not write it (charter).

### View all tasks (UC6) (v2)

- Every test case has a recorded outcome (`passed`, `failed`, or `skipped`).
- All cases pass only when assertions match expected behavior.
- Coverage: at least 80% branch coverage on new/changed code with uncovered lines explained per team charter.
- Defects: no open high-severity defects at merge/release; any medium/low issues documented with a disposition.
- Code review: merge request reviewed and approved by someone other than the author.

### Filter all tasks by tags (UC12)

- Every test case has a recorded outcome (`passed`, `failed`, or `skipped`). There are no expected failures.
- Every test passes only when its assertions match the expected results in the table above.
- Coverage: at least 80% branch coverage on new/changed code (`all_tasks_page`, `tags_of`, `filter_tasks_by_tags`, and the filter part of `all_tasks.html`) with uncovered lines explained per team charter.
- Defects: no open high-severity defects at merge/release; any medium/low issues documented with a disposition.
- Code review: merge request reviewed and approved by someone other than the author.

### Add task on the Edit Task page (issue #23)

- Every case has a result recorded. A case passes only if the actual result matches the expected result decided before running. A case that cannot run because code is missing is recorded as blocked, not failed.
- Coverage: at least 80% branch coverage of add(), the add route, the add form and any new code on the page, with every uncovered line explained (charter definition of done). Overall coverage of src is reported but not judged against 80%.
- Defects: no open defect of high severity at release. Medium and low defects are allowed if each is recorded with a decision.
- The merge request is reviewed and approved by someone who did not write it (charter).

### Automatic database cleanup (issue #24)

The automatic cleanup feature passes integration testing when:

- All required stored procedure and event creation tests pass.
- The scheduled event exists, is enabled, and has a recurring interval of one day.
- The MySQL Event Scheduler is enabled.
- The event invokes the correct stored procedure.
- The event automatically executes the cleanup procedure when triggered by the temporary test schedule.
- Tasks finished more than six months ago are deleted.
- Tasks finished within the last six months are retained.
- Unfinished tasks are retained.
- Associated `TaskTags` records are deleted when their tasks are deleted.
- Existing `Tags` records and unrelated tasks are retained.
- Repeated event creation does not unintentionally change the existing schedule.
- Tests leave the test database in a clean state.

**Coverage requirement:** All planned integration test cases must pass. The cleanup feature must have complete coverage of its specified behaviours; code coverage percentage is not used as the primary measure because the core functionality is implemented in SQL and executed by MySQL.

**Known defects:** No critical or high-severity defects affecting data integrity, task deletion rules, or automatic event execution are acceptable for release. No known defects should remain that cause eligible tasks to be retained indefinitely or ineligible tasks to be deleted. Minor defects that do not affect the correctness or safety of the cleanup operation must be documented and assessed before release.

### Next Task suggestion (issue #26)

- Every case has a recorded result. A case passes only if the actual result matches the expected result decided before running.
- Coverage: at least 80% branch coverage of `next_for_user()` and the Next section of the Dashboard, with every uncovered line explained.
- Defects: no open high-severity defect at release. T-NEXT-11 failing (another user's task suggested) is high severity.
- The merge request is reviewed and approved by someone who did not write it (charter).

### Update a task (issue #27)

- Every case has a recorded result. A case passes only if the actual result matches the expected result decided before running.
- Coverage: at least 80% branch coverage of the update route, the Edit route and the update query, with every uncovered line explained.
- Defects: no open high-severity defect at release. T-UPD-13, 14 or 15 failing (another user's task, or another task, changed) is high severity.
- The merge request is reviewed and approved by someone who did not write it (charter).

### Delete a task (UC10)

- Every test case has a recorded outcome (`passed`, `xfailed`, `failed`, or `skipped`).
- Cases pass only when assertions match expected behavior. `T-DEL-28` was an expected failure until the confirmation step was added to `manage.html`; its marker has been removed and it must now pass.
- Coverage: at least 80% branch coverage on new/changed code with uncovered lines explained per team charter.
- Defects: no open high-severity defects at merge/release; any medium/low issues documented with a disposition. Any test where another user's task changes (`T-DEL-13`, `T-DEL-14`, `T-DEL-15`) is high severity.
- Code review: merge request reviewed and approved by someone other than the author.

### Tomorrow dashboard (issue #29)

- Every case has a recorded result. A case passes only if the actual result matches the expected result decided before running.
- Coverage: at least 80% branch coverage of `tomorrow_for_user()` and `tomorrow_fragment()`, with every uncovered line explained.
- Defects: no open high-severity defect at release. T-TMRW-07, 10 and 12 failing (another user's task shown) is high severity.
- The merge request is reviewed and approved by someone who did not write it (charter).

## Entry and exit criteria

### Users in the database structure (issue #16)

- Entry: the branch under test is available; the test database is reachable; the schema runs without error.
- Exit: every case in the table has a result; the pass and fail criteria are met; every defect is filed with steps to reproduce, expected and actual results; the test report ends with a release recommendation.

#### Open items

- Test report to follow after the cases have been re-run.

### User authentication (issue #17)

#### 6. Test Execution Procedure

##### 6.1 Prerequisites

Before running the tests:

1. The Python virtual environment must be activated.
2. All application dependencies must be installed.
3. The MySQL connection environment variables must be configured.
4. The `Users` and `ToDoData` tables must exist.
5. The database account must have permission to read, insert, and delete test records.
6. The application's registration, login, logout, and protected-page routes must be available.

No separate application username or password is required because the suite automatically creates temporary test accounts.

#### 10. Completion Criteria

The authentication testing task is considered complete when:

1. All 25 defined test cases execute successfully.
2. No tests fail or are skipped.
3. Registration creates the expected database records.
4. Invalid registration attempts are rejected.
5. Passwords are stored and verified using hashes.
6. Login succeeds with valid credentials and rejects invalid credentials.
7. Logout removes the authenticated session.
8. Protected pages are accessible only to authenticated users.
9. Temporary test accounts are cleaned up correctly.
10. The test file and results are committed to the Issue #17 branch and reviewed through the merge request.

**Status:** Reported as passing; pending final commit and merge-request review.

### Tags in the database (issue #18)

- Entry: the branch under test is available; the test database is reachable; the schema runs without error.
- Exit: every case in the table has a result; the pass and fail criteria are met; every defect is filed with steps to reproduce, expected and actual results; the test report ends with a release recommendation.

### Upcoming Week dashboard (issue #19)

**Entry criteria:**

- The branch containing Upcoming Week is available.
- The correct application schema and dependencies are installed.
- A dedicated test MySQL database is reachable.
- Required environment variables and the SSL certificate are configured.
- Tests have been reviewed for compatibility with the current routes.

**Exit criteria:**

- Each existing test has a recorded result.
- Any additional planned cases that have been implemented have recorded results.
- Unresolved failures are filed with reproduction steps.
- A release recommendation and reviewer decision are recorded.

### Today dashboard (issue #20)

- Entry: the Dashboard, `/dashboard/today` and `/manage-tasks/<item>` routes are on the branch under test; `FLASK_SECRET_KEY` and `SE101_DB_CA` are set (importing the app needs them even for mocked tests); for the integration tests, every `SE101_DB_*` setting is exported and the tables exist (the file skips itself if a setting is missing).
- Exit: every automated case has a result; S-TODAY-01 has been run by a person; the pass and fail criteria are met; defects are filed with steps, expected and actual results; the test report ends with a recommendation.

#### Open items

- Fix the Dashboard's handling of a database error (UC5 E2), then remove the `xfail` marker from T-TOD-38.
- Run S-TODAY-01.

### View all tasks (UC6) (v2)

- **Entry**: Test environment variables are set; test database is reachable; schema initializes cleanly via `flask_app.initialize_database()`; `/tasks` and `/login` routes are wired in the app.
- **Exit**: All test cases executed and recorded; pass/fail criteria met; any unexpected failures or defects filed with steps, expected, and actual results; test report/evidence captured for the merge request.

#### Open items

- Run the suite and attach the `pytest` execution output/report to the merge request.

### Filter all tasks by tags (UC12)

- **Entry**: Test environment variables are set; a dedicated test database is reachable; schema initializes cleanly via `flask_app.initialize_database()`; the `/tasks` and `/login` routes are wired in the app; the filter is merged into the branch under test.
- **Exit**: All test cases executed and recorded; pass/fail criteria met; any unexpected failures or defects filed with steps, expected, and actual results; test report/evidence captured for the merge request.

### Add task on the Edit Task page (issue #23)

- Entry: the branch under test is available and contains the add() change and its template; the dev's unit tests pass; the test database is reachable; the schema runs without error; the page loads.
- Exit: every case has a result; the pass and fail criteria are met; every defect is filed with steps to reproduce, expected and actual results; the test report ends with a release recommendation.

#### Open items

- Fill in the unit test file name.
- Re-read the files at the last commit of merge request !23 before running, since it is still a draft and the text mentions a MAX_TAG_LENGTH setting that the code read does not show.
- The merge request has a section for AI use. The tester's line is empty. If AI help is used on this plan or the tests, list it there, as the other plans do.
- Settle assumptions 1 to 4 with the Product Owner before running.
- Run the dev's unit tests first and record the results.
- Tell the update issue about the status value mismatch and the update and delete forms that do nothing.
- Test report to follow after the cases have been run.

### Automatic database cleanup (issue #24)

#### Entry criteria

Integration testing can begin when:

- The MySQL test database has been created and is accessible.
- The required application database tables (`Users`, `ToDoData`, `Tags`, and `TaskTags`) exist.
- The stored procedure and event-creation implementation is available.
- The MySQL Event Scheduler is enabled.
- The database account used for testing has the required privileges to create and remove stored procedures and events, insert test records, and clean up test data.
- The test environment is confirmed to be a test database, not a production database.
- The integration test dependencies are installed.

#### Exit criteria

Integration testing is considered complete when:

- Every planned integration test has been executed.
- All tests pass, or any remaining failures have been investigated and documented.
- The stored procedure correctly deletes eligible tasks and their associated relationships.
- The daily event is correctly configured and enabled.
- Automatic event execution has been demonstrated using the temporary test event.
- No critical or high-severity defects remain unresolved.
- Temporary events and test records have been removed.
- The test database is left in a consistent state.

### Next Task suggestion (issue #26)

- Entry: the Next section is on the branch under test; the database settings are exported in the shell; the tables exist (the tests do not create them).
- Exit: every case has a result; the pass and fail criteria are met; defects are filed; the test report ends with a recommendation.

#### Open items

- Decide with the Product Owner whether the suggestion needs a button (US9-A1) and whether the Dashboard must handle a database error (UC11 E2).

### Update a task (issue #27)

- Entry: the Update form and the Edit page are on the branch under test; the database settings are exported in the shell; the tables exist (the integration tests do not create them).
- Exit: every case has a result; the pass and fail criteria are met; defects are filed; the test report ends with a recommendation.

#### Open items

- None beyond the shared items in this document.

### Delete a task (UC10)

- **Entry**: Test environment variables are set; the test database is reachable and is separate from the team's working database; schema initializes cleanly via `flask_app.initialize_database()`; `/delete`, `/manage-tasks`, `/tasks`, `/dashboard` and `/login` routes are wired in the app.
- **Exit**: All test cases executed and recorded; pass/fail criteria met; any unexpected failures or defects filed with steps, expected, and actual results; test report/evidence captured for the merge request.

### Tomorrow dashboard (issue #29)

- Entry: the Tomorrow section and fragment are on the branch under test; the database settings are exported in the shell; the tables exist (the integration tests do not create them).
- Exit: every automated case has a result; S-TMRW-01 has been run by a person; the pass and fail criteria are met; defects are filed; the test report ends with a recommendation.

#### Open items

- Run S-TMRW-01.
- Decide with the Product Owner whether the Dashboard must handle a database error (UC13 E2).
- Correct UC13 Al3's wording in the requirements doc.

## Environment

### Users in the database structure (issue #16)

- Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0 and pymysql [version, from `pip show pymysql`].
- Database: MySQL 8.4.11 on the tester's own Aiven service, separate from the team's service. Tests use a dedicated database named se101_test on it.
- Connection settings (host, port, user, password, database name, CA certificate path) and a Flask secret key are set as environment variables before the tests start. The team's .env and credentials are not used.
- The test file refuses to run unless the database name contains 'test', so a misconfigured run cannot touch real data.
- Tests create their own tables in the test database and drop them afterwards. A transaction rollback is not enough, because CREATE TABLE commits implicitly in MySQL.
- Each test starts from an empty database and does not depend on the others. The suite is also run in random order (pytest-randomly) to check this.
- The tests never connect to the team's Aiven service.
- Known difference: the team's service may run a different MySQL version, which could affect default case handling (relevant to T-DB-10).
- Code under test: branch 16-adding-users-to-the-database-structure at commit [hash, from `git rev-parse HEAD`].

### User authentication (issue #17)

#### 2.4 Test Environment

| Component | Configuration |
|---|---|
| Operating System | Ubuntu under WSL |
| Programming Language | Python 3.14.4 |
| Testing Framework | pytest 9.1.1 |
| Web Framework | Flask |
| Authentication | Flask-Login |
| Database | Aiven MySQL |
| Database Name | `team_08` |
| Database Connection | Application's `get_connection()` function |
| HTTP Testing | Flask test client |
| Database Mocking | None |
| CSRF Protection | Disabled for automated test requests |

#### 5. Test Data Management

##### 5.1 Temporary Accounts

The automated tests create temporary accounts for scenarios requiring registered users.

Each temporary account receives a uniquely generated username using Python's `uuid` module.

This reduces the likelihood of conflicts with existing application accounts and supports repeated test execution.

##### 5.2 Database Integration

All authentication tests use the configured real MySQL database.

The test suite does not replace database connections with mocks.

Tests verify database state using actual SQL queries, including:

- `SELECT 1`
- `SHOW COLUMNS FROM Users`
- `SELECT ... FROM Users WHERE username = %s`
- `SELECT COUNT(*) FROM Users WHERE username = %s`

##### 5.3 Test Cleanup

After each test involving a temporary account, the corresponding account is removed from the `Users` table.

Cleanup uses the uniquely generated username to target the test account.

The tests are designed to avoid modifying existing user accounts or their task records.

Because the tests operate on a real database, interrupted runs, database failures, or unexpected referential constraints may still require manual inspection or cleanup.

##### 5.4 Shared Database Considerations

The test suite can run against the team's shared `team_08` database.

Tests temporarily insert and delete user records, so team members must coordinate their use of the shared database.

A dedicated integration-test database remains preferable when available.

### Tags in the database (issue #18)

- Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0 and pymysql 1.2.3.
- Database: MySQL 8.4.11 on the tester's own Aiven service, separate from the team's service. Tests use a dedicated database named se101_test on it.
- Connection settings (host, port, user, password, database name, CA certificate path) and a Flask secret key are set as environment variables before the tests start. The team's .env and credentials are not used.
- The test file refuses to run unless the database name contains 'test', so a misconfigured run cannot touch real data.
- Each test drops TaskTags, Tags, ToDoData and Users (in that order, because of the foreign keys) before and after it runs, so the tag tests must never be pointed at the team's database. A transaction rollback is not enough, because CREATE TABLE commits implicitly in MySQL.
- Each test starts from an empty database and does not depend on the others. The suite is also run in random order (pytest-randomly) to check this.
- The tests never connect to the team's service.
- Known difference: the team's service may run a different MySQL version, which could affect default case handling (relevant to the case-difference item in not covered).
- Code under test: branch issue-18-tags-in-db at commit [hash, from `git rev-parse HEAD`].

### Upcoming Week dashboard (issue #19)

#### Environment and test data management

- Use the project's Flask application and pytest under WSL/Ubuntu with `pymysql` and a real MySQL database. Confirm package versions with the local environment rather than assuming them.
- Required environment variables:
  - `SE101_DB_HOST`
  - `SE101_DB_PORT`
  - `SE101_DB_NAME`
  - `SE101_DB_USER`
  - `SE101_DB_PASSWORD`
  - `SE101_DB_CA`
  - `FLASK_SECRET_KEY`
- Do not commit credentials or certificates.
- The earlier integration test file requires `SE101_DB_NAME` to contain `test` and checks the connected database name. It creates unique temporary users and tasks and removes only its own test users afterward. It does not drop or reset tables.
- Use dates relative to the current date to cover overdue, today, tomorrow, day +6, and day +7.
- Avoid runs spanning midnight, or control the clock in a dedicated test environment.
- Do not run destructive test suites against the shared `team_08` database. Maintain a disposable dedicated test database where possible.

### Today dashboard (issue #20)

- Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, Flask 3.1.3, WSL Ubuntu.
- The unit tests replace the database with mocks, so they need no database connection, but the app's settings must be exported before import.
- The tests freeze "today" through mocks, so they do not depend on the time of day they run.
- Integration tests (`tests/test_today_integration.py`): every `SE101_DB_*` setting and `FLASK_SECRET_KEY` exported (the file skips itself otherwise). They run on the team database, following `tests/test_update_integration.py`: each test creates two temporary users (`today20_owner_...`, `today20_other_...`) and deletes only those users afterwards; their tasks and tags go with them through `ON DELETE CASCADE`. They never create, drop or clear tables. T-TOD-38 replaces `db.get_connection` only inside the test and puts it back before the users are deleted.
- Both files log in by writing the Flask-Login session keys (`_user_id`, `_fresh`) directly. CSRF protection is off for test requests, except in T-TOD-35, which turns it on for that test only.

### View all tasks (UC6) (v2)

- **Runtime & tooling**: Python 3.14.4, `pytest` 9.1.1, `pymysql`, `pytest-cov` (confirm exact package versions via `pip show` in the test environment).
- **Database & app config**: Real MySQL test database (`SE101_DB_HOST`, `SE101_DB_PORT`, `SE101_DB_USER`, `SE101_DB_PASSWORD`, `SE101_DB_NAME`, `SE101_DB_CA`) and `FLASK_SECRET_KEY` exported before importing `app` and `db`. Flask test config sets `TESTING=True` and `WTF_CSRF_ENABLED=False`.
- **Isolation & cleanup**: Session fixture drops `TaskTags`, `Tags`, `ToDoData`, `Users` in foreign-key order and runs `initialize_database()`; each test starts and ends with `DELETE FROM Users` and uses `uuid`-based usernames and synthetic session cookies (`_user_id`, `_fresh`).
- **Timing sensitivity**: `T-ALL-13` measures wall-clock time (`time.perf_counter()`) including network latency to MySQL, so results depend on network/host conditions.

### Filter all tasks by tags (UC12)

- **Runtime & tooling**: Python 3.12, `pytest` 9.2.0, `pymysql`, Flask, Flask-Login, Flask-WTF, `pytest-cov`
- **Database & app config**: Real MySQL test database (`SE101_DB_HOST`, `SE101_DB_PORT`, `SE101_DB_USER`, `SE101_DB_PASSWORD`, `SE101_DB_NAME`, `SE101_DB_CA`) and `FLASK_SECRET_KEY` exported in the shell before importing `app` and `db`. Shell values take priority over `.env`, which points at the team's service. Flask test config sets `TESTING=True` and `WTF_CSRF_ENABLED=False`.
- **Isolation & cleanup**: Session fixture drops `TaskTags`, `Tags`, `ToDoData`, `Users` in foreign-key order and runs `initialize_database()`; each test starts and ends with `DELETE FROM Users` and uses `uuid`-based usernames and synthetic session cookies (`_user_id`, `_fresh`). Data is written with plain SQL, not through the app's add or update functions.
- **Results recorded so far**: All 26 tests passed, and the existing `test_all_tasks_view_integration.py` (21 tests) passed, on a local MariaDB 10.11 service with TLS, not on the team's service. Run on the team's service and record the result.
- **Timing sensitivity**: `T-FLT-26` measures wall-clock time (`time.perf_counter()`) including network latency to MySQL, so results depend on network/host conditions. Only the request is timed; the HTML parsing is not.

### Add task on the Edit Task page (issue #23)

- Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0 and pymysql 1.2.3 (as in the earlier plans; confirm with `pip show`).
- Database: MySQL 8.4.11 on the tester's own Aiven service, separate from the team's. Tests use a dedicated database named se101_test on it.
- Connection settings and the Flask secret key are set as environment variables before the tests start. The team's credentials are not used.
- Importing the app needs FLASK_SECRET_KEY, and importing db.py needs SE101_DB_CA, even for a local database. Both are set before the first import. This applies to the dev's unit tests too, which import the app but do not connect.
- The app loads Project/.env on import and fills in any variable that is not already set. If one variable is missing, a run could mix in the team's value. So the integration test file checks, before the first connection, that every connection variable is set in the shell and that the database name contains 'test', and it refuses to run otherwise.
- Tests go through the Flask test client and the real database, with no mocks. The form's security token check is switched off for test requests.
- Each test starts from an empty database and does not depend on the others. The suite is also run in random order (pytest-randomly) to check this.
- Tests that need a user create a temporary one with a unique name and remove it afterwards.
- Known difference: the team's service may use a different collation, which affects the letter-case results in T-ADD-07 and T-ADD-29.
- Code under test: branch issue-23-add-fcn (merge request !23).

### Automatic database cleanup (issue #24)

#### Hardware and software

Testing requires:

- A computer capable of running the Flask application and pytest.
- Python and the project's required dependencies.
- MySQL database access through the team's Aiven-hosted MySQL service.
- MySQL support for stored procedures and the Event Scheduler.
- The project's existing database schema.
- The project's integration test suite using pytest.

#### Database configuration

All integration tests will run against a dedicated MySQL test database. The database name must clearly identify it as a test database, and the tests will check the selected database before making changes.

The database must have the MySQL Event Scheduler enabled (`event_scheduler = ON`). The database account must have the privileges required to create, inspect, and drop stored procedures and events, as well as insert and delete test records.

The cleanup event must execute with a valid definer that has the necessary permissions to call the stored procedure and delete records from `TaskTags` and `ToDoData`.

#### Test data management

Tests will create dedicated test users and tasks rather than modifying existing records. Test usernames will be unique to avoid conflicts with previous test runs.

Test data will include:
- Finished tasks older than six months.
- Finished tasks within the last six months.
- Unfinished tasks with old dates.
- Tasks with associated tags and `TaskTags` relationships.
- Tag records that should remain after task deletion.

The tests will use controlled timestamps to verify the six-month cutoff accurately.

Because the cleanup procedure performs its own transaction and may commit changes, tests will not rely solely on rolling back an enclosing test transaction. Instead, test records will be explicitly deleted during teardown.

The temporary one-second test event will always be dropped after the automatic execution test, including when an assertion fails. Test users, tasks, and associated relationships will also be removed.

The permanent daily event and stored procedure will not be removed during normal test cleanup, since they are the database objects whose existence and configuration are being tested.

These precautions ensure that the integration tests do not affect production data and leave the test database in a consistent state.

### Next Task suggestion (issue #26)

- Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, pymysql 1.2.3, Flask 3.1.3, WSL Ubuntu.
- Database: the MySQL database named by `SE101_DB_NAME` on the team's Aiven service, with the tables already created. The file skips itself if any connection setting is missing from the shell.
- Test data: each test creates a temporary user with a unique name and their tasks, and deletes only that user afterwards. The tests never create, drop or empty tables.

### Update a task (issue #27)

- Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, pymysql 1.2.3, Flask 3.1.3, WSL Ubuntu.
- Database: the MySQL database named by `SE101_DB_NAME` on the team's Aiven service, with the tables already created. The integration file skips itself if any setting is missing from the shell.
- Test data: each integration test creates two temporary users (`upd27_owner_...`, `upd27_other_...`, or `upd63_owner_...`, `upd63_other_...` in the prefill file) and deletes only those users afterwards; their tasks and tags go with them through `ON DELETE CASCADE`. The tests never create, drop or change tables.
- The unit tests mock the database and need only the app's settings exported before import.

### Delete a task (UC10)

- **Runtime & tooling**: Python 3.12, `pytest` 9.2.0, `pymysql`, Flask, Flask-Login, Flask-WTF, `pytest-cov`
- **Database & app config**: Real MySQL test database (`SE101_DB_HOST`, `SE101_DB_PORT`, `SE101_DB_USER`, `SE101_DB_PASSWORD`, `SE101_DB_NAME`, `SE101_DB_CA`) and `FLASK_SECRET_KEY` exported before importing `app` and `db`. `SE101_DB_NAME` must contain `"test"` (for example `se101_test`), and the database user needs permission on it. Flask test config sets `TESTING=True` and `WTF_CSRF_ENABLED=False`, except in `T-DEL-17`, which turns CSRF protection on for that test only.
- **Isolation & cleanup**: Session fixture drops `TaskTags`, `Tags`, `ToDoData`, `Users` in foreign-key order and runs `initialize_database()`; each test starts and ends with `DELETE FROM Users` and uses `uuid`-based usernames and synthetic session cookies (`_user_id`, `_fresh`). Test data is inserted, and results are read back, with direct SQL rather than through the app.
- **Run command**: `pytest tests/test_delete_integration.py -v`

### Tomorrow dashboard (issue #29)

- Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, pymysql 1.2.3, Flask 3.1.3, WSL Ubuntu.
- Database: the MySQL database named by `SE101_DB_NAME` on the team's Aiven service, with the tables already created. The integration file skips itself if any connection setting is missing from the shell.
- Test data: each test creates temporary users with unique names and their tasks, and deletes only those users afterwards (their tasks go with them through `ON DELETE CASCADE`). The tests never create, drop or empty tables.
- Dates are computed from the current date, so a run that crosses midnight can fail once.
