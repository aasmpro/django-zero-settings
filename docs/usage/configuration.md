---
icon: lucide/settings
description: Define app defaults, combine Django and explicit overrides, and use the resulting values in a view.
---

# Configuration

`ZeroSettings` combines app defaults with overrides from a dictionary in Django settings and exposes the resulting values as attributes. The `key` argument names that dictionary, while `defaults` supplies fallback values. Optional `user_settings` overrides take precedence over both Django settings and defaults.

This lets a reusable app define its configuration in one place while each project chooses its own values.

## Polls app settings

The [Quickstart](quickstart.md) defines `poll_settings` in `polls/app_settings.py` with these defaults:

```python
{"QUESTION_LIMIT": 5, "ORDERING": "-pub_date"}
```

The project sets `POLLS = {"QUESTION_LIMIT": 10}` in `mysite/settings.py`. The view reads the limit as `10` and the ordering as `"-pub_date"`. Follow the Quickstart for the complete [view integration](quickstart.md#use-settings-in-the-view).

## Overrides

Pass `user_settings` when you need explicit overrides. This standalone variant replaces the Quickstart instance; run it with the same project configuration.

```python
from zero_settings import ZeroSettings

poll_settings = ZeroSettings(
    key="POLLS",
    defaults={"QUESTION_LIMIT": 5, "ORDERING": "-pub_date"},
    user_settings={"ORDERING": "pub_date"},
)

assert poll_settings.QUESTION_LIMIT == 10
assert poll_settings.ORDERING == "pub_date"
```

For each name, values come from `user_settings` first, then Django's `POLLS` dictionary, then `defaults`. The merge is shallow. If Django already has the dictionary, merging `user_settings` updates it in place.

## Options

| Argument | Type | Default | Effect |
| --- | --- | --- | --- |
| `key` | `str` | Required | Names the Django setting containing app overrides. |
| `defaults` | `dict[str, Any]` | Required | Supplies fallback values and supported names for strict validation. |
| `user_settings` | `dict[str, Any]` or `None` | `None` | Supplies explicit overrides with highest precedence. |

The type notation in tables describes accepted values; Python 3.8 annotations use `Dict` and `Optional`.

<a id="constructor-options"></a>
See [Reference](reference.md) for all constructor options.

<a id="validate-setting-names"></a>
See [Validation](validation.md) for strict names and deferred checks.
