# Django Task Calendar

Plan recurring work in Django. Turn milestones into task deadlines, assign
work to people or teams, and see which tasks are ready, blocked or late.

- Reuse versioned task templates across projects.
- Browse tasks by list, day, week or month.
- Trace dependencies in the manager graph and review completion history.

## Quick start

Requires **Python 3.12+**, **Django 5.0 exactly** and **PostgreSQL**.

From the repository root, install `django-task-calendar` into your project’s virtual environment.

```bash
python -m pip install . 'psycopg[binary]'
```

In `settings.py`, register the app and name your Django groups.

```python
INSTALLED_APPS.append("Diary")
DIARY_MANAGER = "Officer"
DIARY_USER = "ExecMember"
DIARY_TASK_OWNER_ROLES = ("ExecMember", "Officer")
```

Run `python manage.py migrate` from your project directory.
Follow the [workshop walkthrough](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/docs/quickstart.md#create-the-first-task)
to populate the groups, grant diary access and complete your first task.

## Documentation

[Installation](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/docs/quickstart.md) ·
[Integration and APIs](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/Diary/README.md) ·
[User and manager guide](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/Diary/USER_GUIDE.md) ·
[Build instructions](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/BUILD.md) ·
[Changelog](https://github.com/TonyFlury/DjangoTaskCalendar/blob/main/CHANGELOG.md)

Licensed under [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html).
