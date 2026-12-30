# Project Charter — Team 08

## Project Title

To Do Application

## Description

This product aims to allow users to better practice self-management by providing features for customizing and adding new tasks, as well as viewing a dashboard of upcoming tasks. These features are important because students will be able to offload the mental work of managing their time and responsibilities onto the web application.

## Objectives and Goals

1. The app will be able to support more than one user in the database.
2. The app will ensure that users cannot edit or view another user's tasks.
3. A new user can add, update, and delete a task in under 10 minutes without assistance.
4. Users will be able to freely add and remove the available tags they can apply to tasks.

## Scope

### In Scope

1. A web-accessible To Do application where users can add, update, and delete tasks.
2. Users can view unfinished tasks for today, tomorrow, and the upcoming week on their dashboard.
3. Users can view all tasks on the database page.
4. Users can filter tasks by specific tags.
5. A `HOW-TO-RUN.md` file so that users can follow the instructions to run the web application.

### Out of Scope

1. Web hosting the application.
2. Displaying tasks in a calendar view.
3. Two-factor authentication for user login.
4. Providing mobile and tablet interfaces.
5. Timezone awareness.

## Definition of Done

All merge requests must be merged, reviewed, and approved by someone who did not write them. All tests must pass with at least 80% test coverage, and all coverage gaps must be explained.

## Team and Roles

| Member | GitLab User ID | Role for Sprint 1 |
|---|---|---|
| Ayesha Siddique | @a269sidd1 | Scrum Master |
| Bernie Liu | @b384liu1 | Developer |
| Claire Zheng | @c94zheng1 | Developer |
| David Wang | @d526wang1 | Developer |
| Srujan Chilukoti | @schiluko1 | Product Owner |

## Assumptions

1. The Aiven free-tier storage space is sufficient to hold all the necessary data.
2. Team members can contribute at least 2–4 hours per week outside of the Thursday lab slot toward the project.
3. There will be no connection issues with the database.

## Constraints

1. There is only one month to work on the project.
2. Most team members are unfamiliar with Flask, so there will be learning curves.

## Risks

| Risk | How Likely | How Bad | What We Will Do About It |
|---|---|---|---|
| A team member might get too sick to contribute. | Very unlikely | Possibly detrimental, depending on severity and workload. | Other team members will need to reallocate the sick member's work, potentially adjusting the goals for that sprint. |
| A team member loses their internet connection or their device stops working. | Very unlikely | Very bad | The team member will need to use a secondary device. If this is not possible, other members will need to reallocate the work and complete tasks according to their priority. |
| The project scope is too large. | Potential | Devastating | The team will need to reconsider the scope and update the charter according to agile ideology. |
| The Aiven database becomes unreachable. | Very unlikely | Bad | The team will need to contact Aiven support or use a different MySQL server. The database connection code will need to be updated, but most other database-related functions should remain mostly the same. |

## Sign-Off

Every member confirms that they have read and agree to this project charter.

| Member | Date |
|---|---|
| Ayesha Siddique | 05/11/2026 |
| Srujan Chilukoti | 05/11/2026 |
| David Wang | 05/11/2026 |
| Bernie Liu | 05/11/2026 |
| Claire Zheng | 05/11/2026 |