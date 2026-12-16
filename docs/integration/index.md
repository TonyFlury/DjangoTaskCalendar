# Integrate Diary

Start with the [workshop example](../quickstart.md). The host owns the
workshop record and decides who can see it. Diary stores the task plan,
calculates dates and checks task permissions.

1. Configure access groups and ownership roles. Validate their membership.
2. Define milestones and approve a task template. Save the returned diary
   UUID with the workshop in the same transaction.
3. Derive permitted UUIDs from the signed-in user's workshop access on
   every request. Use the same policy for pages and data reads.
4. Use the API for changes and keep an explicit event reference for retries.

```{toctree}
:maxdepth: 1

configuration
pages
embedding
CALENDAR_VIEWS
MANAGER_GRAPH
templates
python-api
reference
tasks
http-api
styling
operations
MANAGEMENT_COMMANDS
../management-commands/README
../management-commands/validate_diary_configuration
../management-commands/manage_diaries
../management-commands/manage_diary_templates
../management-commands/transfer_diary_templates
```
