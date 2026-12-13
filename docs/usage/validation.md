---
icon: lucide/check
description: Catch misspelled setting names, choose strict or permissive validation, and control when name checks run.
---

# Validation

With `strict_defaults=True`, the keys in `defaults` define the supported setting names. Unknown configured names raise `AttributeError` during construction by default, helping catch misspellings before the app uses them.

Set `pre_check_defaults=False` to defer this check until access, or `strict_defaults=False` to accept extra configured names. A name missing from both configuration and defaults still raises `AttributeError`. These checks validate names, not value types.

<a id="example"></a>
## Polls app example

Run these standalone examples with `python manage.py shell` from `djangotutorial/`. The misspelled project setting causes construction to fail.

```python
from django.test import override_settings
from zero_settings import ZeroSettings

with override_settings(POLLS={"QUESTION_LIMT": 10}):
    try:
        ZeroSettings("POLLS", {"QUESTION_LIMIT": 5})
    except AttributeError as error:
        assert str(error) == "Invalid setting: 'POLLS.QUESTION_LIMT'"
```

## Options

| Argument | Type | Default | Effect |
| --- | --- | --- | --- |
| `strict_defaults` | `bool` | `True` | Requires configured and accessed names to exist in defaults. |
| `pre_check_defaults` | `bool` | `True` | Checks configured names during construction when strict mode is enabled. |

## Behavior

Disable the precheck to defer strict validation until attribute access.

```python
with override_settings(POLLS={"QUESTION_LIMT": 10}):
    poll_settings = ZeroSettings(
        "POLLS", {"QUESTION_LIMIT": 5}, pre_check_defaults=False
    )
    try:
        poll_settings.QUESTION_LIMT
    except AttributeError as error:
        assert "POLLS.QUESTION_LIMT" in str(error)
```

Use permissive mode to accept additional configured names.

```python
with override_settings(POLLS={"INDEX_TITLE": "Latest polls"}):
    poll_settings = ZeroSettings(
        "POLLS", {"QUESTION_LIMIT": 5}, strict_defaults=False
    )
    assert poll_settings.INDEX_TITLE == "Latest polls"
```

Even in permissive mode, a name absent from both overrides and defaults raises `AttributeError`. Give supported settings defaults, including `None` when appropriate.

See [Troubleshooting](troubleshooting.md#a-setting-name-is-rejected) if a name is rejected unexpectedly.
