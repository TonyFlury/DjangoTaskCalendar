# Django Task Calendar

Plan work around milestones, share tasks with a team and see what needs
attention today. This guide covers version {sub-ref}`release`.

- **[Get started](quickstart.md)** — install the app and complete a workshop task.
- **[Integrate Diary](integration/index.md)** — connect your records, permissions and pages.
- **[Use Diary](integration/USER_GUIDE.md)** — find your tasks, manage a team or build a template.

![My Diary showing one ready workshop task](_static/personal.png)

## How a diary works

For a workshop, annual event or recurring project, approve a version of a
task template and supply the milestone dates. Diary calculates deadlines
from those dates. For example, a room check can be due one day before a
workshop opens. You can also start with an empty diary and apply a template
later. Revising the template leaves existing diaries unchanged.

People can switch between list, day, week and month views. Assign a task to
one person, a group or the whole team. When someone completes a shared task,
it is complete for everyone. Managers can trace dependencies in a graph,
review completion history and adjust dates where permissions allow.

## Connecting your site

Use the supplied Django pages or [embed components](integration/embedding.md)
in your own templates. Your site handles sign-in and decides which diaries
each person can open. The default routes grant no diary access. Supply
permitted diary keys from trusted host records for every page and data request.

```{toctree}
:hidden:
:maxdepth: 2

quickstart
integration/index
integration/USER_GUIDE
glossary
release-notes
```
