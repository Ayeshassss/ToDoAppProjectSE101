# Requirements: Team 08 (To-Do application)

Team 08 | SE 101 Fall 2026 | Draft for review | Updated 2026-11-30 | Prepared by Srujan Chilukoti (@schiluko1) | Updated by Ayesha Siddique (@a269sidd1)

## How to read this document

- Stories (US#), acceptance criteria (US#-A#), use cases (UC#) and quality requirements (Q#) each have their own section and point to one another by ID. Section 6 is the traceability matrix.
- Out of scope (project charter): web hosting, calendar view, two-factor login, mobile and tablet interfaces, and timezone awareness.
- R11 and Q12 (upgrading a database that already has tasks) were removed on 2026-11-11 as database upgrades are not in scope. Other IDs were not renumbered, so references to them elsewhere still hold.

## 1. User stories

| ID | Story |
|---|---|
| US1 | As a user, I want my own personal account so that I can manage my own tasks. |
| US2 | As a user, I want my account to be secure so that I have privacy and no one can see my tasks other than me when I’m logged in. |
| US3 | As a user, I want the site to have a consistent style so that it is pleasant, not confusing to navigate, and has no unnecessary clutter. |
| US4 | As a user, I want to assign tags to tasks so that I can organise them. |
| US5 | As a user, I want to add tasks so that I can personalise and use the app. |
| US6 | As a user, I want to see the unfinished tasks for the upcoming week ordered by due date so that I know what is coming up. |
| US7 | As a user, I want to see all unfinished tasks due today so that I can manage my day. |
| US8 | As a user, I want to see all my tasks so that I don't forget what I have added. |
| US9 | As a user, I want a suggestion for what to do next (prioritized by due date) so that I am not overwhelmed. |
| US10 | As a user, I want to remove tasks I no longer need so that my list stays relevant. |
| US11 | As a user, I want to edit existing tasks so that their information stays current. |
| US12 | As a user, I want finished tasks removed after 6 months so that my task list isn't full of irrelevant tasks that I've already finished. |
| US13 | As a user, I want to view tasks by category so that I can focus on one area of my life. |
| US14 | As a user, I want to see all unfinished tasks due tomorrow so that I can prepare for the next day. |
| US15 | As a user, I want to add a progress status to each task so I know the progress for each task. |

## 2. Acceptance criteria

Related use cases are named in brackets after each story.

**US1 Account** (UC1, UC2)

- US1-A1: Given a correct username and password, when the user logs in, then they are logged in and can open protected pages.
- US1-A2: Given a wrong password, when the user logs in, then login fails and the user is told the username or password is incorrect.
- US1-A3: Given a username that does not exist, when the user logs in, then they get the same message as A2.
- US1-A4: Given a username that already exists, when the user signs up, then sign-up fails and the user is told it already exists.
- US1-A5: Given a new username and matching passwords, when the user signs up, then sign-up succeeds and the user is logged in.
- US1-A6: Given a password and confirmation that differ, when the user signs up, then sign-up fails and the user is told they must match.
- US1-A7: Usernames that differ only by letter case count as the same username.

**US2 Security and privacy** (UC1 to UC13)

- US2-A1: Passwords are hashed before they are stored.
- US2-A2: Given user A has tasks, when user B logs in, then B sees none of A's tasks and cannot edit or delete them.
- US2-A3: Given a visitor who is not logged in, when they request any protected page, then access is refused and they are redirected to the login/signup page.

**US3 Style** (UC1 to UC13)

- US3-A1: Given a new user, when they use the app, then they can navigate and add, update and delete a task in under 10 minutes without help.
- US3-A2: Every page uses the shared base layout with the same navigation in the same place.
- US3-A3:  Given the user is not signed in, the navigation bar updates so that pages for which anonymous users don’t have access are not shown.

**US4 Tags** (UC3, UC8)

- US4-A1: Given a task, when the user assigns one or more tags, then they are saved and shown with the task.
- US4-A2: Given the user adds or removes a tag from their available tags, then their list changes and other users' lists do not.
- US4-A3: Given a tag in use is removed, then it disappears from those tasks and the tasks are kept.

**US5 Add task** (UC3)

- US5-A1: Given a name and due date, when the user submits, then the task is saved and appears in All Tasks.
- US5-A2: Given the name or due date is missing, then nothing is saved and the user is told which field is required.
- US5-A3: Given a due date before the start date, then it is rejected with a message.
- US5-A4: Given the user already has a task with that name, then it is rejected with a message pointing to update.
- US5-A5: Given a date not in YYYY-MM-DD form, then it is rejected with a message.
- US-A6: The user should be able to add a task with a completion status of 'not started' or 'in progress'.

**US6 Upcoming week** (UC4, UC7, UC9)

- US6-A1: The table shows only unfinished tasks due from today through the next 6 days, ordered by due date then by item name alphabetically.
- US6-A2: The edit button opens Update with that task's fields filled in.
- US6-A3: The finished button marks the task finished and removes it from the table automatically.
- US6-A4: Given nothing is due that week, an empty-state message shows.

**US7 Today** (UC5, UC7, UC9)

- US7-A1: Shows exactly the unfinished tasks due today, none finished and none due on other days.
- US7-A2: Edit and finished buttons behave as in US6, and the list updates right after the user's action without a manual reload.
- US7-A3: Given none are due, an empty-state message shows, not an error.

**US8 All tasks** (UC6, UC7, UC9, UC12)

- US8-A1: A table lists all of the logged-in user's tasks, finished ones marked as finished, with name, tags, start, due and status. If a field has no stored value, it is displayed as empty.
- US8-A2: Given the user has no tasks, an empty-state message shows.
- US8-A3: Edit and finished buttons behave as in US6, and the list updates right after the user's action without a manual reload.

**US9 Next task** (UC11)

- US9-A1: The next task section on the Dashboard returns the unfinished task with the earliest due date.
- US9-A2: Ties go to the earlier start date, then the name; tasks with no due date come last.
- US9-A3: Finished tasks are never suggested, even if their due date is earliest.
- US9-A4: Given no unfinished tasks, a 'nothing to do' message shows, not an error.

**US10 Delete** (UC10)

- US10-A1: Given an existing task is inputted and the user confirms, then deleting a task ensures the task no longer appears anywhere.
- US10-A2: Given a name that doesn't exist is inputted, then the user is informed and nothing changes.
- US10-A3: Deleting one user's task never affects another user's task of the same name.

**US11 Update** (UC7, UC9)

- US11-A1: Given an existing task, when its fields are changed and saved, then the new values show everywhere.
- US11-A2: Given a name that doesn't exist, then the user is told and nothing is created.
- US11-A3: A due date before the start date is rejected, as in US5-A3.
- US11-A4: Updating one user's task never touches another user's task of the same name.

**US12 Cleanup** (UC14)

- US12-A1: A task finished over 6 months ago is deleted.
- US12-A2: A task finished 6 months ago or less is kept, and an unfinished task is never deleted, however old.
- US12-A3: The cleanup runs at database initialization and then once every 24 hours, independent of the Flask app.

**US13 Filter by tags** (UC12)

- US13-A1: Selecting one or more tags shows only tasks that have at least one of them.
- US13-A2: With no tag selected as the filter for the All Tasks table, all tasks show.
- US13-A3: A filter for the All Tasks table with no matches shows an empty-state message.

**US14 Tomorrow** (UC7, UC9, UC13)

- US14-A1: The Tomorrow section of the Dashboard shows exactly the unfinished tasks due tomorrow.
- US14-A2: Given no tasks are due tomorrow, an empty-state message shows.
- US14-A3: Edit and finished buttons behave as in US6, and the list updates right after the user's action without a manual reload.

**US15 Status Marker** (UC3, UC9)
- US15-A1: Given the user marks a task finished, then its old status is replaced by the “finished” status.
- US15-A2: The user should be able to add a task with the status of ‘not started’ or ‘in progress’.
- US15-A3: The user should be able to update the status of a task to ‘not started’, ‘in progress’, or ‘finished’.

## 3. Domain Model
![To Do List Domain Model](./ActualDomainModel.png)

## 4. Use cases

**UC1 Sign up** (US1, US2)

- Actor: new user (a visitor with no account).
- Goal: get a personal account.
- Preconditions: not logged in; the sign-up form is reachable.
- Main flow:
  1. The user opens the sign-up form.
  2. The user enters a username, a password and a confirmation.
  3. The user submits.
  4. The system validates the input.
  5. The system stores the username and a hash of the password (US2-A1).
  6. The system logs the user in and shows a protected page (US1-A5).
- Alternative flows:
  - Al1: the visitor already has an account and follows the link to log in (UC2).
- Exceptions:
  - E1: the username already exists, case ignored (US1-A4, US1-A7).
  - E2: the password and confirmation differ (US1-A6).
  - E3: the input is empty or only spaces, the username is over 50 characters, or the password is under 8.
  - E1 to E3 show a message that says what to fix, and stores nothing.
  - E4: the database is unreachable, in which case an error message is displayed and nothing is stored.
  - E5: the username is over 50 characters, in which case the text stops reading input after 50 characters.
- Postconditions: on success, exactly one new user, a hash, no plaintext password, and a session for that user. On failure, no user row and no session.

**UC2 Log in** (US1, US2)

- Actor: registered user.
- Goal: gain authorized access to the website.
- Preconditions: an account exists; the user is not logged in.
- Main flow:
  1. The user opens the login page.
  2. The user enters a username and a password.
  3. The user submits.
  4. The system checks the username against the stored usernames to find the user’s row in the database.
  5. The system checks the password against the stored hash.
  6. The system creates a session and shows the dashboard (US1-A1).
- Alternative flows:
  - Al1: the visitor first requested a protected page and was redirected to login (US2-A3); the main flow continues from step 1 then redirects the user to the originally requested protected page.
- Exceptions:
  - E1: wrong password (US1-A2).
  - E2: unknown username (US1-A3).
  - E3: empty fields.
  - E1 to E3 give the identical message, 'username or password is incorrect', so usernames can't be discovered.
  - E4: the database is unreachable, in which case an error message is displayed and nothing is changed.
- Postconditions: on success, a session identifies the user. On failure, no session and nothing changed.

**UC3 Add a task** (US5, US4)

- Actor: logged-in user.
- Goal: record a new task.
- Preconditions: logged in.
- Main flow:
  1. The user opens the add-task form on the Manage Tasks page.
  2. The user enters a name and a due date.
  3. The user submits.
  4. The system validates the input.
  5. The system saves the task under this user (US5-A1).
  6. The system shows a confirmation, and the task appears in All Tasks for that user only (US5-A1).
- Alternative flows:
  - Al1: the user also enters a start date and the task is saved accordingly.
  - Al2: the user also assigns one or more tags and the task is saved accordingly(US4-A1).
  - AL3: the user also enters a completion status and the task is saved accordingly (US5-A6, US15-A2).
  - Al4: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the Manage Tasks page.

- Exceptions:
  - E1: name or due date missing (US5-A2).
  - E2: due date before the start date (US5-A3).
  - E3: the user already has a task with that name (US5-A4).
  - E4: a date not in YYYY-MM-DD form (US5-A5).
  - E5: date fields are in an incorrect format (US5-A5).
  - E1 to E4 return error messages to inform the user of any errors.
  - E6: the database is unreachable.
- Postconditions: on success, exactly one new task owned by this user and no other task changed. On failure, nothing saved.

**UC4 View the dashboard – upcoming tasks** (US2, US6)
- Actor: logged-in user.
- Goal: see overdue and unfinished tasks for the coming week (starting from today).
- Preconditions: logged in.
- Main flow:
  1. The user opens the Dashboard.
  2. The system loads this user's tasks.
  3. The system automatically shows the Upcoming Week section populated with only this user's unfinished tasks due within the coming week (starting from today) as well as overdue tasks (US2-A2, US6-A1).
- Alternative flows:
  - Al1: no tasks satisfy the conditions, so it shows an empty-state message (US6-A4).
  - Al2: the user presses ‘edit’ on a task, in which case the user is redirected to the Edit Task page with Update Task fields pre-filled based on the task in question (US6-A2).
  - Al3: the user presses ‘finished’ on a task, in which case the Status marker for that task is changed to ‘finished’, the done date for the task is updated to today and the Upcoming Tasks section is automatically updated accordingly (US6-A3).
  - Al4: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the Dashboard.
- Exceptions:
  - E1: the database is unreachable and a clear error shows.
- Postconditions: nothing is changed by viewing; editing or finishing a task changes the database values for the task accordingly; no other user's task is shown.

**UC5 View the dashboard – today’s tasks** (US6, US7, US9, US14, US2)
- Actor: logged-in user.
- Goal: see all unfinished tasks due today.
- Preconditions: logged in.
- Main flow:
  1. The user opens the Dashboard page.
  2. The system loads this user's tasks.
  3. The system shows the Today (US7-A1) section automatically populated by the unfinished tasks only for this user (US2-A2).
- Alternative flows:
  - Al1: a section has nothing in it, so it shows an empty-state message (US7-A3).
  - Al2: the user presses ‘edit’ on a task, in which case the user is redirected to the Edit Task page with Update Task fields pre-filled based on the task in question (US7-A2).
  - Al3: the user presses ‘finished’ on a task, in which case the Status marker for that task is changed to ‘finished’, the done date for the task is updated to today, and the Today section is automatically updated accordingly (US7-A2).
  - Al4: the user is not logged in and is redirected to login (US2-A3). After login, they are returned to the Dashboard page.
- Exceptions:
  - E1: the database is unreachable and a clear error shows, not a stack trace.
- Postconditions: nothing is changed by viewing; editing or finishing a task changes the database values for the task accordingly; no other user's task is shown.

**UC6 View all tasks** (US8)
- Actor: logged-in user.
- Goal: see everything they have planned.
- Preconditions: logged in.
- Main flow:
  1. The user opens All Tasks.
  2. The system shows a table of all this user’s tasks, including finished ones, with name, tags, start, due and status (US8-A1).
- Alternative flows:
  - Al1: the user has no tasks, so an empty-state message shows (US8-A2).
  - Al2: a task has no start date or no tags, so those cells are left blank.
  - Al3: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the All Tasks page.
- Exceptions:
  - E1: the database is unreachable and a clear error shows, not a stack trace.
- Postconditions: nothing is changed by viewing; only this user's tasks are shown.

**UC7 Update a task** (US11)
- Actor: logged-in user.
- Goal: keep a task's information up to date.
- Preconditions: logged in; the task exists and belongs to this user.
- Main flow:
  1. The user opens the Manage Tasks page.
  2. The user changes one or more fields.
  3. The user saves.
  4. The system validates the input.
  5. The system stores the new values (US11-A1).
  6. The system shows a confirmation.
- Alternative flows:
  - Al1: the edit button is pressed from Today, Tomorrow, Upcoming Week or All Tasks, in which case the Update fields are prepopulated (US6-A2, US7-A2, US8-A3, US14-A3)
  - Al2: the user leaves the page without submitting the form or clicks on Cancel and nothing changes.
  - Al3: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the Manage Tasks page.
- Exceptions:
  - E1: the task no longer exists, in which case an error message is displayed and nothing changes (US11-A2).
  - E2: due date before the start date, in which case an error message is displayed and nothing changes (US11-A3).
  - E3: a required field was emptied in which case an error message is displayed and nothing changes.
  - E4: the database is unreachable, in which case an error message is displayed and nothing is changed.
- Postconditions: on success, only this user's task changed (US11-A4). On failure, the task is unchanged.

**UC8 Manage tags** (US4, US13)
- Actor: logged-in user.
- Goal: keep a personal set of tags to organise tasks.
- Preconditions: logged in; the task exists and belongs to this user.
- Main flow:
  1. The user opens the Manage Tasks page.
  2. The user enters a new tag name in the corresponding Tags field in the Add or Update forms.
  3. The system adds the tag to this user's available tags if the tag doesn’t already exist under the user’s account (US4-A2).
  4. The tag is assigned to the task in the Task Name field of the corresponding Add or Update form (UC3, UC7) and can be used as a filter (UC12).
- Alternative flows:
  - Al1: the user removes a tag; it disappears from the tasks that used it and those tasks are kept (US4-A3)
  - Al2: the user assigns an existing tag to an existing task; no new tag is added to the user's tag list (US4-A1)
  - Al3: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the Manage Tasks page.
- Exceptions:
  - E1: the tag name is empty, in which case no tag is added or removed; nothing changes.
  - E2: the database is unreachable, in which case an error message is displayed and nothing is changed.
- Postconditions: on success, this user's tag list is changed and other users' lists are not. On failure, the list is unchanged.

**UC9 Mark a task as finished** (US6, US7, US4)
- Actor: logged-in user.
- Goal: mark a task ‘finished’ so it stops appearing as ‘in progress’ or 'not started'.
- Preconditions: logged in; the task exists, belongs to this user, and is unfinished.
- Main flow:
  1. The user selects ‘finished’ from the Status dropdown on a task in the Update form.
  2. The user enters a finished date.
  3. The system replaces the old status marker with the 'finished' marker and updates the done date for the task (US11-A1, US15-A1).
- Alternative flows:
  - Al1: ‘Finished’ is pressed from any list that offers it, in which case the status marker is updated and the done date is set to today (US6-A3, US7-A2, US8-A3, US14-A3).
  - Al2: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the page they originally requested.
- Exceptions:
  - E1: the task is already finished; nothing changes and no error shows.
  - E2: the task no longer exists, in which case an error message is shown.
  - E3: the database is unreachable, in which case an error message is displayed and nothing is changed.
- Postconditions: on success, the task has a finished date and the finished tag and no other task changed. On failure, the task is unchanged.

**UC10 Delete a task** (US10)
- Actor: logged-in user.
- Goal: remove a task that is no longer needed.
- Preconditions: logged in; the task exists and belongs to this user.
- Main flow:
  1. The user inputs the task name in the Delete Task form in the Manage Tasks page.
  2. The system asks for confirmation.
  3. The user confirms.
  4. The system deletes the task (US10-A1).
  5. The system shows a confirmation.
- Alternative flows:
  - Al1: the user exits the page at step 3 and nothing changes.
  - Al2: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the Mange Tasks page.
- Exceptions:
  - E1: the task is already gone, in which case an error message is shown (US10-A2).
  - E2: the database is unreachable, in which case an error message is displayed and nothing is changed.
- Postconditions: on success, the task is gone from every list and other users' same-name tasks are untouched (US10-A3). On failure, nothing is deleted.

**UC11 View the dashboard – Next Task** (US6, US7, US9, US14, US2)
- Actor: logged-in user.
- Goal: see a suggestion on what to work on next.
- Preconditions: logged in.
- Main flow:
  1. The user opens the Dashboard page.
  2. The system loads this user's unfinished tasks.
  3. The system automatically displays the task with the soonest due date (ties sort tasks by item name) in the Next section (US9-A1) with only this user's tasks (US2-A2).
- Alternative flows:
  - Al1: there are no unfinished tasks to suggest, so it shows an empty-state message (US9-A4).
  - Al2: the user is not logged in and is redirected to login (US2-A3); after login, they are returned to the Dashbaord.
- Exceptions:
  - E1: the database is unreachable and a clear error shows, not a stack trace.
- Postconditions: nothing is changed by viewing; no other user's task is shown.

**UC12 View and filter all tasks** (US2, US8, US13)
- Actor: logged-in user.
- Goal: see everything they have planned, or one category of it.
- Preconditions: logged in.
- Main flow:
  1. The user opens All Tasks.
  2. The system shows a table of this user's tasks with name, tags, start, due and status (US8-A1).
  3. The user picks one or more tags.
  4. The system shows only tasks that have at least one of them (US13-A1).
- Alternative flows:
  - Al1: no tag picked, so all tasks show (US13-A2).
  - Al2: the user has no tasks, so an empty-state message shows (US8-A2).
  - Al3: the filter matches nothing, so an empty-state message shows (US13-A3)
  - Al4: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the All Tasks page.
- Exceptions:
  - E1: a selected tag was removed meanwhile; it is ignored and the list refreshes.
  - E2: the database is unreachable, in which case an error message is displayed and nothing is changed.
- Postconditions: nothing is changed by viewing; only this user's tasks are shown.

**UC13 View the dashboard – Tomorrow** (US6, US7, US9, US14, US2)
- Actor: logged-in user.
- Goal: see what to work on today, tomorrow, this week and next.
- Preconditions: logged in.
- Main flow:
  1. The user opens the Dashboard.
  2. The system loads this user's unfinished tasks.
  3. The system shows the Tomorrow section (US14-A1), with only this user's tasks (US2-A2).
- Alternative flows:
  - Al1: a section has nothing in it, so it shows an empty-state message (US14-A2).
  - Al2: the user presses ‘edit’ on a task, in which case the user is redirected to the Edit Task page with Update Task fields pre-filled based on the task in question (US14-A3).
  - Al3: the user presses ‘finished’ on a task, in which case the Status marker for that task is changed to ‘finished’ and the Upcoming Tasks section is automatically updated accordingly (US14-A3).
  - Al4: the user is not logged in so they are redirected to the Authorization page (US2-A3); after login, they are returned to the Dashboard.
- Exceptions:
  - E1: the database is unreachable and a clear error shows, not a stack trace.
- Postconditions: nothing is changed by viewing; no other user's task is shown.

**UC14 Clean up old finished tasks** (US12)
- Actor: database, carried out by a scheduled job.
- Goal: keep storage for unfinished work.
- Preconditions: the database is reachable; finished tasks have a finished date.
- Main flow:
  1. The cleanup starts at database initialization and then every 24 hours, independent of the Flask app (US12-A3).
  2. The system finds tasks finished more than 6 months ago.
  3. The system deletes only the task, retaining their tags (US12-A1). A task finished exactly 6 months ago is kept (US12-A2).
- Alternative flows:
  - A1: nothing qualifies, so nothing is deleted and no error shows.
- Exceptions:
  - E1: the database is unreachable; nothing is deleted and the next run retries.
- Postconditions: on success, no task finished 6 months ago or less is deleted, and no unfinished task is ever deleted. On failure, no task is deleted.


## 5. Quality requirements


| ID | Type | Requirement | Applies to | How tested |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | Security | Passwords are stored only as hashes; the same password gives different stored values | US1, US2 (UC1) | Inspect the table |
| Q2 | Security | Wrong-password and unknown-username responses are identical | US1 (UC2) | Compare responses |
| Q3 | Security | 100% of protected pages refuse a logged-out visitor | US2 (UC3 to UC13) | Request every page logged out |
| Q4 | Privacy | Zero cases of a user reading, editing or deleting another user's task, on any page or action | US2, US5, US10, US11 (UC3 to UC13) | Two-user test across all pages |
| Q5 | Security | Hostile input (quotes, SQL fragments, markup) never alters data or crashes the app | US1, US5 (UC1 to UC3, UC7) | Error-guessing inputs |
| Q6 | Performance | A page with 100 tasks loads in under 3 seconds 70% of the time; login responds in under 3 seconds 70% of the time | US6 to US9, US14 (UC1, UC2, UC4 to UC6, UC11, UC12) | Time on the target machine |
| Q7 | Capacity | Works correctly with 1,000 tasks per user and 50 users | US8 (UC6) | Load the test database |
| Q8 | Usability | A new user can add, update and delete a task in under 10 minutes without help | US3 (UC3, UC7, UC10) | Usability test, 5 new users |
| Q9 | Look & Feel | Every page has the same navigation; every error message says what to fix | US3 | Review |
| Q10 | Dependability | Database setup can run repeatedly without errors or data loss | US1 | Run setup twice |
| Q11 | Dependability | When the database is unreachable the user sees a clear message and no data is corrupted | UC1 to UC13 | Stop the database mid-use |
| Q12 | Maintainability | Every merge request is reviewed by someone other than its author; tests pass at 80% coverage or more, gaps explained | All merge requests | Review and coverage report |

Q12 was removed on 2026-11-11 (upgrading a database that already has tasks). IDs were not renumbered.

## 6. Traceability matrix


| Story | Acceptance criteria | Use cases | Quality |
| :--- | :--- | :--- | :--- |
| US1 | US1-A1 to A7 | UC1, UC2 | Q1, Q2, Q5, Q10 |
| US2 | US2-A1 to A3 | UC1 to UC13 | Q1, Q3, Q4 |
| US3 | US3-A1 to A3 | UC1 to UC13 | Q8, Q9 |
| US4 | US4-A1 to A3 | UC3, UC8 | |
| US5 | US5-A1 to A6 | UC3 | Q4, Q5 |
| US6 | US6-A1 to A4 | UC4, UC7, UC9 | Q6 |
| US7 | US7-A1 to A3 | UC5, UC7, UC9 | Q6 |
| US8 | US8-A1, A2 | UC6, UC7, UC9, UC12 | Q6, Q7 |
| US9 | US9-A1 to A4 | UC11 | Q6 |
| US10 | US10-A1 to A3 | UC10 | Q4 |
| US11 | US11-A1 to A4 | UC7, UC9 | Q4 |
| US12 | US12-A1 to A3 | UC14 | |
| US13 | US13-A1 to A3 | UC12 | |
| US14 | US14-A1 to A3 | UC7, UC9, UC13 | Q6 |
| US15 | US15-A1 to A3 | UC3, UC9 | |
