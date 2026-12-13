---
icon: lucide/book-open
description: Install Django Zero Settings and configure the Polls app with defaults and project overrides.
---

# Quickstart

Make the Polls app from Django’s tutorial configurable with `ZeroSettings`. Define defaults, override them in project settings, and use the values in the index view. The rest of this guide uses the same Polls app.

## Install

Install into the environment running your Django project:

=== "uv"

    ```sh
    uv add django-zero-settings
    ```

=== "pip"

    ```sh
    python -m pip install django-zero-settings
    ```

`ZeroSettings` does not need an entry in `INSTALLED_APPS`. The package requires Python 3.8+ and Django 2.2.8+; see [Compatibility](compatibility.md) for tested versions.

??? note "Before you start"

    Use the Polls app after [part 5 of Django’s tutorial](https://docs.djangoproject.com/en/6.1/intro/tutorial05/), with `Question` and `Choice` models, generic views, and view tests. The linked Django 6.1 tutorial requires Python 3.12 or newer.

    The examples use the `polls` package inside `djangotutorial/`, alongside `mysite/` and `manage.py`. If your app has a different package name, substitute it in file paths and imports. Keep the tutorial’s Polls entry in `INSTALLED_APPS`.

    These steps add app settings to the existing project. No model changes or migrations are needed.

## Define defaults

Create `polls/app_settings.py`:

```python
from zero_settings import ZeroSettings

poll_settings = ZeroSettings(
    key="POLLS",
    defaults={"QUESTION_LIMIT": 5, "ORDERING": "-pub_date"},
)
```

`key` names a dictionary in Django settings. `defaults` supplies fallback values and defines the supported setting names.

## Override a default

Add this to `mysite/settings.py`:

```python
POLLS = {"QUESTION_LIMIT": 10}
```

The project overrides `QUESTION_LIMIT` while `ORDERING` keeps its default.

## Read the values

From the directory containing `manage.py`, run:

```sh
python manage.py shell
```

Then read the settings:

```python
from polls.app_settings import poll_settings

assert poll_settings.QUESTION_LIMIT == 10
assert poll_settings.ORDERING == "-pub_date"
```

Construct the instance after Django settings are available. Django commands such as `manage.py shell` configure them for you.

## Use settings in the view

In `polls/views.py`, add the settings import and replace `IndexView` with:

```python
from django.utils import timezone
from django.views import generic

from .app_settings import poll_settings
from .models import Question


class IndexView(generic.ListView):
    template_name = "polls/index.html"
    context_object_name = "latest_question_list"

    def get_queryset(self):
        return Question.objects.filter(pub_date__lte=timezone.now()).order_by(
            poll_settings.ORDERING
        )[:poll_settings.QUESTION_LIMIT]
```

Keep the other views, URL patterns, and templates. With enough published questions, `/polls/` now shows ten, newest first; future questions remain excluded. Use a positive integer limit and a valid `Question` ordering field.

Continue with [Configuration](configuration.md) for explicit overrides, [Testing](testing.md) for tests of this view, or the [constructor reference](reference.md) for all options. If setup fails, see [Troubleshooting](troubleshooting.md).
