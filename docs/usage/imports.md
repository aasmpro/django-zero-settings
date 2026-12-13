---
icon: lucide/code
description: Resolve dotted paths to Python objects, configure collections of imports, and defer eager import checks.
---

# Imports

Settings listed in `import_strings` can hold dotted Python paths instead of imported objects. `ZeroSettings` resolves a string to an object, or a list or tuple of paths to a list of objects, when the setting is read.

Imports are also checked during construction by default. Set `pre_check_imports=False` to defer resolution until access. This allows projects to select functions or classes through configuration without importing them in their settings module.

<a id="resolve-import-paths"></a>
<a id="example"></a>
## Polls app example

Add optional queryset filters to the tutorial’s Polls index. These helpers are new extensions introduced by this guide.

Create `polls/filters.py`. Each function accepts and returns a `Question` queryset:

```python
from django.utils import timezone


def published_questions(queryset):
    return queryset.filter(pub_date__lte=timezone.now())


def with_choices(queryset):
    return queryset.filter(choice__isnull=False).distinct()
```

Replace `polls/app_settings.py` from [Configuration](configuration.md) with this variant:

```python
from zero_settings import ZeroSettings

poll_settings = ZeroSettings(
    key="POLLS",
    defaults={
        "QUESTION_LIMIT": 5,
        "ORDERING": "-pub_date",
        "QUESTION_FILTER": "polls.filters.published_questions",
    },
    import_strings=["QUESTION_FILTER"],
)
```

In `IndexView.get_queryset()`, replace the method body with:

```python
queryset = poll_settings.QUESTION_FILTER(Question.objects.all())
return queryset.order_by(poll_settings.ORDERING)[:poll_settings.QUESTION_LIMIT]
```

The default helper retains the tutorial's exclusion of future questions. Changing the helper changes which questions the index can display, so preserve that rule in replacement filters unless you intend to change publication behavior.

## Collections

For several filters, use a separate variant of `polls/app_settings.py`:

```python
from zero_settings import ZeroSettings

poll_settings = ZeroSettings(
    key="POLLS",
    defaults={
        "QUESTION_LIMIT": 5,
        "ORDERING": "-pub_date",
        "QUESTION_FILTERS": (
            "polls.filters.published_questions",
            "polls.filters.with_choices",
        ),
    },
    import_strings=["QUESTION_FILTERS"],
)
```

Use this method body instead of the scalar-filter example:

```python
queryset = Question.objects.all()
for filter_questions in poll_settings.QUESTION_FILTERS:
    queryset = filter_questions(queryset)
return queryset.order_by(poll_settings.ORDERING)[:poll_settings.QUESTION_LIMIT]
```

This version displays published questions that have choices. `distinct()` prevents questions with several choices appearing more than once. Existing questions without choices disappear from the index in this optional variant.

## Options

| Argument | Type | Default | Effect |
| --- | --- | --- | --- |
| `import_strings` | List or tuple of `str`, or `None` | `None` | Selects setting names whose values should be imported. |
| `pre_check_imports` | `bool` | `True` | Resolves selected values during construction to check imports. |

## Behavior

A string resolves to one object. A list or tuple of paths resolves to a list of objects. `None` and scalar imported objects pass through unchanged. Collection elements must be dotted strings, rather than already imported objects.

Eager checks resolve imports and may execute module code. The helpers above avoid importing app models at module level. Set `pre_check_imports=False` to defer resolution until access; this does not disable other constructor checks.

Project overrides can also supply dotted paths under `POLLS` in `mysite/settings.py`.

## Errors

A failed import raises `ImportError` during construction by default, or on access when its precheck is disabled. The message includes the path and setting name, for example `Could not import 'polls.filters.missing_filter' for setting 'POLLS.QUESTION_FILTER'`.

See [Troubleshooting](troubleshooting.md#an-import-fails-during-startup) to diagnose paths, dependencies, and imports that run before Django is ready.
