![Tests](https://github.com/aasmpro/django-zero-settings/actions/workflows/tests.yml/badge.svg)
![PyPI](https://github.com/aasmpro/django-zero-settings/actions/workflows/publish.yml/badge.svg)

# [Django Zero Settings](https://gh.amiri.cc/django-zero-settings/)

**Type-safe**<br>
**app settings,**<br>
**without hassles.**

Declare reusable Django app settings as a class. Projects configure them in `settings.py`, and each new instance captures configuration and resolves its values once, immediately or lazily. Later reads return prepared attributes.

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
- [Changelog](https://gh.amiri.cc/django-zero-settings/contributing/changelog/)

Version 2.0.0 replaces the dictionary-based constructor API. There is no v1 compatibility layer.
