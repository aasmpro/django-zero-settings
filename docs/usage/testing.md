---
title: Test Django app settings with override_settings
icon: lucide/flask-conical
description: Create fresh instances inside Django overrides and manage optional factory caching in tests.
---

# Testing

Construct settings inside Django's `override_settings()` or `self.settings()` context:

```python
from django.test import SimpleTestCase
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    QUERY_LIMIT = 5


class PollSettingsTests(SimpleTestCase):
    def test_project_configuration(self):
        original = Polls()
        with self.settings(POLLS__QUERY_LIMIT=2):
            changed = Polls()
            self.assertEqual(changed.QUERY_LIMIT, 2)
            self.assertEqual(Polls(QUERY_LIMIT=3).QUERY_LIMIT, 3)
        self.assertEqual(original.QUERY_LIMIT, 5)
        self.assertEqual(changed.QUERY_LIMIT, 2)
        self.assertEqual(Polls().QUERY_LIMIT, 5)
```

Each instance retains its resolved values. An instance created before entering an override does not refresh automatically. Both dictionary and prefixed overrides work, and constructor overrides keep highest precedence.

## Lazy snapshots

Construct lazy instances inside the override too. Configuration is captured during construction, even if first access happens later:

```python
from django.test import override_settings
from polls.app_settings import Polls

with override_settings(POLLS__QUERY_LIMIT=2):
    pending = Polls(lazy=True)

assert pending.QUERY_LIMIT == 2
```

For lazy error tests, assert around the attribute read. Name/deprecation errors still happen during construction; required-value, annotation, method, import, and dependency-cycle errors happen on access. Failed resolution can be retried, while successfully resolved values remain stored.

## Failure assertions

Use exception assertions around construction for eager errors and around attribute access for deferred errors. Deprecation warnings and retirement errors always belong around construction, including with `strict=False` and `lazy=True`.

```python
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from zero_settings import ZeroSettings


class RequiredSettings(ZeroSettings):
    def API_TOKEN(self, value):
        return value


class LegacySettings(ZeroSettings):
    @ZeroSettings.deprecated("Use API_TOKEN instead.")
    def OLD_TOKEN(self, value=None):
        return value


class SettingsFailureTests(SimpleTestCase):
    def test_eager_required_value(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "is required"):
            RequiredSettings()

    def test_lazy_required_value(self):
        pending = RequiredSettings(strict=False, lazy=True)
        with self.assertRaisesMessage(ImproperlyConfigured, "is required"):
            pending.API_TOKEN

    def test_deprecation_warning(self):
        with self.assertWarnsMessage(FutureWarning, "Use API_TOKEN instead."):
            LegacySettings(strict=False, lazy=True, OLD_TOKEN="example")
```

See [mode combinations](errors.md#mode-combinations), [deprecation behavior](errors.md#deprecation-behavior), and [warning filters](errors.md#warning-filters) for the full set of cases to assert. Configure only the test namespace so unrelated project overrides cannot mask the intended failure.

## Cached factories

For the cached `get_settings()` factory from [Instance reuse](resolution.md), clear the factory before reading overridden values and after restoration:

```python
from django.test import override_settings

try:
    with override_settings(POLLS__QUERY_LIMIT=2):
        get_settings.cache_clear()
        assert get_settings().QUERY_LIMIT == 2
finally:
    get_settings.cache_clear()
```

This snippet assumes `get_settings` is imported from your application's factory module. Clearing a factory does not update an instance already assigned to a module-level variable.

## Run the package suite

From this repository:

```sh
DJANGO_SETTINGS_MODULE=settings uv run --locked --directory tests python -m django test
```
