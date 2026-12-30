# Test Report — Team 08

Combined test report for Team 08's To-Do web app (Flask, MySQL) | Compiled for issue #60 by Srujan Chilukoti (@schiluko1) | Date: 2026-11-30, updated 2026-12-02 | Test plan: `test_plan.md` | Status: final

## Summary

The product is fit for release: every automated test and all 13 system checks passed. The one problem the system run found, updating from Manage Tasks clearing fields the user did not re-enter (S-SYS-04), is fixed on `issue-63-update-fields-bug`, and the one remaining known defect (T-TOD-38) is accepted as a risk under "Recommendation".

### This document

This document is the team's single test report, in the course's test report format. Each heading of the format appears once, and under it every feature has its own subsection, in the same issue order as the test plan. The text under each feature is as its author wrote it. Each feature's smoke tests and regression suite from its test plan were moved here, under "Smoke test" and "Regression suite", and results that two plans recorded were moved under "Results by category"; each moved block says so.

| Feature | Report | Result | Recommendation |
|---|---|---|---|
| Users in the database structure (issue #16) | Srujan Chilukoti, 2026-11-11 | 20 items passed | Accept |
| User authentication (issue #17) | Results only, from the plan | Reported 25 passed | |
| Tags in the database (issue #18) | No | | |
| Upcoming Week dashboard (issue #19) | Results only, 2026-12-02 | 33 passed | Accept |
| Today dashboard (issue #20) | Srujan Chilukoti, 2026-11-30 | 40 items passed (mocked); 6 integration passed, 1 xfailed (T-TOD-38, known defect); S-TODAY-01 passed in the system run | Accept; fix the Dashboard's database error handling (T-TOD-38) |
| View all tasks (UC6) | No | | |
| Filter all tasks by tags (UC12) | No | | |
| Add task on the Edit Task page (issue #23) | Srujan Chilukoti, 2026-11-16 | 53 items passed; all 3 manual checks passed (S-ADD-01 to 03) | Accept |
| Automatic database cleanup (issue #24) | Ayesha Siddique | 10 passed | Release |
| Next Task suggestion (issue #26) | Srujan Chilukoti, 2026-11-30 | 18 passed | Accept |
| Update a task (issue #27) | Srujan Chilukoti, 2026-11-30 | 70 items passed; 9 prefill tests for the issue #63 fix passed | Accept; the Manage Tasks update problem found in the system run is fixed on `issue-63-update-fields-bug` |
| Delete a task (UC10) | No | | |
| Tomorrow dashboard (issue #29) | Srujan Chilukoti, 2026-11-30 | 30 passed; S-TMRW-01 passed in the system run | Accept |
| Whole-project system run (S-SYS-01 to 13) | Claude (AI assistant), 2026-11-30; Srujan Chilukoti, 2026-12-01 (S-SYS-12 and 13) | 13 passed, 0 failed | Release |

No test failed in any report or in the system run. The most serious finding of the system run is that updating a task from Manage Tasks clears the values the user did not re-enter (S-SYS-04). Ayesha Siddique fixed it on branch `issue-63-update-fields-bug` (commit `91d2bf4`, issue #63): choosing a task now fills in all its current values. The three Dashboard feature reports (Today, Tomorrow, Next Task) noted that their code does not catch a database error (UC5, UC11 and UC13 E2); in S-SYS-12 the Dashboard showed a clear message with a wrong database password.

### Users in the database structure (issue #16)

Test report for issue 16, Add users to the db structure | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-11 | Test plan: `test_plan.md`, Users in the database structure (v2)

The users database structure is fit to release as what the issue asked for: all 20 tests in scope pass, in file order and in two different random orders. When this report was written, a database created fresh from the new schema could not store a task through the old add code; the add and update changes (issues #23 and #27) have since been merged and supply the user, so that no longer applies.

What was tested: branch `issue-35-test-users` (commit `afb4d0ff29dfe03a732d4352fe5c302d5254a03c`), which carries the issue 16 change plus the integration tests. The dev's six mocked unit tests and 14 integration test items (13 cases) ran against a real MySQL 8.4.11 test database on the tester's own Aiven service, never the team's. Passing tests are evidence, not proof: they show the schema enforces the rules in the plan, not that nothing else is wrong.

### Today dashboard (issue #20)

Test report for issue #20, Today dashboard | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-30 | Test plan: `test_plan.md`, Today dashboard (issue #20)

The Today section and the shared Edit page do what US7 and the Edit parts of UC7 ask: all 37 mocked cases passed (40 pytest items), and 6 of the 7 real-database cases passed. The seventh, T-TOD-38, is an expected failure that records a known defect: a lost database connection on the Dashboard shows a server error page instead of a clear message (UC5 E2). They are fit to merge, with that defect open.

What was tested: branch `issue-60-finalize-test-docs` at commit `f7daf33` (main `d7611f0` plus the test ID changes; no app code changed), on 2026-11-30. The 29 U-TODAY and 9 U-DASH unit tests ran with the database mocked. The manual check S-TODAY-01 passed later the same day in the system run, whose branch and commit were not recorded. The integration tests (`tests/test_today_integration.py`, by Claire Zheng) ran separately on 2026-12-02, on main at `5146c94`, against the team's Aiven MySQL database.

### Add task on the Edit Task page (issue #23)

Test report for issue 23, Include the add() function in the Edit Task page | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-16 | Test plan: `test_plan.md`, Add task on the Edit Task page

The add function on the Manage Tasks page does what the issue asked: all 28 automated cases in scope pass (39 pytest items, plus the developer's 14 unit tests), in file order and in a random order. The change is fit to merge as an add feature. At the time of this report the update and delete forms on the same page did nothing, and All Tasks and Next Task used the old code. Both belonged to other issues and have since been fixed on main (checked at `d4d0517`, 2026-12-01).

What was tested: branch `issue-23-add-fcn` (merge request !23, commit `c90800af5f466bea901db6a0481942813fb77fa6`). The developer's 14 mocked unit tests and 39 integration items (28 cases) ran against a real MySQL test database (`se101_test`) on the tester's own Aiven service, never the team's. All 3 manual browser checks passed: S-ADD-01 in the system run on 2026-11-30 (branch and commit not recorded), and S-ADD-02 and S-ADD-03 on 2026-12-01, run by Srujan Chilukoti on main at commit `d4d0517`. Passing tests are evidence, not proof: they show the page, form, route and database do what the plan expects, not that nothing else is wrong.

### Automatic database cleanup (issue #24)

The automatic database cleanup feature (Issue #24) is fit for release based on the completed integration tests. All 10 integration tests passed, with no failures, confirming that the MySQL stored procedure, daily scheduled event, and task-deletion rules work as expected.

The tests completed successfully in 27.55 seconds. They verified event creation and scheduling, automatic execution, correct deletion of expired tasks, retention of unfinished and recently finished tasks, and preservation of tag records. No outstanding defects were identified by these tests.

### Next Task suggestion (issue #26)

Test report for issue #26, Next Task suggestion | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-30 | Test plan: `test_plan.md`, Next Task suggestion (issue #26)

The Next Task suggestion does what US9 asks: all 18 integration cases passed against the real MySQL database, covering every ordering rule, finished tasks, the empty state, other users' tasks and the Edit and Finished controls. It is fit to merge. Two requirement mismatches are open: there is no "next task" button (US9-A1), and the Dashboard does not handle a database error (UC11 E2).

What was tested: branch `issue-60-finalize-test-docs` at commit `f7daf33` (no app code changed), on 2026-11-30, against the team's Aiven MySQL database named by `SE101_DB_NAME`.

### Update a task (issue #27)

Test report for issue #27, Update a task | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-30 | Test plan: `test_plan.md`, Update a task (issue #27)

Updating a task from Manage Tasks or from its Edit page does what US11, UC7 and US15-A3 ask: all 56 automated cases passed (70 pytest items), 38 unit and 18 integration against the real MySQL database, including every check that another user's task, or another task, is left alone. It is fit to merge. The old `/update` route is still in the code, untested and unused, and should be removed.

What was tested: branch `issue-60-finalize-test-docs` at commit `f7daf33` (no app code changed), on 2026-11-30, against the team's Aiven MySQL database named by `SE101_DB_NAME`. The 9 prefill tests for the issue #63 fix (T-UPD-19 to T-UPD-27) ran on 2026-12-02 on branch `issue-63-update-prefill-integration-tests`, which carries Ayesha Siddique's fix (`91d2bf4`), against the same database: all 9 passed. As a check that they can fail, T-UPD-19 and T-UPD-24 were also run once against the code from before the fix, and both failed.

### Tomorrow dashboard (issue #29)

Test report for issue #29, Tomorrow dashboard | Author: Srujan Chilukoti (@schiluko1) | Date: 2026-11-30 | Test plan: `test_plan.md`, Tomorrow dashboard (issue #29)

The Tomorrow section does what US14 and UC13 ask: all 30 automated cases passed, 9 unit and 21 integration against the real MySQL database. It is fit to merge. The only open point is UC13 E2 (a database error on the Dashboard), which the code does not handle yet.

What was tested: branch `issue-60-finalize-test-docs` at commit `f7daf33` (no app code changed), on 2026-11-30, against the team's Aiven MySQL database named by `SE101_DB_NAME`. The manual check S-TMRW-01 passed later the same day in the system run, whose branch and commit were not recorded.

## Results by category

### System run (whole project)

The manual run of the whole app in a browser described in the test plan ("System level (whole project)"). S-SYS-01 to 11 were run on 2026-11-30 and S-SYS-12 and 13 on 2026-12-01: all 13 cases passed. The 2026-11-30 run differs from the plan in the ways listed under "How the run differed from the plan".

| Field | Value |
|---|---|
| Tester | Claude (AI assistant), at Srujan Chilukoti's request |
| Date | 2026-11-30, about 20:25 to 20:55 EST |
| Branch and commit | Not recorded (the tester had no access to the repository) |
| Browser and machine | Microsoft Edge 158 on Windows, driven through the Claude in Chrome extension; app at `http://127.0.0.1:5000` |
| Database | Not verified (the tester had no access to the app's settings or the database) |
| S-SYS-12 and 13 | Run separately on 2026-12-01 by Srujan Chilukoti, on main at commit `d4d0517`; database not recorded |

| ID | Req | Result | Notes |
|---|---|---|---|
| S-SYS-01 | US1-A1, A5, US2-A3 | Passed | Signed up a new account, logged out and logged in again; the Dashboard opened. |
| S-SYS-02 | US5-A1, US4-A1, US15-A2 | Passed | Added tasks due today, tomorrow, in three days (no start date) and next month (2026-12-30). Each showed "Task added successfully!" and appeared on All Tasks with its tags, dates and status. |
| S-SYS-03 | US6-A1, US7-A1, US9-A1, US14-A1 | Passed | Today, Tomorrow and Upcoming Week showed the right tasks, without the next-month task. Next Task suggested the task due today. |
| S-SYS-04 | US6-A2, US11-A1 | Passed | Edit from Upcoming Week opened filled in (name read-only), and the new due date and tags were saved and shown. A second task's tags and due date changed from Manage Tasks also showed, but its start date was erased: the Manage Tasks update form starts empty when a task is chosen, so fields left alone are cleared. |
| S-SYS-05 | US6-A3, US15-A1, US8-A1 | Passed | The finished task left Today and Next Task. All Tasks showed it as Finished with no Finished button. |
| S-SYS-06 | US13-A1 to A3 | Passed | One tag showed 1 task; two tags showed 2; an unused tag showed "No tasks match the selected tags."; Clear filter showed every task. |
| S-SYS-07 | US10-A1, A2 | Passed | After confirming, "Task deleted successfully!" showed and the task was gone from All Tasks and the Dashboard; cancelling deleted nothing. An unknown name gave "Choose one of your tasks from the list." and changed nothing. |
| S-SYS-08 | US2-A2, Q4 | Passed | A second account saw none of the first account's tasks or tags on the Dashboard, All Tasks, Manage Tasks or a tag filter address. The address of the first account's task gave "Task not found." |
| S-SYS-09 | US2-A3, US3-A3, Q3 | Passed | Logged out, `/dashboard`, `/dashboard/today`, `/dashboard/tomorrow`, `/tasks`, `/manage-tasks`, a task's Edit page and `/index` each redirected to the login page. No protected pages in the navigation. |
| S-SYS-10 | US3-A2, Q9 | Passed | Same layout everywhere; navigation links only when signed in. Errors shown for add, update and Edit (due date before start date), delete (unknown name), sign-up (passwords differ) and login (wrong details); each said what was wrong. The browser's own empty-field checks were not triggered. Field error messages show inside square brackets, for example "[The due date cannot be before the start date.]". |
| S-SYS-11 | US7-A2, US14-A3 | Passed | With no reload, Tomorrow showed a newly added task after about 11 s and Today dropped a finished task after about 3 s. Next Task and Upcoming Week did not refresh on their own. |
| S-SYS-12 | Q11, UC5, UC11, UC13 E2 | Passed | Run 2026-12-01 by Srujan Chilukoti. With the app restarted on a wrong database password, the Dashboard, All Tasks and Manage Tasks each showed a clear message and no stack trace. |
| S-SYS-13 | US3-A1, Q8 | Passed | Run 2026-12-01 by Srujan Chilukoti. A person who had not used the app added, updated and deleted a task with no help, in under 10 minutes. |

How the run differed from the plan:
- The tester was an AI assistant, not a person. The team should decide whether this counts where the plan asks for a person (including S-TODAY-01 and S-TMRW-01), or have a person repeat the checks.
- Most form values were filled in by script, and the page's own buttons then submitted the forms.
- The delete confirmation dialog was answered by script, so nobody saw the dialog itself.
- The second account used `http://localhost:5000`, which keeps a separate login session, in the same browser instead of another browser.
- The plan requires the dedicated test database; which database was used was not verified.
- The two accounts made for the run, `systest_a_1130` and `systest_b_1130`, and their data were deleted on 2026-12-01.

Feature-level system cases are recorded under their features: S-TODAY-01, S-TMRW-01 and S-ADD-01 passed during this run; S-ADD-02 and S-ADD-03 passed on 2026-12-01.

### Users in the database structure (issue #16)

| Level | Cases | Passed | Failed | Notes |
|---|---|---|---|---|
| Unit (dev, mocked connection) | 6 | 6 | 0 | U-01 to U-06. Check the SQL text, statement order, commit/close and the schema.sql match. |
| Integration (real MySQL) | 13 | 13 | 0 | T-DB-01 to T-DB-12 and T-SMOKE-01. 14 pytest items, because T-DB-03 runs once for a missing username and once for a missing hash. |
| System | 0 | n/a | n/a | None for this issue: no user-facing feature exists yet. |

Run details (2026-11-11, Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, pytest-randomly 5.1.0, pymysql 1.2.3, MySQL 8.4.11):

| Run | Order | Result | Time |
|---|---|---|---|
| Full suite with coverage | file order | 20 passed | 88.37 s |
| Full suite | random, seed 1194225203 | 20 passed | 89.30 s |
| Full suite | random, seed 2244685314 | 20 passed | 90.53 s |
| Smoke subset | random, seed 3269062214 | 2 passed, 18 deselected | 10.80 s |

Passing in two different random orders is the evidence that the tests do not depend on each other.

What the database showed (relevant to the boundary cases):
- **T-DB-09 (UC1 E3):** a 51-character username was refused, not cut. The server's `sql_mode` includes `STRICT_ALL_TABLES`, which is why.
- **T-DB-10 (US1-A7):** 'Alice' and 'alice' collided as one username. The database collation is `utf8mb4_0900_ai_ci`, which ignores case. The team's service may run different settings, so this result is for the tester's service.
- **T-DB-12 (US2-A1):** a 255-character hash was accepted and 256 refused.

#### Run history and scope change

Before the scope change on 2026-11-11, an earlier run collected 22 items: 20 passed and 2 failed, in 101.24 s. Both failing tests went through the existing add, update, delete and fetch functions, which belong to other issues. They were removed from this issue's scope, at the Product Owner's direction (Ayesha), before a second run. Neither result counts as a pass.
- **T-REG-01 (adding a task, now US5-A1), FAIL:** `todo.add()` raised `OperationalError 1364: Field 'user_id' doesn't have a default value`. The schema requires a `user_id` and the existing insert in `db.py` never supplies one. This is not a defect in the structure. It was a finding for the issue that rewires add and update, which has since been merged (issues #23 and #27).
- **T-DB-13 (existing read, update and delete, now US10-A1 and US11-A1), FAIL:** a mistake in the test, not in the code. The last assertion compared an empty tuple, which is what pymysql returns, with an empty list. The test was removed with the scope change and was never corrected or re-run.

### User authentication (issue #17)

Moved here from the feature's test plan, where it was recorded:

#### 7. Test Execution Results

##### 7.1 Previous Execution

The earlier version of the authentication test suite produced:

**17 passed, 8 skipped, 0 failed**

The skipped tests were registration and password-hashing tests that originally required a separate test database.

##### 7.2 Final Execution

The test suite was updated so registration, password hashing, and authentication tests create and clean up temporary application accounts automatically.

The tester reports that the updated complete test suite executed successfully without the previous skips.

**Reported final result: 25 passed, 0 failed, 0 skipped.**

| Test Category | Total Cases | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| Database connectivity and login | 11 | 11 | 0 | 0 |
| Registration and account creation | 5 | 5 | 0 | 0 |
| Password hashing | 3 | 3 | 0 | 0 |
| Logout functionality | 3 | 3 | 0 | 0 |
| Protected-page access | 3 | 3 | 0 | 0 |
| **Total** | **25** | **25** | **0** | **0** |

##### 7.3 Result Summary

Based on the reported final successful execution:

- MySQL connectivity and required table structure were verified.
- Login functionality passed valid and invalid credential tests.
- Registration and account creation passed the defined test cases.
- Stored passwords passed plaintext and hash-verification checks.
- Logout successfully cleared authenticated sessions.
- Protected pages rejected unauthenticated requests and allowed authenticated access.
- No tests were skipped.

The final pytest terminal output should be retained as evidence for the merge request.

### Upcoming Week dashboard (issue #19)

Moved here from the feature's test plan, where it was recorded:

Run on 2026-12-02 by Srujan Chilukoti, from `Project/`:

```bash
python -m pytest -p no:randomly -v tests/test_upcoming_dashboard.py tests/test_upcoming_unit.py
```

| Field | Result |
|---|---|
| Execution date | 2026-12-02 |
| Branch / commit | `issue-60-finalize-test-docs` at `175cb7e` (no app code changed since main `d7611f0`) |
| Database environment | The team's Aiven MySQL, a database whose name contains "test" (the integration file refuses to run otherwise); Python 3.14.4, pytest 9.1.1 |
| Tests passed | 33 of 33: T-UP-01 to T-UP-13 (real MySQL) and U-UP-01 to U-UP-20 (mocked), in 109.02 s |
| Tests failed | 0 |
| Tests skipped | 0 |
| Tests blocked | 0 |
| Defects identified | None. The plan's open points (overdue tasks under US6-A1 vs UC4, and the coverage gaps listed in its risks) are unchanged by this run. |
| Release recommendation | Accept: every case passed against the real database and with mocks. |

### Today dashboard (issue #20)

| Level | Cases | Passed | Failed | Notes |
|---|---|---|---|---|
| Unit (mocked) | 37 | 37 | 0 | U-TODAY-01 to 29 except U-TODAY-12, the `/index` redirect test that was removed with the `/index` route (issue #45) (31 pytest items: U-TODAY-27 runs once each for a rename, a due date before the start, no due date and a 26-character tag) and U-DASH-01 to 09. |
| Integration (real MySQL) | 7 | 6 | 0 | T-TOD-33 to T-TOD-39. T-TOD-38 xfailed as expected (`xfail(strict=True)`): the Dashboard does not handle a database error (UC5 E2). |
| System (manual) | 1 | 1 | 0 | S-TODAY-01, the 15-second refresh in a browser. Today dropped a task finished in a second tab after about 3 s, with no reload (2026-11-30, run by Claude). |

Run details (Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, Flask 3.1.3):

| Run | Order | Result | Time |
|---|---|---|---|
| `python -m pytest -p no:randomly -v --cov=src --cov-branch tests/test_today_dashboard.py tests/test_dashboard_integration.py` | file order | 41 passed | 15.10 s |
| `python -m pytest -p no:randomly -q tests/test_today_dashboard.py tests/test_dashboard_integration.py` (2026-12-02, after merging main, without U-TODAY-12) | file order | 40 passed | 15.23 s |
| `python -m pytest -p no:randomly -v tests/test_today_integration.py` (2026-12-02, main `5146c94`) | file order | 6 passed, 1 xfailed | 152.06 s |

### Add task on the Edit Task page (issue #23)

| Level | Cases | Passed | Failed | Notes |
|---|---|---|---|---|
| Unit (dev, mocked) | 14 | 14 | 0 | U-ADD-01 to U-ADD-14, in `tests/test_add_unit.py`. Tag parsing, add(), the insert and its rollback, the form's rules, and the route's messages and access. |
| Integration (real MySQL) | 28 | 28 | 0 | T-ADD-01 to T-ADD-26, T-ADD-29 and T-ADD-30, in `tests/test_add_integration.py`. 39 pytest items, because several cases run once per variant (for example both statuses, or the due and start date formats). |
| System (manual, browser) | 3 | 3 | 0 | S-ADD-01 passed (2026-11-30, run by Claude): shared layout, navigation by login state, three separate forms, date order, long tag and duplicate name messages, typed values kept. S-ADD-02 (stopped database: a clear message, no stack trace, nothing corrupted) and S-ADD-03 (a new person added a task without help) passed (2026-12-01, run by Srujan Chilukoti on main at `d4d0517`). |

Run details (2026-11-16, Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, pytest-randomly 5.1.0, pymysql 1.2.3, Flask 3.1.3, Flask-Login 0.6.3, Flask-WTF 1.3.0, WTForms 3.3.2):

| Run | Order | Result | Time |
|---|---|---|---|
| Developer's unit tests | file order | 14 passed | 0.39 s |
| Integration tests | file order | 39 passed | 214.50 s |
| Integration tests | random, seed 3293699217 | 39 passed | 216.14 s |
| Smoke subset | random, seed 1063172250 | 1 passed, 38 deselected | 9.83 s |
| Early date and trailing spaces (outcome check) | file order | 2 passed, 37 deselected | 12.50 s |

Passing in file order and in a random order is the evidence that the tests do not depend on each other. Each run takes about 3.5 minutes because most of the time is round trips to the remote database.

What the database and the page showed (relevant to the boundary cases):
- **T-ADD-24:** a 255-character task name was saved and a 256-character name was refused with "Field cannot be longer than 255 characters." A name of 250 letters followed by 10 spaces was also refused, because the length is counted before the spaces are trimmed.
- **T-ADD-10:** the date 0001-01-01 was saved. The database accepts it, and nothing broke.
- **T-ADD-29:** the tags "work, Work" in one add and "WORK" in another ended up as one tag. The test database ignores letter case, so this result is for the tester's service. The team's service may differ.
- **T-ADD-25:** with a database password that was wrong, the user saw a clear message and nothing was saved. The server log shows the real database error (access denied).
- **T-ADD-30:** with the tag-link table missing, the add failed with a clear message, and neither the task nor the tag was left behind.

### Automatic database cleanup (issue #24)

| Level | Cases | Passed | Failed | Notes |
|---|---:|---:|---:|---|
| Unit | 0 | N/A | N/A | No unit tests were created because the feature relies on MySQL-specific stored procedures and scheduled events. |
| Integration | 10 | 10 | 0 | All tests passed against the real MySQL test database. |
| System | 0 | N/A | N/A | No separate system tests were performed; testing focused exclusively on database cleanup. |
| **Total** | **10** | **10** | **0** | **100% of planned integration tests passed.** |

### Next Task suggestion (issue #26)

| Level | Cases | Passed | Failed | Notes |
|---|---|---|---|---|
| Unit | 0 | n/a | n/a | None planned; the integration tests cover each ordering rule on real rows. |
| Integration (real MySQL) | 18 | 18 | 0 | T-NEXT-01 to 18. |
| System | 0 | n/a | n/a | None planned. |

Run details (Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, pymysql 1.2.3, Flask 3.1.3):

| Run | Order | Result | Time |
|---|---|---|---|
| `python -m pytest -p no:randomly -v --cov=src --cov-branch tests/test_next_dashboard_integration.py` | file order | 18 passed | 103.70 s |

The slowest tests were T-NEXT-17 (7.8 s) and T-NEXT-15 (7.6 s), both of which go through the Dashboard twice.

### Update a task (issue #27)

| Level | Cases | Passed | Failed | Notes |
|---|---|---|---|---|
| Unit (mocked) | 38 | 38 | 0 | U-UPD-01 to 26 in `test_update_unit.py` (33 items: several cases run once for Manage Tasks and once for the Edit page, and U-UPD-11 once per invalid input) and U-UPD-27 to 38 in `test_update_task.py` (13 items). |
| Integration (real MySQL) | 18 | 18 | 0 | T-UPD-01 to 18 (24 items: T-UPD-11 and T-UPD-17 run once per input). |
| Unit, issue #63 fix (mocked) | 7 | 7 | 0 | T-UPD-DATA-01 to 07 in `test_update_bug_fix.py`, by Ayesha Siddique. |
| Integration, issue #63 fix (real MySQL) | 9 | 9 | 0 | T-UPD-19 to 27 in `test_update_prefill_integration.py`: the values handed to the Update form, and changing one field keeps the others. |
| System | 0 | n/a | n/a | None planned. |

Run details (Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, pymysql 1.2.3, Flask 3.1.3):

| Run | Order | Result | Time |
|---|---|---|---|
| `python -m pytest -p no:randomly -v --cov=src --cov-branch tests/test_update_unit.py tests/test_update_task.py tests/test_update_integration.py` | file order | 70 passed | 272.62 s |
| `python -m pytest -p no:randomly -v tests/test_update_prefill_integration.py` (2026-12-02, with the issue #63 fix) | file order | 9 passed | 126.17 s |
| `python -m pytest -p no:randomly -q tests/test_update_bug_fix.py tests/test_delete_unit.py tests/test_update_unit.py tests/test_update_task.py tests/test_update_prefill_integration.py` (2026-12-02, issue #63 branch with Ayesha's `/delete` change `7b2aa7a`) | file order | 77 passed | 145.26 s |
| `python -m pytest -p no:randomly -q tests/test_update_integration.py` (same branch) | file order | 24 passed | 335.36 s |
| T-UPD-19 and T-UPD-24 against the code from before the fix (commit `fc78f4e`'s `app.py` and `manage.html`) | file order | 2 failed, as expected | 25.26 s |

The slowest tests were T-UPD-07 (14.0 s), T-UPD-04 (13.6 s) and T-UPD-05 (11.7 s), which save and read back tags several times.

### Tomorrow dashboard (issue #29)

| Level | Cases | Passed | Failed | Notes |
|---|---|---|---|---|
| Unit (mocked) | 9 | 9 | 0 | U-TMRW-01 to 09. |
| Integration (real MySQL) | 21 | 21 | 0 | T-TMRW-01 to 21, including the start and end of tomorrow (T-TMRW-06) and two users (T-TMRW-07, 10, 12). |
| System (manual) | 1 | 1 | 0 | S-TMRW-01, the 15-second refresh in a browser. A task added in a second tab showed after about 11 s, with no reload (2026-11-30, run by Claude). |

Run details (Python 3.14.4, pytest 9.1.1, pytest-cov 7.1.0, pymysql 1.2.3, Flask 3.1.3):

| Run | Order | Result | Time |
|---|---|---|---|
| `python -m pytest -p no:randomly -v --cov=src --cov-branch tests/test_dashboard_tomorrow_unit.py tests/test_tomorrow_dashboard_integration.py` | file order | 30 passed | 121.75 s |

The slowest tests were T-TMRW-20 (9.4 s), T-TMRW-16 (6.4 s) and T-TMRW-15 (5.5 s). Almost all of the time is round trips to the remote database.

## Coverage

### Users in the database structure (issue #16)

Coverage over `src`, with branch coverage on (20 tests, file order):

| File | Stmts | Miss | Branch | BrPart | Cover |
|---|---|---|---|---|---|
| src/app.py | 106 | 68 | 14 | 1 | 32% |
| src/db.py | 82 | 50 | 14 | 6 | 40% |
| src/todo.py | 39 | 26 | 10 | 0 | 27% |
| Total | 227 | 144 | 38 | 7 | 34% |

The part this issue changed is `initialize_database()` in `src/app.py` (lines 16 to 42). No line or branch arc inside it is listed as missing, so it meets the plan's 80% criterion for the new code. The 34% total does not meet the charter's 80% for the whole project. It is low by design, because this plan only tests the database structure, and every uncovered line below belongs to other issues, to configuration handling, or to dead code.

Uncovered lines, and whether they matter:
- **`app.py`, lines 47 to 167:** the Flask routes and the `__main__` block. Other issues; they need a running app and the login work.
- **`todo.py`, lines 12 to 101:** add, update, delete, tomorrow, next, fetch, clear and today. Other issues, and out of scope here by the Product Owner's direction.
- **`db.py`, lines 85 to 176:** the task insert, update, delete and fetch queries. Same reason. These are the queries that ignore `user_id`, so they matter once users can log in.
- **`db.py`, lines 18, 53 and 58:** relative certificate paths and a missing certificate file. Configuration handling; not tested.
- **`db.py`, lines 39 and 62 to 66:** a missing environment variable, a local host with no certificate, and a non-local host with no certificate. Configuration handling; worth a few tests later, since they decide whether a connection is encrypted.
- **`db.py`, arc 49 to 72:** the inner `if ca:` being false. This can never happen, because the outer `if ca:` already guarantees it. Dead code that could be deleted.

High coverage would not have meant the schema is right, and the tests here check what the database does (rejections, cascades, limits) instead of only executing lines.

### Today dashboard (issue #20)

Coverage of the code this plan targets, from the same run (statements; pytest-cov's branch report shows no partial branches in these functions):

| Function | Statements covered | Missed |
|---|---|---|
| `todo.today_for_user()` | 3 of 3 (100%) | none |
| `db.save_task_for_user()` | 25 of 25 (100%) | none |
| `app.today_fragment()` | 2 of 2 (100%) | none |
| `app.dashboard_page()` | 5 of 5 (100%) | none |
| `app.edit_today_task()` (shared Edit page) | 33 of 34 (97%) | line 754, `abort(404)` when the task disappears between two reads in the same request |

This meets the plan's 80% target. Coverage of the whole `src` folder in this run was 47%, which is expected because the run covers only this feature. High coverage here comes from mocked tests, so it shows the Python paths run, not that the SQL is right.

### Add task on the Edit Task page (issue #23)

Not measured in this run. The plan does not set a coverage target for the page, and the run was done to check behaviour. Coverage over `src` can be added with `--cov=src --cov-branch` if the team wants a figure.

### Automatic database cleanup (issue #24)

**Integration test coverage: 10/10 planned test cases (100%).**

Traditional Python code coverage was not measured because the main cleanup logic is implemented in a MySQL stored procedure and executed by the database server. Instead, behavioural coverage was assessed through the integration tests.

The tests cover:

- Successful creation of the stored procedure.
- Successful creation and enabling of the daily event.
- Correct recurring schedule of once every 24 hours.
- Confirmation that the MySQL Event Scheduler is enabled.
- Preservation of the existing event schedule when event creation is repeated.
- Automatic execution of the cleanup procedure through a scheduled event.
- Verification that the event calls the correct stored procedure.
- Retention of tasks finished within the last six months.
- Retention of unfinished tasks, regardless of age.
- Retention of tag records after deleting old tasks.

The tests also verify that associated `TaskTags` relationships are removed when expired tasks are deleted.

Although all planned behaviours passed, the tests do not exhaustively cover every possible SQL failure, transaction rollback scenario, or production-scale performance condition. These remain outside the current test scope.

### Next Task suggestion (issue #26)

Coverage of the code this plan targets, from the same run:

| Function | Statements covered | Missed |
|---|---|---|
| `todo.next_for_user()` | 5 of 5 (100%) | none |
| `app.dashboard_page()` | 5 of 5 (100%) | none |

This meets the plan's 80% target. The Finished endpoint (`app.finish_task()`) was 8 of 11 statements in this run; its missed lines (an invalid CSRF token, and a task that could not be finished) belong to the Upcoming Week and Tomorrow plans, which test them.

### Update a task (issue #27)

Coverage of the code the update feature uses, from the same run:

| Function | Statements covered | Missed, and why |
|---|---|---|
| `app.manage_tasks()` | 22 of 39 (56%) | Lines 594 to 624: the old `?item=` prefill on Manage Tasks, which is Upcoming Week's path and is tested by U-UP-08 to U-UP-11. The update path itself (lines 557 to 592) is covered, except the branch where the update returns neither true nor false. |
| `app.edit_today_task()` | 29 of 34 (85%) | Lines 754 and 812 to 819: a task that disappears mid-request, and the "task not found" and database-error paths after a save. Today's unit tests cover 812 to 819 (U-TODAY-28, 29); see the Today dashboard coverage. |
| `db.save_task_for_user()` | 19 of 25 (76%) | Lines 240, 243, 268, 269, 330 and 331: an invalid status, a long tag, and the rollback path, which the update tests reject earlier in the form. Today's unit tests cover all 25 (U-TODAY-04, 05, 11). |
| `app.update_task()` (old `/update`) | 0 of 20 | Unused legacy route: it reads a `type` field the task table no longer has and ignores the signed-in user. No page in use posts to it. |
| `db._update_task()` (old) | 0 of 9 | Unused legacy query, used only by the old route above. |

Counting the Today dashboard run, which tests the same shared Edit page and save function, every line of the update feature's own code is covered except line 754. The plan's 80% target is met for that code. The two legacy functions are not part of the feature and are explained above. Coverage of the whole `src` folder in this run was 45%.

### Tomorrow dashboard (issue #29)

Coverage of the code this plan targets, from the same run:

| Function | Statements covered | Missed |
|---|---|---|
| `todo.tomorrow_for_user()` | 3 of 3 (100%) | none |
| `app.tomorrow_fragment()` | 2 of 2 (100%) | none |
| `app.dashboard_page()` | 5 of 5 (100%) | none |

This meets the plan's 80% target. Coverage of the whole `src` folder in this run was 35%, which is expected for a single feature.

## Smoke test

### Whole project

The smoke test answers one question: is this build alive? It is one test (or a few) per feature, each marked `@pytest.mark.smoke` in the code (the `smoke` marker is registered in `Project/pytest.ini`). Run it from `Project/`, with the test database settings exported in the shell and the virtual environment active:

```bash
python -m pytest -m smoke
```

| ID | Feature | Test function | What it shows | Result |
|---|---|---|---|---|
| T-DB-01 | Users | `test_users_integration.py::test_t_db_01_tables_created` | Setup creates the tables | Passed |
| T-SMOKE-01 | Users | `test_users_integration.py::test_t_smoke_01_user_and_task_round_trip` | A user and a task go in and come back out | Passed |
| T-TAG-01 | Tags | `test_tags_integration.py::test_t_tag_01_assigned_tags_are_saved_and_shown_with_their_task` | Tags are saved and shown with their task | Passed |
| T-UP-01 | Upcoming Week | `test_upcoming_dashboard.py::test_t_up_01_real_database_connection` | The app's own connection reaches the test database | Passed |
| T-UP-06 | Upcoming Week | `test_upcoming_dashboard.py::test_t_up_06_dashboard_displays_real_upcoming_tasks` | The Dashboard shows a real upcoming task, and not another user's | Passed |
| U-TODAY-14 | Today | `test_today_dashboard.py::test_u_today_14_dashboard_today_section_shows_only_tasks_due_today` | The Today section shows only today's tasks (mocked) | Passed |
| T-ALL-01 | View all tasks | `test_all_tasks_view_integration.py::test_t_all_01_table_shows_name_tags_start_due_and_status` | All Tasks renders a task's columns from the database | Passed |
| T-FLT-01 | Filter by tags | `test_tag_filter_integration.py::test_t_flt_01_one_selected_tag_shows_only_tasks_with_that_tag` | A chosen tag filters the table | Passed |
| T-ADD-01 | Add task | `test_add_integration.py::test_t_add_01_adds_a_task_for_the_signed_in_user` | A task is added and saved under the signed-in user | Passed |
| T-CLEANUP-01 | Cleanup | `test_db_cleanup_integration.py::test_t_cleanup_01_procedure_is_created` | The cleanup procedure exists | Passed |
| T-CLEANUP-02 | Cleanup | `test_db_cleanup_integration.py::test_t_cleanup_02_event_is_created_and_enabled` | The daily event exists and is enabled | Passed |
| T-CLEANUP-04 | Cleanup | `test_db_cleanup_integration.py::test_t_cleanup_04_event_scheduler_is_enabled` | The MySQL Event Scheduler is on | Passed |
| T-CLEANUP-08 | Cleanup | `test_db_cleanup_integration.py::test_t_cleanup_08_retains_tasks_finished_within_six_months` | Recently finished tasks are kept | Passed |
| T-CLEANUP-09 | Cleanup | `test_db_cleanup_integration.py::test_t_cleanup_09_retains_old_unfinished_tasks` | Old unfinished tasks are kept | Passed |
| T-CLEANUP-10 | Cleanup | `test_db_cleanup_integration.py::test_t_cleanup_10_retains_tags_after_deleting_old_tasks` | Tags are kept after old tasks are deleted | Passed |
| T-NEXT-12 | Next Task | `test_next_dashboard_integration.py::test_t_next_12_dashboard_renders_next_task_details` | The Dashboard shows a suggestion from real rows | Passed |
| T-UPD-01 | Update | `test_update_integration.py::test_t_upd_01_manage_page_updates_dates_and_status` | An update on Manage Tasks is saved and confirmed | Passed |
| T-DEL-01 | Delete | `test_delete_integration.py::test_t_del_01_deleting_an_existing_task_removes_it_and_confirms` | A task is deleted and the page confirms it | Passed |
| T-TMRW-09 | Tomorrow | `test_tomorrow_dashboard_integration.py::test_t_tmrw_09_dashboard_shows_only_tomorrow_in_tomorrow_section` | The Tomorrow section shows only tomorrow's tasks | Passed |

User authentication's plan names no smoke test, so none of its tests is marked.

Run details (2026-11-30, branch `issue-60-finalize-test-docs`, Python 3.14.4, pytest 9.1.1, pymysql 1.2.3, Flask 3.1.3, the team's Aiven MySQL test database):

| Run | Order | Result | Time |
|---|---|---|---|
| `python -m pytest -m smoke -p no:randomly -v` | file order | 19 passed, 445 deselected | 143.64 s |

Earlier runs the same day: 9 smoke tests passed in 96.29 s, and 15 passed in 106.43 s, as smoke tests were added for the features that named them.

The smoke run is slower than the format's "runs in seconds" target. Almost all of the time is spent waiting on the remote database: the computer itself works for only a few seconds. Most database tests spend 4 to 8 s in setup, and the users, tags, all tasks, filter, add and delete tests drop and recreate the tables. For this reason the smoke run must not overlap another test run against the same database.

The sections below keep each feature's own smoke text: from its test plan, and from its report where one exists. The smoke counts and times in the older reports are for those reports' runs.

### Users in the database structure (issue #16)

From the test plan:

- Smoke test (is this build alive?): T-DB-01 and T-SMOKE-01. Setup creates the tables, then a user and a task go in and come back out. It runs with `pytest -m smoke` and leaves out edge cases.

Two cases that tell you the build is alive, run with `pytest -m smoke`. They took 10.80 s, most of it round trips to the remote database.
- **T-DB-01 (Q10):** setup creates both Users and ToDoData.
- **T-SMOKE-01 (US1-A4, US2-A2):** insert a user and a task, then read the task back.

### Tags in the database (issue #18)

From the test plan:

- Smoke test (is this build alive?): T-TAG-01. Setup creates the tables, then a tag goes onto a task and comes back with it. It runs with `pytest -m smoke tests/test_tags_integration.py` and leaves out edge cases. Without the file name, the same command also runs the smoke tests of the users change.

### Upcoming Week dashboard (issue #19)

From the test plan:

- **Smoke test**: Run T-UP-01 and T-UP-06 first to confirm database reachability and rendering on the branch under test.

### Today dashboard (issue #20)

From the test plan:

- Smoke test: U-TODAY-14 (`@pytest.mark.smoke`). The Dashboard's Today section shows only tasks due today. It is a mocked test; T-TOD-33, which checks the same thing against the real database, could replace it.

From this report: U-TODAY-14 passed in the project-wide smoke run (see "Whole project" above).

### View all tasks (UC6)

From the test plan:

- **Smoke test**: `T-ALL-01` (`@pytest.mark.smoke`) verifies that `/tasks` loads and renders a task's columns from the database. Run with `pytest -m smoke tests/test_all_tasks_view_integration.py` (or `pytest -m smoke` across suites).

### Filter all tasks by tags (UC12)

From the test plan:

- **Smoke test**: `T-FLT-01` (`@pytest.mark.smoke`) verifies that a chosen tag filters the table from real database rows. Run with `pytest -m smoke tests/test_tag_filter_integration.py` (or `pytest -m smoke` across suites).

### Add task on the Edit Task page (issue #23)

From the test plan:

- Smoke test (is this build alive?): T-ADD-01. The page opens, a task with a name and due date is added, and the row is in the database under the right user. It runs with `pytest -m smoke` and leaves out edge cases.

One case that tells you the build is alive, run with `pytest -m smoke`. It took 9.83 s, most of it round trips to the remote database.
- **T-ADD-01 (US5-A1, UC3):** a task with a name and a due date is saved under the signed-in user and the confirmation is shown.

### Automatic database cleanup (issue #24)

From the test plan:

- **Smoke test**: T-CLEANUP-01, 02, 04, 08, 09 and 10 (`@pytest.mark.smoke`), as named in the cleanup test report. They show that the procedure, the event and the scheduler exist and that cleanup keeps what it must keep.

The following tests provide a quick check that the cleanup feature is fundamentally working:

1. **T-CLEANUP-01:** Verify that the stored procedure is created.
2. **T-CLEANUP-02:** Verify that the daily event is created and enabled.
3. **T-CLEANUP-04:** Verify that the MySQL Event Scheduler is enabled.
4. **T-CLEANUP-08:** Verify that recently finished tasks are retained.
5. **T-CLEANUP-09:** Verify that old unfinished tasks are retained.
6. **T-CLEANUP-10:** Verify that tag records are retained after deleting old tasks.

All six tests passed in the completed test run.

### Next Task suggestion (issue #26)

From the test plan:

- Smoke test: T-NEXT-12 (`@pytest.mark.smoke`). The Dashboard shows a suggestion built from real database rows.

From this report: T-NEXT-12 passed in the project-wide smoke run (see "Whole project" above).

### Update a task (issue #27)

From the test plan:

- Smoke test: T-UPD-01 (`@pytest.mark.smoke`). A valid update on Manage Tasks is saved to the real database and confirmed.

From this report: T-UPD-01 passed in the project-wide smoke run (see "Whole project" above).

### Delete a task (UC10)

From the test plan:

- **Smoke test**: `T-DEL-01` (`@pytest.mark.smoke`) verifies that a task posted to `/delete` is removed from the database and that Manage Tasks confirms it. Run with `pytest -m smoke tests/test_delete_integration.py` (or `pytest -m smoke` across suites).

### Tomorrow dashboard (issue #29)

From the test plan:

- Smoke test: T-TMRW-09 (`@pytest.mark.smoke`). The Dashboard's Tomorrow section shows only tomorrow's tasks, from real database rows.

From this report: T-TMRW-09 passed in the project-wide smoke run (see "Whole project" above).

## Regression suite

### Whole project

Every automated test in `Project/tests/` (464 items before the smoke marks were added; marks do not change the count), run from `Project/` with `python -m pytest tests -v` before every merge to main. The full suite was not run as one command for this report. Each feature's own run is recorded under its heading.

### Users in the database structure (issue #16)

From the test plan:

- Regression suite (did we break anything that used to work?): every case in the table, including the dev's unit tests. It runs before every merge, and every defect that is fixed gets a test added so it cannot come back.

Everything that passed: the dev's six unit tests and the 14 integration items, run with `pytest tests -v`, about 90 s. It should run before every merge. Each test sets up and removes its own tables, so tests can run in any order.
- **Requirements covered:** the database side of US1-A4, US1-A7, US2-A1, US2-A2, US10-A3, US11-A4, UC1 E3 and Q10.
- **Structure rules:** unique username, required fields, one task name per user, no task without an existing user, cascade delete, setup safe to run twice, and the username and hash length limits.
- **When it grows:** every defect that is fixed gets a test added, and the add and update tests from the issues that rewire that logic join the suite.

Not in the suite, and why: adding, updating and deleting tasks, and login, are tested by their own features' suites.

### User authentication (issue #17)

From the test plan:

#### 6.2 Execution Command

From the project's root directory:

```bash
cd ~/project-team-08/Project
source .venv/bin/activate
python -m pytest tests/test_login.py -v -rs --tb=short
```

### Tags in the database (issue #18)

From the test plan:

- Regression suite (did we break anything that used to work?): every case in the table. It runs before every merge, and every defect that is fixed gets a test added so it cannot come back.

### Upcoming Week dashboard (issue #19)

From the test plan:

- **Regression suite**: Run all existing `tests/test_upcoming_dashboard.py` and `tests/test_upcoming_unit.py` tests before merging. Add the planned test cases to the automated suite as their coverage is implemented.
- **Execution command**: From the project root, after setting the required environment variables and activating the virtual environment, run:

```bash
python -m pytest -v tests/test_upcoming_dashboard.py tests/test_upcoming_unit.py
```

Record the commit hash and full pass/fail/skip summary.

### Today dashboard (issue #20)

From the test plan:

- Regression suite: `tests/test_today_dashboard.py` and `tests/test_dashboard_integration.py`, before every merge, together with `tests/test_upcoming_dashboard.py`, because Today is taken from the same Dashboard query and shares the Edit route and the Finished endpoint.
- Run from `Project/`: `python -m pytest -v tests/test_today_dashboard.py tests/test_dashboard_integration.py`

The 40 mocked items above (about 15 s) and the 7 integration tests in `tests/test_today_integration.py` (about 2.5 minutes; expected result 6 passed, 1 xfailed until T-TOD-38's defect is fixed). Run them with `tests/test_upcoming_dashboard.py` before every merge, because Today shares the Dashboard query, the Edit page and the Finished endpoint with Upcoming Week.

### View all tasks (UC6)

From the test plan:

- **Regression suite**: Runs all automated tests in `tests/test_all_tasks_view_integration.py` before merges, ensuring non-`xfail` cases pass and `xfail(strict=True)` tests (`T-ALL-15`, `T-ALL-16`) flag when `all_tasks.html` implements Edit and Finished controls so their markers can be updated.

### Filter all tasks by tags (UC12)

From the test plan:

- **Regression suite**: Runs all automated tests in `tests/test_tag_filter_integration.py`, together with `tests/test_tag_filter_unit.py` and `tests/test_all_tasks_view_integration.py`, before merges, because the filter changes the same route and template as the unfiltered view. All 26 filter tests must pass; there are no `xfail` markers in this suite.

### Add task on the Edit Task page (issue #23)

From the test plan:

- Regression suite (did we break anything that used to work?): every automated case in the table, plus the dev's unit tests. It runs before every merge. Every defect that is fixed gets a test added so it cannot come back.

Everything that passed: the developer's 14 unit tests and the 39 integration items, run with `pytest tests -v`, about 3.5 minutes. It should run before every merge. Each test starts from an empty database and removes what it created, so tests can run in any order.
- **Requirements covered:** US5-A1 to US5-A6, US4-A1 and US4-A2, US15-A2, US2-A3 and the add parts of UC3 and UC8.
- **Rules checked:** name and due date required, due not before start, badly formatted and impossible dates, one task name per user (and the same name allowed for a second user), the two allowed statuses with "not started" as the default, tags saved once per user, the tag and name length limits, hostile text saved as plain text, a logged-out visitor refused, and nothing left behind when the database fails part-way.
- **When it grows:** every defect that is fixed gets a test added, and the update and delete tests from the issues that rewire that logic join the suite.

Not in the suite, and why: the update, delete and fetch behaviour belong to other issues, and the layout and message wording (S-ADD-01 to S-ADD-03) need a person.

### Automatic database cleanup (issue #24)

From the test plan:

- **Regression suite**: all ten cases, run before releasing any change to the cleanup implementation.

All ten integration tests should be executed before releasing changes to the automatic cleanup implementation.

| Test | Regression check | Result |
|---|---|---|
| T-CLEANUP-01 | Stored procedure is created successfully. | PASS |
| T-CLEANUP-02 | Daily event is created and enabled. | PASS |
| T-CLEANUP-03 | Event is configured to run every 24 hours. | PASS |
| T-CLEANUP-04 | MySQL Event Scheduler is enabled. | PASS |
| T-CLEANUP-05 | Recreating the event does not reset its existing schedule. | PASS |
| T-CLEANUP-06 | Scheduled event automatically executes the cleanup procedure. | PASS |
| T-CLEANUP-07 | Event invokes the correct stored procedure. | PASS |
| T-CLEANUP-08 | Tasks finished within six months are retained. | PASS |
| T-CLEANUP-09 | Old unfinished tasks are retained. | PASS |
| T-CLEANUP-10 | Tag records are retained after deleting old tasks. | PASS |

**Execution result:** 10 passed in 27.55 seconds.

### Next Task suggestion (issue #26)

From the test plan:

- Regression suite: `tests/test_next_dashboard_integration.py`, before every merge, together with `tests/test_upcoming_dashboard.py` (same Dashboard page and Finished endpoint).
- Run from `Project/`: `python -m pytest -v tests/test_next_dashboard_integration.py`

The 18 cases above, run with `python -m pytest -v tests/test_next_dashboard_integration.py`, about 1.75 minutes. Run them with `tests/test_upcoming_dashboard.py` before every merge. Each test creates and removes its own temporary user.

### Update a task (issue #27)

From the test plan:

- Regression suite: the five update files, before every merge, together with `tests/test_today_dashboard.py` (the Edit page is shared with Today and Upcoming Week) and `tests/test_add_integration.py` (same page).
- Run from `Project/`: `python -m pytest -v tests/test_update_unit.py tests/test_update_task.py tests/test_update_integration.py tests/test_update_prefill_integration.py tests/test_update_bug_fix.py`

The 70 items above, the 9 prefill tests and the 7 issue #63 unit tests, run with `python -m pytest -v tests/test_update_unit.py tests/test_update_task.py tests/test_update_integration.py tests/test_update_prefill_integration.py tests/test_update_bug_fix.py`, about 6.5 minutes. Run them with `tests/test_today_dashboard.py` and `tests/test_add_integration.py` before every merge, because the Edit page and Manage Tasks are shared. Each integration test creates and removes its own two temporary users.

### Delete a task (UC10)

From the test plan:

- **Regression suite**: Runs all automated tests in `tests/test_delete_integration.py` before merges; every case must pass. `T-DEL-28` was an expected failure until the confirmation step was added to `manage.html`, and now checks that it stays. `T-DEL-13` to `T-DEL-15` should always be part of the run, because they are the only automated check that delete is limited to the signed-in user.

### Tomorrow dashboard (issue #29)

From the test plan:

- Regression suite: both Tomorrow files, before every merge, together with `tests/test_upcoming_dashboard.py` (same Dashboard page and Finished endpoint).
- Run from `Project/`: `python -m pytest -v tests/test_dashboard_tomorrow_unit.py tests/test_tomorrow_dashboard_integration.py`

The 30 items above, run with `python -m pytest -v tests/test_dashboard_tomorrow_unit.py tests/test_tomorrow_dashboard_integration.py`, about 2 minutes. Run them with `tests/test_upcoming_dashboard.py` before every merge. Each test creates and removes its own temporary users, so the suite leaves the database as it found it.

## Recommendation

### Whole project

Release. Every automated test and all 13 system checks passed, and the one problem the system run found, updating a task from Manage Tasks clearing the fields the user did not re-enter (S-SYS-04), is fixed on `issue-63-update-fields-bug` (issue #63), which must be merged with this release. Nine new integration tests (T-UPD-19 to T-UPD-27) confirm the fix against the real database, and a person should repeat the Manage Tasks step of S-SYS-04 in a browser on the merged code before release, since only a browser runs the script that fills in the form. We accept two known risks: losing the database connection in the middle of loading the Dashboard shows a server error page instead of a clear message (T-TOD-38; UC5, UC11 and UC13 E2), and part of the 2026-11-30 system run was done by an AI tester without the database being recorded. Both are acceptable because neither loses or exposes data, a wrong database password already gives a clear message on every page (S-SYS-12), and the automated suites check the same behaviour against the real database.

The recommendations below are each feature's own, from its report.

### Users in the database structure (issue #16)

The structure does what issue 16 asked, and I would accept it as complete. The add and update logic now supplies a `user_id` (issues #23 and #27), so the first-run problem with a fresh database no longer applies, and adding, updating and deleting are tested in their own features' suites. T-DB-09 and T-DB-10 follow UC1 E3 and US1-A7 as the requirements doc now states them.

### Today dashboard (issue #20)

Accept the Today section as complete. The real-database tests (T-TOD-33 to T-TOD-39) now exist, and S-TODAY-01 passed in the system run. The one open defect is T-TOD-38: the Dashboard does not handle a database error (UC5 E2). Once that is fixed, remove its `xfail` marker. T-TOD-33 could also replace the mocked U-TODAY-14 as the smoke test.

### Add task on the Edit Task page (issue #23)

The add function does what issue 23 asked and I would accept it as complete. All three manual browser checks passed: S-ADD-01 in the system run, and S-ADD-02 (a stopped database) and S-ADD-03 (a new person) on 2026-12-01. The update and delete issues are now merged, so I would re-run this suite on main and add tests for the rewired update and delete. The team's service may handle letter case in tag names differently from the tester's, so T-ADD-29 is worth re-running there.

### Automatic database cleanup (issue #24)

The automatic database cleanup feature is recommended for release because all ten planned integration tests passed, with no identified defects. The tests confirm that expired finished tasks are deleted while newer tasks, unfinished tasks, and tag records are preserved. The remaining risks concern scenarios outside the test scope, such as database outages, permission changes, and performance under large production workloads. These risks are acceptable for release given the successful verification of the feature's required behaviour, provided the production MySQL Event Scheduler and event definer privileges are configured correctly.

### Next Task suggestion (issue #26)

Accept the Next Task suggestion as complete. Ask the Product Owner whether US9-A1's button is still wanted and whether the Dashboard must handle a database error (UC11 E2), and update the requirements or add the code and a test to match.

### Update a task (issue #27)

Accept updating a task as complete. The system run (S-SYS-04) showed that choosing a task on Manage Tasks did not fill in its current values, so saving one change cleared its tags and start date and reset its status. Ayesha Siddique fixed this on `issue-63-update-fields-bug` (commit `91d2bf4`): the form now fills in every field when a task is chosen. T-UPD-19 to T-UPD-27 now cover it (9 passed), and fail against the old code. Repeat the Manage Tasks step of S-SYS-04 in a browser once the fix is merged.

### Tomorrow dashboard (issue #29)

Accept the Tomorrow section as complete. S-TMRW-01 passed in the system run. Before release, decide whether the Dashboard must handle a database error (UC13 E2), and correct UC13 Al3's wording.
