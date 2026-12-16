# Get started

Build a diary for a workshop and complete its first task. Use a fresh Django
project with the standard user model, admin, sessions, messages, static files
and app template discovery. Use a separate PostgreSQL database for this demo.

## Install from PyPI

In a Python 3.12 virtual environment, install Django Task Calendar.

```bash
python -m pip install django-task-calendar
```

The demo also needs a PostgreSQL driver. Install Psycopg and create the project.

```bash
python -m pip install 'psycopg[binary]'
django-admin startproject demo
cd demo
```

The package requires Django 5.0 exactly. In `demo/settings.py`, replace the
default SQLite connection with your PostgreSQL connection. For a local
database named `workshop` with the current user granted schema creation rights,
use the following settings after the existing app list.

```python
DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql", "NAME": "workshop"}}
INSTALLED_APPS.append("Diary")
DIARY_MANAGER = "Officer"
DIARY_USER = "ExecMember"
DIARY_TASK_OWNER_ROLES = ("ExecMember", "Officer")
```

## Create the first task

Run these commands. Choose `alex` for the username and set a password.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py shell
```

Paste this block into the Django shell once. The two groups share one
demo member. A task template stores reusable rules. Approval makes this
version available for copying into a diary with actual dates.

```python
from datetime import date, timedelta
from django.contrib.auth.models import Group, User
from Diary.api import Actor, DiaryAPI, EntrySpec
from Diary.choices import DateKind, OwnerKind

alex = User.objects.get(username="alex")
alex.first_name = "Alex"
alex.save(update_fields=["first_name"])
alex.groups.add(Group.objects.create(name="Officer"), Group.objects.create(name="ExecMember"))
groups = frozenset(alex.groups.values_list("name", flat=True))
actor = Actor(reference=f"user:{alex.pk}", groups=groups)
client = DiaryAPI(actor=actor)
client.define_milestones(definitions={"opening": "Workshop opens"})
version = client.create_template(name="Workshop").create_version(number=1)
version.add_entry(spec=EntrySpec(
    name="Confirm the room", date_kind=DateKind.RELATIVE,
    milestone_name="opening", day_offset=-1,
    owner_kind=OwnerKind.ROLE, role_ref="ExecMember",
))
version.approve()
diary = client.create_diary(
    name="Spring workshop", event_ref="workshop:1", template_name="Workshop",
    milestone_dates={"opening": date.today() + timedelta(days=7)},
)
print(diary.key)
```

Copy the printed UUID. Exit the shell and run
`python manage.py validate_diary_configuration`. Both groups must exist
and contain a member.

## Grant access to the workshop

Replace `demo/urls.py` with the following, substituting your UUID.
This demo lets **every active member of either access group** use the same
workshop. In a multi-user host, store the key on the workshop record and
override `get_diary_keys()` on each view to return only records accessible
to `self.request.user`. A URL parameter cannot grant access.

```python
from uuid import UUID
from django.contrib import admin
from django.urls import include, path
from Diary.urls import urlpatterns as defaults
from Diary.views import PersonalDiaryView, TaskDetailView, TaskCreateView, ManagerDiaryView

scope = {"permitted_diary_keys": (UUID("REPLACE_WITH_UUID"),)}
routes = [
    path("", PersonalDiaryView.as_view(**scope), name="personal-diary"),
    path("manager/", ManagerDiaryView.as_view(**scope), name="manager-diary"),
    path("tasks/new/", TaskCreateView.as_view(**scope), name="task-create"),
    path("diaries/<uuid:diary_key>/tasks/<uuid:entry_key>/",
         TaskDetailView.as_view(**scope), name="diary-task-detail"),
    *defaults,
]
urlpatterns = [
    path("admin/", admin.site.urls),
    path("diary/", include((routes, "Diary"))),
]
```

The first matching routes supply scope. Remaining package routes retain their
defaults, including empty diary scope. Django HTML templates render the pages.
The supplied `Diary/base.html` loads the stylesheet and the task detail page
loads its script. No host template is required. See
[Host page integration](integration/embedding.md) for a custom shell.

## Complete the task

Run `python manage.py runserver`. Sign in at `http://127.0.0.1:8000/admin/`
as alex, then open `http://127.0.0.1:8000/diary/`. Select **View and update task** beside **Confirm the room**
and choose **Complete**. Return to **My Diary** and check that the task has
left the open list. Completion applies to everyone in ExecMember.

For a missing task, check the printed key, group membership and selected
filters. See the [integration guide](integration/index.md) for further setup.
