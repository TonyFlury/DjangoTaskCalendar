"""Sphinx configuration for the reusable Diary app."""
import tomllib
from pathlib import Path

metadata = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text())
project = "Django Task Calendar"
release = metadata["project"]["version"]
extensions = ["myst_parser", "sphinx.ext.autodoc"]
myst_heading_anchors = 4
exclude_patterns = ["design", "_build"]
html_theme = "furo"
html_title = f"{project} {release}"
html_static_path = ["_static"]
html_show_sourcelink = False
nitpicky = True


def resolve_guide_links(app, path, docname, content):
    """Resolve repository links relative to the Sphinx page that includes them."""
    targets = {
        "CHANGELOG.md": ("Diary/MANAGER_GRAPH.md", "integration/MANAGER_GRAPH.md"),
        "MANAGEMENT_COMMANDS.md": ("../docs/management-commands/", "../management-commands/"),
        "USER_GUIDE.md": ("(README.md)", "(index.md)"),
    }
    if path.name in targets:
        content[0] = content[0].replace(*targets[path.name])


def setup(app):
    app.connect("include-read", resolve_guide_links)
    return {"parallel_read_safe": True}


# Import the checkout for autodoc without requiring a running host or database.
import sys

import django
from django.conf import settings

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
settings.configure(
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "Diary"],
    DIARY_MANAGER="Officer",
    DIARY_USER="ExecMember",
    DIARY_TASK_OWNER_ROLES=("ExecMember", "Officer"),
)
django.setup()

# Standard library types have no local documentation targets.
nitpick_ignore = [("py:class", "uuid.UUID"), ("py:class", "datetime.date")]
