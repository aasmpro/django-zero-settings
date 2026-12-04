# Package guide

`ZeroSettings` gives a Django app one place to define defaults and read overrides. Your app reads settings as attributes, and the Django project using it supplies its own values in `settings.py`.

## Install

The package requires Python 3.8 or newer and Django 2.2.8 or newer.

```sh
# uv
uv add django-zero-settings

# or pip
pip install django-zero-settings
```

[uv dependency guide](https://docs.astral.sh/uv/concepts/projects/dependencies/#adding-dependencies)

## Compatibility

CI tests the latest compatible Django patch for each pair below.

| Python | Django series tested |
| --- | --- |
| 3.8 | 2.2, 3.0, 3.1, 3.2, 4.0, 4.1, 4.2 |
| 3.9 | 2.2, 3.0, 3.1 |
| 3.10 | 3.2, 4.0, 5.0, 5.1, 5.2 |
| 3.11 | 4.1, 5.2 |
| 3.12 | 4.2, 5.0, 5.2, 6.0, 6.1 |
| 3.13 | 5.1, 5.2, 6.0, 6.1 |
| 3.14 | 5.2, 6.0, 6.1 |
| 3.15 | 6.1 |

## Define and read app settings

In the Django project's `settings.py`, use one dictionary for the app's overrides.

```python
MYAPP = {"PAGE_SIZE": 50}
```

In the app, put defaults in a `ZeroSettings` instance and give it the same key. Create the instance once Django settings are available. The constructor reads Django settings during its default prechecks.

```python
from zero_settings import ZeroSettings

app_settings = ZeroSettings(
    key="MYAPP",
    defaults={"PAGE_SIZE": 20, "RETRY_COUNT": 3},
)

assert app_settings.PAGE_SIZE == 50
assert app_settings.RETRY_COUNT == 3
```

For each key, `ZeroSettings` checks `user_settings` first, then the Django settings dictionary, then `defaults`. If Django already has a dictionary under the configured key, merging `user_settings` updates that dictionary in place. The defaults supply values for any keys that the merged settings leave out.

## Constructor options

| Argument | Behavior |
| --- | --- |
| `key` | Required. The name of the Django setting that holds the app's configuration. |
| `defaults` | Required. A dictionary of default values. |
| `user_settings` | An optional dictionary of overrides. These values take precedence and update the Django settings dictionary in place if it exists. |
| `import_strings` | A list or tuple of setting names. Dotted paths in their values resolve to imported objects. |
| `removed_settings` | A dictionary of removed setting names and optional error messages. |
| `settings_doc` | An optional URL appended to the default error message for removed settings. |
| `use_cache` | Caches the settings dictionary and individual values by default. Set to `False` to read Django settings on each access. |
| `strict_defaults` | By default, every key you configure or read must appear in `defaults`. |
| `pre_check_defaults` | Validates configured keys during construction when strict defaults are enabled. Defaults to `True`. |
| `pre_check_imports` | Resolves configured import paths during construction by default. Set to `False` to resolve on access. |
| `pre_check_removed` | Rejects removed keys in configured settings or defaults during construction by default. |

## Validate setting names

With `strict_defaults=True` and `pre_check_defaults=True`, the constructor rejects configured keys missing from `defaults`. Setting `pre_check_defaults=False` lets the instance be created, with strict validation still applied on attribute access. Use `strict_defaults=False` when you want to read extra configured keys.

Reading a key that's absent from both the merged settings and `defaults` raises `AttributeError`. Give each supported setting a default, including `None` if that is a valid value for your app.

## Resolve import paths

List the setting names that hold dotted paths in `import_strings`. A string resolves to one object. A list or tuple of paths resolves to a list of objects. A scalar value such as `None` or an already imported callable is returned unchanged.

```python
from zero_settings import ZeroSettings

json_settings = ZeroSettings(
    key="JSON_TOOLS",
    defaults={
        "PARSER": "json.loads",
        "ENCODERS": ("json.dumps",),
    },
    import_strings=("PARSER", "ENCODERS"),
)

assert json_settings.PARSER('{"enabled": true}') == {"enabled": True}
```

By default, the constructor checks import paths and raises `ImportError` on a failed import. Set `pre_check_imports=False` to resolve paths when the setting is read. An import error includes the path and the setting that supplied it.

### Import classes and functions from your app

Put these helpers in `app.utils`.

```python
class Token:
    @staticmethod
    def get_token():
        return "token"


def validate_value(token):
    return token == "token"


def validate_length(token):
    return len(token) == 5
```

List the setting names in `import_strings` to load the class and validators.

```python
from zero_settings import ZeroSettings

token_settings = ZeroSettings(
    key="APP",
    defaults={
        "TOKEN_CLASS": "app.utils.Token",
        "TOKEN_VALIDATORS": [
            "app.utils.validate_value",
            "app.utils.validate_length",
        ],
    },
    import_strings=["TOKEN_CLASS", "TOKEN_VALIDATORS"],
)

token = token_settings.TOKEN_CLASS.get_token()
for validator in token_settings.TOKEN_VALIDATORS:
    validator(token)
```

## Retire a setting

Put each retired name in `removed_settings`. Use a string to tell callers what to use instead. An empty string or `None` selects the default message, which includes the setting name and app key. If you supply `settings_doc`, the default message also includes that URL.

```python
from zero_settings import ZeroSettings

app_settings = ZeroSettings(
    key="MYAPP",
    defaults={"PAGE_SIZE": 20, "RETRY_COUNT": 3},
    removed_settings={"OLD_PAGE_SIZE": "Use PAGE_SIZE instead."},
)
```

With `pre_check_removed=True`, construction raises `RuntimeError` if the configured settings or defaults still contain a retired key. Reading a retired attribute also raises `RuntimeError`, even when the key is absent from Django settings. To defer the removal error until attribute access, set `pre_check_removed=False`. If the project still supplies the retired key and it is absent from `defaults`, set `pre_check_defaults=False` as well to defer strict validation.

## Read fresh values in tests

With caching enabled, an instance holds onto the settings dictionary and the values it has resolved. A Django settings override can replace the dictionary while the instance still holds the old one. In tests, call `_clear_cache()` inside the override before reading the setting. Clear it again afterward if you reuse the instance.

```python
from django.test import override_settings

with override_settings(MYAPP={"PAGE_SIZE": 75}):
    app_settings._clear_cache()
    assert app_settings.PAGE_SIZE == 75

app_settings._clear_cache()
```

Use `use_cache=False` for an instance that should read Django settings on each access.

In a Django test case, you can use `self.settings()` for the override.

```python
from django.test import SimpleTestCase
from zero_settings import ZeroSettings


class SettingsTests(SimpleTestCase):
    def test_override(self):
        app_settings = ZeroSettings("APP", {"TOKEN": "default-token"})
        self.assertEqual(app_settings.TOKEN, "default-token")

        with self.settings(APP={"TOKEN": "test-token"}):
            app_settings._clear_cache()
            self.assertEqual(app_settings.TOKEN, "test-token")
```

## Use settings in typed code

Type checkers can check the constructor arguments. Attribute values have type `Any` because each app defines its own keys and value types. Use `cast` when your app can supply the expected type, or validate the value at the point of use if you need a runtime check.

```python
from typing import cast

page_size = cast(int, app_settings.PAGE_SIZE)
```
