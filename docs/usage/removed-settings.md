---
icon: lucide/archive
description: Reject removed app settings with migration messages and control when removal checks run.
---

# Deprecation

`removed_settings` records setting names your app no longer supports and rejects them with `RuntimeError`. By default, construction checks both configured settings and defaults for those names; reading a retired attribute also raises an error.

Provide a custom message to explain the replacement, or use the default message with an optional `settings_doc` URL. This feature enforces removal immediately; it does not issue deprecation warnings or provide a warning period.

<a id="retire-a-setting"></a>
<a id="example"></a>
## Polls app example

Suppose an earlier version of your app used `OLD_QUESTION_LIMIT`. This is a hypothetical app upgrade, not a setting from the Django tutorial. Run the example with `python manage.py shell`:

```python
from django.test import override_settings
from zero_settings import ZeroSettings

with override_settings(POLLS={"OLD_QUESTION_LIMIT": 10}):
    try:
        ZeroSettings(
            key="POLLS",
            defaults={"QUESTION_LIMIT": 5, "ORDERING": "-pub_date"},
            removed_settings={"OLD_QUESTION_LIMIT": "Use POLLS.QUESTION_LIMIT instead."},
        )
    except RuntimeError as error:
        assert str(error) == "Use POLLS.QUESTION_LIMIT instead."
```

The project must replace `OLD_QUESTION_LIMIT` with `QUESTION_LIMIT` in its `POLLS` dictionary.

## Options

| Argument | Type | Default | Effect |
| --- | --- | --- | --- |
| `removed_settings` | Dictionary of names to `str` or `None`, or `None` | `None` | Rejects retired settings with custom or default messages. |
| `settings_doc` | `str` or `None` | `None` | Appends a documentation URL to the default removal message. |
| `pre_check_removed` | `bool` | `True` | Checks configured settings and defaults during construction. |

## Behavior

A nonempty custom message is used directly. An empty string or `None` selects `The 'POLLS.OLD_QUESTION_LIMIT' setting has been removed.` If `settings_doc` is supplied, that default message also directs callers to the URL. Custom messages do not receive the URL automatically.

Reading a retired attribute raises `RuntimeError` even if it is absent from project configuration.

To defer removal checks until access, disable `pre_check_removed`. If the project supplies the retired key and it is absent from defaults, also disable `pre_check_defaults` to defer strict validation:

```python
with override_settings(POLLS={"OLD_QUESTION_LIMIT": 10}):
    poll_settings = ZeroSettings(
        "POLLS",
        {"QUESTION_LIMIT": 5, "ORDERING": "-pub_date"},
        removed_settings={"OLD_QUESTION_LIMIT": None},
        pre_check_removed=False,
        pre_check_defaults=False,
    )
    try:
        poll_settings.OLD_QUESTION_LIMIT
    except RuntimeError as error:
        assert str(error) == "The 'POLLS.OLD_QUESTION_LIMIT' setting has been removed."
```
