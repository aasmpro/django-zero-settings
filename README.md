![Tests](https://github.com/aasmpro/django-zero-settings/actions/workflows/tests.yml/badge.svg)
![PyPI](https://github.com/aasmpro/django-zero-settings/actions/workflows/publish.yml/badge.svg)

# Django Zero Settings

Django Zero Settings helps you manage settings for reusable Django apps. Define defaults in your app, let projects override them in `settings.py`, and read the values as attributes. The utility checks setting names, resolves dotted import paths for settings you choose, and can flag settings your app has removed. Its settings API is inspired by [Django REST Framework](https://www.django-rest-framework.org/api-guide/settings/).

## Install

```sh
# uv
uv add django-zero-settings

# or pip
pip install django-zero-settings
```

Requires Python 3.8 or newer and Django 2.2.8 or newer. [Compatibility matrix](https://github.com/aasmpro/django-zero-settings/blob/master/docs/usage.md#compatibility) · [uv dependency guide](https://docs.astral.sh/uv/concepts/projects/dependencies/#adding-dependencies)

## Usage

Define the your app’s module defaults, example `reports/app_settings.py`.

```python
from zero_settings import ZeroSettings

report_settings = ZeroSettings(
    key="REPORTS",
    defaults={"PAGE_SIZE": 25, "MAX_EXPORT_ROWS": 1000},
)
```

A project that uses the app can show more reports per page by overriding `PAGE_SIZE` in its Django `settings.py`.

```python
REPORTS = {"PAGE_SIZE": 50}
```

The app reads `report_settings.PAGE_SIZE` as `50` and `report_settings.MAX_EXPORT_ROWS` as the default `1000`.

## Documentation

- [Constructor options](https://github.com/aasmpro/django-zero-settings/blob/master/docs/usage.md#constructor-options)
- [Dotted imports](https://github.com/aasmpro/django-zero-settings/blob/master/docs/usage.md#resolve-import-paths)
- [Removed settings](https://github.com/aasmpro/django-zero-settings/blob/master/docs/usage.md#retire-a-setting)
- [Caching in Django tests](https://github.com/aasmpro/django-zero-settings/blob/master/docs/usage.md#read-fresh-values-in-tests)
- [Type hints](https://github.com/aasmpro/django-zero-settings/blob/master/docs/usage.md#use-settings-in-typed-code)
- [Development, testing, and releases](https://github.com/aasmpro/django-zero-settings/blob/master/docs/contributing.md)
- [Changelog](https://github.com/aasmpro/django-zero-settings/blob/master/CHANGELOG.md)
