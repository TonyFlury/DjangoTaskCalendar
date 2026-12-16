```{include} ../../Diary/HOST_EMBEDDING.md
```

## Minimal host shell

To use your own document shell with the supplied full pages, save this as
`templates/host/diary_base.html` in an installed host app and pass
`extra_context={"diary_base_template": "host/diary_base.html"}` to the view.
Keep the script block after the content so each page can load its own assets.

```django
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block diary_title %}Diary{% endblock %}</title>
  {% block diary_styles %}
    <link rel="stylesheet" href="{% static 'Diary/styles/diary.css' %}">
  {% endblock %}
  {% block diary_extra_styles %}{% endblock %}
  {% block diary_head %}{% endblock %}
</head>
<body class="diary-page">
  <main class="diary-shell">
    {% for message in messages %}<p role="status">{{ message }}</p>{% endfor %}
    {% block diary_content %}{% endblock %}
  </main>
  {% block diary_scripts %}{% endblock %}
</body>
</html>
```
