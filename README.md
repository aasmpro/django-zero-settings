![Tests](https://github.com/aasmpro/django-zero-settings/actions/workflows/tests.yml/badge.svg)
![PyPI](https://github.com/aasmpro/django-zero-settings/actions/workflows/publish.yml/badge.svg)

# [Django Zero Settings](https://gh.amiri.cc/django-zero-settings/)

Django app settings, without the hassle. Define defaults in your reusable app, let projects override them in `settings.py`, and read the values as attributes. Django Zero Settings checks setting names, resolves selected dotted import paths, and rejects removed settings with migration messages. Its settings API is inspired by [Django REST Framework](https://www.django-rest-framework.org/api-guide/settings/).

## Install

```sh
# uv
uv add django-zero-settings

# or pip
python -m pip install django-zero-settings
```

Requires Python 3.8 or newer and Django 2.2.8 or newer. No entry in `INSTALLED_APPS` is needed. See [Compatibility](https://gh.amiri.cc/django-zero-settings/usage/compatibility/) for tested versions.

## Usage

For an existing Polls tutorial project, define defaults in `polls/app_settings.py`:

```python
from zero_settings import ZeroSettings

poll_settings = ZeroSettings(
    key="POLLS",
    defaults={"QUESTION_LIMIT": 5, "ORDERING": "-pub_date"},
)
```

Override the question limit in `mysite/settings.py`:

```python
POLLS = {"QUESTION_LIMIT": 10}
```

Read the values in your app, or try this in `python manage.py shell`:

```python
from polls.app_settings import poll_settings

assert poll_settings.QUESTION_LIMIT == 10
assert poll_settings.ORDERING == "-pub_date"
```

Django settings must be available before importing `polls.app_settings`. Follow the [Quickstart](https://gh.amiri.cc/django-zero-settings/usage/quickstart/) for prerequisites, installation, and the complete Polls view integration. The remaining guides use the same Polls app.

## Documentation

- [Quickstart: install and configure the Polls app](https://gh.amiri.cc/django-zero-settings/usage/quickstart/)
- [Configuration and explicit overrides](https://gh.amiri.cc/django-zero-settings/usage/configuration/)
- [Validation](https://gh.amiri.cc/django-zero-settings/usage/validation/)
- [Imports](https://gh.amiri.cc/django-zero-settings/usage/imports/#resolve-import-paths)
- [Deprecation](https://gh.amiri.cc/django-zero-settings/usage/removed-settings/#retire-a-setting)
- [Caching](https://gh.amiri.cc/django-zero-settings/usage/caching/)
- [Testing with Django overrides](https://gh.amiri.cc/django-zero-settings/usage/testing/)
- [Typing](https://gh.amiri.cc/django-zero-settings/usage/typing/#use-settings-in-typed-code)
- [Constructor reference](https://gh.amiri.cc/django-zero-settings/usage/reference/)
- [Troubleshooting](https://gh.amiri.cc/django-zero-settings/usage/troubleshooting/)
- [Compatibility](https://gh.amiri.cc/django-zero-settings/usage/compatibility/)
- [Development, testing, and releases](https://gh.amiri.cc/django-zero-settings/contributing/)
- [Changelog](https://gh.amiri.cc/django-zero-settings/contributing/changelog/)
