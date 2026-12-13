---
icon: lucide/wrench
description: Diagnose Django setup errors, invalid configuration, import failures, and stale cached settings.
---

# Troubleshooting

Find the symptom below, check its cause, and apply the fix. Examples use the `POLLS` dictionary and `poll_settings` instance from the [Quickstart](quickstart.md).

## Django settings are not configured

An `ImproperlyConfigured` error mentioning `DJANGO_SETTINGS_MODULE` can occur when constructing `ZeroSettings` outside a configured Django process. Default constructor checks read Django settings, even when you supply `user_settings`.

Before constructing the instance, check whether Django settings have been initialized:

```python
from django.conf import settings

print(settings.configured)
```

`False` means settings have not been initialized yet; it can also mean Django has not loaded the module named by `DJANGO_SETTINGS_MODULE` yet. If accessing settings raises `ImproperlyConfigured`, check that the environment variable names your project's settings module and that the module is importable.

For interactive use, run this from the directory containing `manage.py`, in your project's environment:

```sh
python manage.py shell
```

Import your app's settings object inside that shell. For a standalone script using your project, set `DJANGO_SETTINGS_MODULE` to your project's settings module and call `django.setup()` before importing app code. Keep the `ZeroSettings` instance in the app's `app_settings.py`; import it after Django settings are available.

## An override dictionary causes unexpected errors

The Django setting named by `key` must be a dictionary. For example, `POLLS = []` can result in `AttributeError: Invalid setting: 'POLLS.QUESTION_LIMIT'` when reading `QUESTION_LIMIT`, even though that name exists in defaults.

Inspect the configured type in `python manage.py shell`, before importing your app's settings object:

```python
from django.conf import settings

print(type(getattr(settings, "POLLS", {})).__name__)
```

The result should be `dict`. Replace a list, string, or `None` in your project's `settings.py` with a dictionary:

```python
POLLS = {"QUESTION_LIMIT": 10}
```

Use `POLLS = {}` or omit the setting to use app defaults. Restart the affected Django process after editing the file. The `defaults` and `user_settings` constructor arguments also expect dictionaries; see [Configuration](configuration.md).

## A setting name is rejected

`AttributeError: Invalid setting: 'POLLS.QUESTION_LIMT'` usually means a misspelled or unsupported name. With the default `strict_defaults=True`, construction checks configured names against `defaults`; attribute access checks names too.

Compare the name in the error with the app's defaults. Correct the spelling in both your configuration and the code reading it. When adding an app setting, add its fallback value to `defaults` as well. If the error names a supported setting, check the dictionary type above.

`pre_check_defaults=False` defers the configured-name check until access. Use `strict_defaults=False` only when your app intentionally accepts additional configured names. See [Validation](validation.md) for examples and the behavior of missing names.

## An import fails during startup

An `ImportError` beginning with `Could not import` identifies the dotted path and setting name that failed. Selected imports are resolved during construction by default, so the error can appear before your app reads the setting.

Check the effective value in the project's override dictionary and app defaults, including any explicit `user_settings`. The path must name an importable module followed by an object, such as `builtins.str`. In `python manage.py shell`, use `django.utils.module_loading.import_string()` with the exact path from the error to reproduce the failure. Correct the module or object name, or install the dependency into the environment running Django.

If the traceback shows a circular import or `AppRegistryNotReady`, inspect module-level imports in the target module. Move model imports into the function that uses them when appropriate. Set `pre_check_imports=False` only when resolution should happen later, after Django's app registry is ready. This moves the import attempt to first access; it does not repair an invalid path or disable the other constructor checks.

For lists and tuples, every element must be a dotted string. An already imported object can be a scalar value, but collection elements are passed to `import_string()`. See [Imports](imports.md).

## A test still reads the old value

`override_settings()` does not invalidate an existing `ZeroSettings` instance. The instance caches both the settings dictionary and resolved attributes by default.

Clear both caches inside the override before reading values, then clear them again after Django restores the original settings. This example uses the instance from the Quickstart:

```python
from django.test import override_settings
from polls.app_settings import poll_settings

try:
    with override_settings(POLLS={"QUESTION_LIMIT": 5}):
        poll_settings._clear_cache()
        assert poll_settings.QUESTION_LIMIT == 5
finally:
    poll_settings._clear_cache()
```

`_clear_cache()` is a private helper; call it without arguments to clear both cache layers. The `finally` block ensures cleanup even if the assertion fails. Alternatively, construct an instance with `use_cache=False` to read current settings on each access. See [Caching](caching.md) and [Testing](testing.md) for nested overrides and restoration.
