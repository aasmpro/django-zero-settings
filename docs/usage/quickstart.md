---
icon: lucide/rocket
description: Install Django Zero Settings, declare defaults, configure the project, and read your first settings.
---

# Quickstart

Use Django Zero Settings in an existing Django project. The examples call your app `polls`; substitute your app's package name in paths and imports. Run commands from the directory containing `manage.py`.

## Install

=== "uv"

    ```sh
    uv add django-zero-settings
    ```

=== "pip"

    ```sh
    python -m pip install django-zero-settings
    ```

Python 3.8+ and Django 2.2.8+ are required. No `INSTALLED_APPS` entry is needed for this package.

## Define defaults

Create `polls/app_settings.py`:

```python
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    ORDERING = "-pub_date"

    def QUERY_LIMIT(self, value: int = 5):
        """Maximum number of published questions to show."""
        if value < 1:
            raise ValueError("QUERY_LIMIT must be positive.")
        return value
```

The class name supplies the `POLLS` namespace. Uppercase names declare settings; lowercase methods are ordinary helpers. Methods receive the configured value or their `value` parameter default. With the default `strict=True`, the input must match its annotation before the method runs.

## Configure the project

In the project's `settings.py`, use either form, or combine them:

```python
POLLS = {"ORDERING": "-pub_date"}
POLLS__QUERY_LIMIT = 10
```

A prefixed setting wins over the same name in the dictionary. Explicit constructor keyword overrides win over both.

## Read settings

In `python manage.py shell`:

```python
from polls.app_settings import Polls

assert Polls().QUERY_LIMIT == 10
assert Polls(QUERY_LIMIT=2).QUERY_LIMIT == 2
```

Construction prepares all settings once, and later attribute reads reuse those values. Create instances after Django settings are configured. For deferred methods and imports, see [lazy resolution](resolution.md#resolve-lazily).

## Use settings in a view (optional)

If your app has the `Question` model, index template, and URL configuration from Django's Polls tutorial, use the settings in `polls/views.py`:

```python
from django.utils import timezone
from django.views import generic

from .app_settings import Polls
from .models import Question


class IndexView(generic.ListView):
    template_name = "polls/index.html"
    context_object_name = "latest_question_list"

    def get_queryset(self):
        settings = Polls()
        return Question.objects.filter(pub_date__lte=timezone.now()).order_by(
            settings.ORDERING
        )[:settings.QUERY_LIMIT]
```

See [Configuration](configuration.md) for namespaces and configuration sources, [Inheritance](inheritance.md) for subclassing, or [Instance reuse](resolution.md#reuse-an-instance) for cached factories. If an example fails, use the [troubleshooting index](errors.md#troubleshooting).
