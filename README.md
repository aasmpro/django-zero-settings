![Tests](https://github.com/aasmpro/django-zero-settings/actions/workflows/tests.yml/badge.svg)
![PyPI](https://github.com/aasmpro/django-zero-settings/actions/workflows/publish.yml/badge.svg)

# [Django Zero Settings](https://gh.amiri.cc/django-zero-settings/)

**Type-safe app settings, without hassles.**

Type-safe settings management for reusable Django apps, with validation, lazy loading, import resolution and versioned deprecations.

Declare reusable Django app settings as a class. Projects configure them in `settings.py`, and each new instance captures configuration and resolves its values once, immediately or lazily. Later reads return prepared attributes.

## When to use it

Use it when you maintain a reusable Django app and need namespaced defaults, required values, custom validation, or configurable Python backends. It centralizes Django application configuration in one class while projects keep using `settings.py`.

For a few simple values, native Django `getattr(settings, name, default)` may be enough. See the [alternatives comparison](https://gh.amiri.cc/django-zero-settings/comparisons/) for django-appconf, DRF APISettings, typed settings libraries and Pydantic.

## Install

```sh
uv add django-zero-settings
# or
python -m pip install django-zero-settings
```

Requires Python 3.8+ and Django 2.2.8+. No entry in `INSTALLED_APPS` is needed.

## Declare settings

In `polls/app_settings.py`:

```python
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    PAGE_SIZE: int = 10

    def QUERY_LIMIT(self, value: int = 50) -> int:
        """Maximum number of questions to fetch."""
        if value < 1:
            raise ValueError("QUERY_LIMIT must be positive.")
        return value

    @ZeroSettings.resolve
    def BACKEND(self, value: str = "builtins.list") -> str:
        """Backend callable."""
        return value
```

Uppercase attributes supply defaults. Uppercase methods validate or transform values; omit the `value` default to make a setting required. Lowercase methods remain ordinary helpers.

Configure either form in the Django project's `settings.py`:

```python
POLLS = {"PAGE_SIZE": 20}
POLLS__QUERY_LIMIT = 100
```

After Django settings are configured:

```python
from polls.app_settings import Polls

settings = Polls(PAGE_SIZE=30)
assert settings.PAGE_SIZE == 30
assert settings.QUERY_LIMIT == 100
assert settings.BACKEND is list
```

Precedence is **constructor keyword overrides → prefixed Django setting → Django dictionary → declaration default**. With `strict=True` (the default), construction rejects unknown names, and resolution checks annotated class values and method inputs. `strict=False` skips those checks; methods and imports still run.

Namespaces default to the class name in `UPPER_SNAKE_CASE`: `PollAppSettings` becomes `POLL_APP_SETTINGS`. Set `__namespace__ = "POLLS"` to choose another namespace.

Every new instance captures current Django configuration and prepares its values once. Existing instances retain their values. Pass `lazy=True` to resolve each setting on first access; see [Settings resolution](https://gh.amiri.cc/django-zero-settings/usage/resolution/) for snapshots and instance reuse.

Use `@ZeroSettings.deprecated` to warn about old configuration or schedule its removal by app version. See [Deprecation](https://gh.amiri.cc/django-zero-settings/usage/deprecation/) for examples and version rules.

## Trade-offs

- Runtime checks validate inputs without coercion; method return values are not checked. Annotations on setting methods do not give static analyzers the type of the resolved attribute.
- Instances keep shallow configuration snapshots. Construct a fresh instance inside `override_settings`; existing instances do not refresh automatically.
- This package reads Django configuration. It does not load environment variables, `.env` files or secrets stores. Django settings must be configured before construction.
- Eager construction runs your setting methods and imports. Use `lazy=True` when deferring that work is appropriate.

See [compatibility and the CI matrix](https://gh.amiri.cc/django-zero-settings/usage/compatibility/) for supported version pairs.

## Documentation

- [Quickstart](https://gh.amiri.cc/django-zero-settings/usage/quickstart/)
- [Configuration](https://gh.amiri.cc/django-zero-settings/usage/configuration/)
- [Validation, required settings, and dependencies](https://gh.amiri.cc/django-zero-settings/usage/validation/)
- [Inheritance](https://gh.amiri.cc/django-zero-settings/usage/inheritance/)
- [Import resolution](https://gh.amiri.cc/django-zero-settings/usage/imports/)
- [Deprecation](https://gh.amiri.cc/django-zero-settings/usage/deprecation/)
- [Settings resolution and instance reuse](https://gh.amiri.cc/django-zero-settings/usage/resolution/)
- [Testing](https://gh.amiri.cc/django-zero-settings/usage/testing/)
- [Typing](https://gh.amiri.cc/django-zero-settings/usage/typing/)
- [API reference](https://gh.amiri.cc/django-zero-settings/usage/api-reference/)
- [Errors & warnings](https://gh.amiri.cc/django-zero-settings/usage/errors/)
- [Compatibility](https://gh.amiri.cc/django-zero-settings/usage/compatibility/)
- [Development](https://gh.amiri.cc/django-zero-settings/contributing/)
- [Release workflow](https://gh.amiri.cc/django-zero-settings/contributing/releases/)
- [Changelog](https://gh.amiri.cc/django-zero-settings/contributing/changelog/)
- [FAQ](https://gh.amiri.cc/django-zero-settings/usage/faq/)
- [Alternatives and migration](https://gh.amiri.cc/django-zero-settings/comparisons/)
- [Migrate from v1 to v2](https://gh.amiri.cc/django-zero-settings/usage/migration-v2/)
