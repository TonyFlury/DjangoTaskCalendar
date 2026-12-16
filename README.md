# Django Task Calendar

Django Task Calendar helps teams organise recurring work around important dates.
Use it to prepare for a workshop, run an annual event or coordinate a project.
Your Django site controls sign-in and decides which diaries each person can open.

![My Diary showing a ready workshop task](https://raw.githubusercontent.com/TonyFlury/DjangoTaskCalendar/main/docs/_static/personal.png)

## How it works

Build a reusable task template and approve a version. When you create a diary,
supply milestone dates and let Diary calculate the due dates. For example,
a room check can be due one day before a workshop opens. You can also start
with an empty diary and apply a template later. Updating a template leaves
existing diaries unchanged.

People can find their tasks in a list or switch to day, week and month views.
A task can belong to a person, a group or the whole team. One completion
finishes shared work for everyone. Managers can inspect dependencies in a
graph, review completion history and adjust permitted dates.

## Installation and guides

The distribution is `django-task-calendar`. Register the app as `Diary`.
Use Python 3.12 or later and PostgreSQL. The package pins Django to 5.0.
Check that requirement before installing in an existing project.

- [Get started](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/docs/quickstart.md) walks through building the wheel, configuring groups, granting access and completing a task.
- [Integrate Diary](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/Diary/README.md) covers settings, Python and HTTP APIs, permissions and styling.
- [Use Diary](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/Diary/USER_GUIDE.md) explains everyday tasks and manager workflows.
- [Build the package and documentation](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/BUILD.md) describes local checks.

Use the supplied Django pages or embed individual components in your own
templates. The default routes grant no diary access. Supply permitted diary
keys from trusted host records for every page and data request.

## Licence

[GNU General Public License version 3 or later](https://www.gnu.org/licenses/gpl-3.0.html).
