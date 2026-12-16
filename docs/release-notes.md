# Release notes

The current package metadata specifies Python 3.12 or later, Django 5.0
exactly and the GPL-3.0-or-later licence. Use PostgreSQL. The quick start
was checked with Python 3.12 and PostgreSQL 16.

When upgrading, back up the database, run `python manage.py migrate`,
refresh static assets and run `python manage.py validate_diary_configuration`.

Dates marked “build” come from the local wheels. Publication dates are unconfirmed.

```{include} ../CHANGELOG.md
:start-after: "# Version timeline"
```
