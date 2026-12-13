---
icon: lucide/database
description: Understand settings dictionary and attribute caches, refresh cached values, or disable caching.
---

# Caching

`ZeroSettings` caches both the settings dictionary and resolved attribute values by default. Repeated reads reuse those values, including imported objects, instead of resolving them again.

Replacing a Django settings dictionary does not automatically invalidate an existing instance. Call the private `_clear_cache()` helper without arguments to clear both cache layers, or set `use_cache=False` to read current settings on each access.

<a id="example"></a>
## Polls app example

Use the instance from [Configuration](configuration.md) with the project's `QUESTION_LIMIT=10` override:

```python
from django.test import override_settings
from polls.app_settings import poll_settings

assert poll_settings.QUESTION_LIMIT == 10
try:
    with override_settings(POLLS={"QUESTION_LIMIT": 2}):
        assert poll_settings.QUESTION_LIMIT == 10
        poll_settings._clear_cache()
        assert poll_settings.QUESTION_LIMIT == 2
finally:
    poll_settings._clear_cache()

assert poll_settings.QUESTION_LIMIT == 10
```

## Options

| Argument | Type | Default | Effect |
| --- | --- | --- | --- |
| `use_cache` | `bool` | `True` | Caches the settings dictionary and resolved attributes. |

`_clear_cache()` is an existing private helper. Call it without arguments to clear both cached attributes and the cached dictionary. Django overrides do not automatically invalidate either cache.

## Behavior

A resolved attribute is stored on the instance. The settings dictionary is also cached, so clearing only a value is insufficient when Django replaces that dictionary.

For an instance that should read Django settings on each access, disable caching. This standalone variant replaces the shared instance for this example:

```python
from django.test import override_settings
from zero_settings import ZeroSettings

poll_settings = ZeroSettings(
    "POLLS", {"QUESTION_LIMIT": 5, "ORDERING": "-pub_date"}, use_cache=False
)
with override_settings(POLLS={"QUESTION_LIMIT": 2}):
    assert poll_settings.QUESTION_LIMIT == 2
assert poll_settings.QUESTION_LIMIT == 10
```

See [Testing](testing.md) for nested overrides and cleanup.

See [Troubleshooting](troubleshooting.md#a-test-still-reads-the-old-value) if an override still returns the old value.
