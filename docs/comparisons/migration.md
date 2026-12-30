---
title: Migrate to Django Zero Settings
description: Migrate reusable Django app configuration from native lookups, django-appconf, typed-app-settings, django-app-settings, APISettings, Pydantic and other helpers to ZeroSettings.
icon: lucide/arrow-right-left
---

# Migrate to Django Zero Settings

<span id="migrate-from-django-appconf-or-drf-apisettings"></span>

Bring your reusable app's configuration into one class with **input validation**,
**backend imports**, **independent instances** and **versioned setting retirement**.
Choose your current approach below for the declaration, project-setting and
consumer changes needed to move to ZeroSettings.

| Migrate from | Guide |
| --- | --- |
| Native Django lookups | [Move defaults and consumer reads](#from-native-django) |
| django-appconf | [Move from the shared Django holder to instances](#from-django-appconf) |
| django-app-settings | [Replace setting objects and explicit checks](#from-django-app-settings) |
| typed-app-settings | [Move annotated declarations and imports](#from-typed-app-settings) |
| django-yaa-settings | [Replace the module view with a settings class](#from-django-yaa-settings) |
| django-pluggableappsettings | [Move descriptors, casting and aliases](#from-django-pluggableappsettings) |
| djappsettings | [Move app module defaults into a class](#from-djappsettings) |
| djangorestframework APISettings | [Replace a custom borrowed helper](#from-a-custom-drf-apisettings-instance) |
| Pydantic with a Django adapter | [Move Django sourcing and app-setting checks](#from-pydantic) |
| django-zero-settings v1 | [Upgrade the old constructor API](../usage/migration-v2.md) |

## Set up the target class

Install `django-zero-settings` using the [quickstart](../usage/quickstart.md#install).
The guides use this target in `polls/app_settings.py`. Run each source example
separately with Django configured and no `POLLS*` overrides; helpers that change
shared settings or module objects can affect later examples.

```python title="ZeroSettings: polls/app_settings.py"
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    PAGE_SIZE: int = 10

    @ZeroSettings.resolve
    def BACKEND(self, value: str = "builtins.list"):
        return value
```

The `PAGE_SIZE` annotation adds runtime input checks by default. Review existing
configured values before release; string inputs require explicit conversion in
a setting method. See [input typing](../usage/typing.md).

Set project values in Django's `settings.py`:

```python title="Project settings"
POLLS__PAGE_SIZE = 20
```

Alternatively, use `POLLS = {"PAGE_SIZE": 20}`. Constructor keywords take priority
over prefixed names, the app dictionary and declaration defaults. The single
underscore name `POLLS_PAGE_SIZE` used by several alternatives must be renamed;
it does not configure this class.

After Django is configured, replace consumer reads with instance attributes:

```python title="Read migrated settings"
from polls.app_settings import Polls

config = Polls()
assert config.PAGE_SIZE == 20
assert config.BACKEND is list
assert Polls(PAGE_SIZE=30).PAGE_SIZE == 30
```

The `BACKEND` declaration shows how configurable import paths move into the
class. Omit it if your app has no configurable backend.

## Choose your migration

<span id="from-native-django"></span>

??? example "From native Django lookups"

    **Centralize defaults and checks** as your app grows beyond independent lookups.

    ```python title="Before: native Django"
    from django.conf import settings

    assert getattr(settings, "POLLS_PAGE_SIZE", 10) == 10
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Defaults | Move each `getattr` fallback into the `Polls` class above. |
    | Project configuration | Rename `POLLS_PAGE_SIZE` to `POLLS__PAGE_SIZE`, or use the `POLLS` dictionary. |
    | Consumer reads | Replace `getattr(settings, "POLLS_PAGE_SIZE", 10)` with `Polls().PAGE_SIZE` or a deliberately reused instance. |
    | Custom checks | Move validation and transformation into setting methods; add supported input annotations when you want runtime checks. |

    Django reads can observe changed configuration. A ZeroSettings instance retains its shallow snapshot; create a fresh instance when new configuration should apply.

<span id="from-django-appconf"></span>

??? example "From django-appconf"

    **Own configuration per instance** and add dependencies and retirement policy without publishing defaults into Django’s settings holder.

    ```python title="Before: django-appconf"
    from appconf import AppConf
    from django.conf import settings


    class PollConf(AppConf):
        PAGE_SIZE = 10

        class Meta:
            prefix = "polls"


    assert settings.POLLS_PAGE_SIZE == 10
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Declarations | Replace `AppConf` with `ZeroSettings`, and remove `Meta.prefix`. The `Polls` class derives the `POLLS` namespace. |
    | Project configuration | Rename `POLLS_PAGE_SIZE` to `POLLS__PAGE_SIZE`, or use `POLLS = {"PAGE_SIZE": 20}`. |
    | Consumer reads | Replace `django.conf.settings.POLLS_PAGE_SIZE` with an attribute on a `Polls` instance. |
    | Configure hooks | Move `configure_page_size(self, value)` into `PAGE_SIZE(self, value=10)`; combined checks can read dependencies through `self`. |

    ZeroSettings does not populate the Django holder, so `diffsettings` will no longer list these app defaults. Construct instances after Django initialization needed by your methods. Review custom holders and proxies separately; ZeroSettings reads Django’s standard settings object.

<span id="from-django-app-settings"></span>

??? example "From django-app-settings"

    **Combine declarations, input checks and dependencies** in the settings class.

    ```python title="Before: django-app-settings"
    import appsettings


    class PollSettings(appsettings.AppSettings):
        page_size = appsettings.IntegerSetting(default=10)

        class Meta:
            setting_prefix = "polls_"


    assert PollSettings().page_size == 10
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Setting objects | Replace `page_size = appsettings.IntegerSetting(default=10)` with `PAGE_SIZE: int = 10` on `Polls`. |
    | Names and reads | Rename consumer `.page_size` reads to `.PAGE_SIZE`; move project overrides to `POLLS__PAGE_SIZE` or the `POLLS` dictionary. |
    | Validators and transforms | Translate setting validators and transforms into methods such as `PAGE_SIZE(self, value: int = 10)`. |
    | Required values | Use a setting method whose `value` parameter has no default for a required input. |

    The old explicit `check()` pipeline becomes eager construction-time input validation by default; `lazy=True` defers input checks until access. ZeroSettings stops at the first error rather than aggregating field errors. Existing instances do not refresh during Django overrides: replace signal-cleared shared instances with fresh instances inside overrides.

<span id="from-typed-app-settings"></span>

??? example "From typed-app-settings"

    **Add runtime input checks and setting methods** while retaining ordinary annotated class declarations.

    ```python title="Before: typed-app-settings"
    from typed_app_settings import typed_settings_prefix


    @typed_settings_prefix("POLLS")
    class PollSettings:
        PAGE_SIZE: int = 10


    assert PollSettings().PAGE_SIZE == 10
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Class setup | Replace the `typed_settings_prefix` decorator with a `ZeroSettings` base class. Rename the class to `Polls`, or set `__namespace__ = "POLLS"` explicitly. |
    | Project configuration | Move prefixed values such as `POLLS_PAGE_SIZE` to `POLLS__PAGE_SIZE`; an existing app dictionary can be retained when its namespace and uppercase keys match. |
    | Required values | Replace `undefined()` markers with a setting method whose `value` parameter has no default. |
    | Imported values | Replace annotation-directed imports with a setting method decorated by `@ZeroSettings.resolve`, as shown for `BACKEND` above. |

    The reviewed wheel exports `typed_settings_prefix`; its README uses a different spelling. Annotated inputs now undergo supported runtime checks, so fix values that previously relied on annotations alone. Resolution is eager by default. Review [typing limits](../usage/typing.md) when converting attributes into methods or imports; static analyzers do not infer every resolved result.

<span id="from-django-yaa-settings"></span>

??? example "From django-yaa-settings"

    **Resolve values once per instance** and make dependency reads explicit.

    The old declaration lives in `polls/app_settings.py`; the package replaces that module with a settings view.

    ```python title="Before: django-yaa-settings"
    from yaa_settings import AppSettings


    class PollSettings(AppSettings):
        prefix = "POLLS"
        PAGE_SIZE = 10
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Module replacement | Replace the old module view with a normal `polls/app_settings.py` exporting the `Polls` class above. |
    | Namespace | Remove `prefix = "POLLS"`; the `Polls` class derives that namespace automatically. |
    | Consumer reads | Replace `polls.app_settings.PAGE_SIZE` with `Polls().PAGE_SIZE` or a deliberately reused instance. |
    | Methods and properties | Translate computed properties and processing methods into uppercase setting methods; read related settings through `self`. |

    Rename project values from `POLLS_PAGE_SIZE` to `POLLS__PAGE_SIZE` or the `POLLS` dictionary. The live view previously observed overrides and recomputed methods on reads. ZeroSettings captures inputs at construction and stores successful results, including with lazy processing; create a fresh instance when values must change.

<span id="from-django-pluggableappsettings"></span>

??? example "From django-pluggableappsettings"

    **Replace shared class state with instance configuration** and constructor overrides.

    ```python title="Before: django-pluggableappsettings"
    from django_pluggableappsettings import AppSettings, IntSetting


    class PollSettings(AppSettings):
        PAGE_SIZE = IntSetting(10, settings_name="POLLS_PAGE_SIZE")


    assert PollSettings.PAGE_SIZE == 10
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Descriptors | Replace `IntSetting(10, settings_name="POLLS_PAGE_SIZE")` with `PAGE_SIZE: int = 10` on `Polls`. |
    | Consumer reads | Replace `PollSettings.PAGE_SIZE` with a `Polls` instance’s `.PAGE_SIZE`. |
    | Project names and aliases | Rename configured keys to `POLLS__PAGE_SIZE` or dictionary keys. Rename legacy aliases in projects or implement an explicit compatibility adapter. |
    | Class imports | Move class-path settings into `@ZeroSettings.resolve` methods. Add your own result check if an imported object must satisfy a particular contract. |

    `IntSetting` can cast a string input; `PAGE_SIZE: int` checks without coercion. Change configured strings to integers or write an explicit conversion method. `CalledOnceSetting` behavior can move into a setting method, but `CalledEachTimeSetting` needs a live application function if it must recompute on every read. Replace `override_appsettings` usage with constructor overrides or fresh instances inside Django overrides. The reviewed wheel uses the plural `settings_name` argument.

<span id="from-djappsettings"></span>

??? example "From djappsettings"

    **Make your app’s defaults and validation explicit** in one class.

    Previously, defaults lived in `polls/settings.py`, with `polls` listed in `INSTALLED_APPS`:

    ```python title="Before: djappsettings defaults"
    POLLS_PAGE_SIZE = 10
    ```

    Consumers read the aggregate object:

    ```python title="Before: djappsettings reads"
    from djappsettings import settings

    assert settings.POLLS_PAGE_SIZE == 10
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Default modules | Move `POLLS_PAGE_SIZE = 10` from the app settings module to `PAGE_SIZE: int = 10` on `Polls`. |
    | Consumer imports | Replace the aggregate `djappsettings.settings` import with your app’s `Polls` class. |
    | Project overrides | Move `POLLS_PAGE_SIZE` to `POLLS__PAGE_SIZE` or the `POLLS` dictionary. |
    | App registration | Keep your actual app registered when its Django features require it. ZeroSettings itself needs no helper app entry and does not discover defaults from installed app modules. |

    The aggregate object reads values from live project and app modules. Choose instance ownership deliberately after migration, because existing ZeroSettings objects retain their values. See [reviewed compatibility](project-details.md) for the limits of the legacy helper’s focused probe.

<span id="from-a-custom-drf-apisettings-instance"></span>

??? example "From a custom djangorestframework APISettings instance"

    **Use a reusable-app configuration API** for checks, imports and scheduled retirement.

    ```python title="Before: djangorestframework APISettings"
    from rest_framework.settings import APISettings

    settings = APISettings(
        {"PAGE_SIZE": 20},
        {"PAGE_SIZE": 10, "BACKEND": "builtins.list"},
        ["BACKEND"],
    )
    assert settings.PAGE_SIZE == 20
    assert settings.BACKEND is list
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Default and user dictionaries | Move defaults to `Polls` declarations. Pass explicit values as constructor keywords, for example `Polls(PAGE_SIZE=20)`, or read the app’s Django dictionary. |
    | Import lists | Replace `IMPORT_STRINGS` entries with `@ZeroSettings.resolve` methods such as `BACKEND` above. |
    | Reload calls | Replace custom `.reload()` usage with fresh instances, including any application-owned factory-cache reset. |
    | Retired settings | Use `@ZeroSettings.deprecated` with a migration message and, where needed, application version boundaries. |

    Keep DRF’s built-in `api_settings` for `REST_FRAMEWORK`; this guide covers custom instances borrowed from its internal helper. The DRF global instance tracks its own namespace changes, while custom instances have no automatic signal connection. ZeroSettings eagerly resolves by default; `lazy=True` defers processing but still captures inputs immediately.

<span id="from-pydantic"></span>

??? example "From Pydantic with a Django adapter"

    **Move Django sourcing and app-setting lifecycle into ZeroSettings** when those are the main needs of your configuration layer.

    ```python title="Before: Pydantic adapter"
    from django.conf import settings
    from pydantic import BaseModel


    class PollSettings(BaseModel):
        page_size: int = 10


    config = PollSettings(page_size=getattr(settings, "POLLS_PAGE_SIZE", 10))
    assert config.page_size == 10
    ```

    | Change | In ZeroSettings |
    | --- | --- |
    | Model declarations | Move simple field defaults to `Polls` and uppercase the setting names; replace `.page_size` consumer reads with `.PAGE_SIZE`. |
    | Django adapter | Replace manual `getattr` gathering with the `POLLS` dictionary or `POLLS__SETTING` names. |
    | Validators | Translate relevant field checks and model relationships into setting methods and dependency reads through `self`. |
    | Coercion and schemas | Audit inputs that relied on coercion, aliases, nested models, aggregated errors, JSON Schema or serialization; these APIs do not transfer automatically. |

    ZeroSettings checks supported input types without automatic coercion and does not validate method return types. Keep a Pydantic model inside your app’s processing when its schema or serialization capabilities are still required. A Django override alone does not update an existing Pydantic model or ZeroSettings instance; construct the object inside the override.

## Update tests and instance ownership

Construct fresh instances inside overrides. The instance created before the
override keeps its values:

```python title="Test migrated settings"
from django.test import override_settings
from polls.app_settings import Polls

config = Polls()
with override_settings(POLLS__PAGE_SIZE=25):
    assert Polls().PAGE_SIZE == 25
    assert config.PAGE_SIZE == 20
```

If you cache an app-owned factory, clear that cache before reading overridden
values and after restoration. See [testing](../usage/testing.md) and
[instance reuse](../usage/resolution.md#reuse-an-instance).

<span id="build-on-your-new-settings-class"></span>

## Plan the configuration change

Renaming project settings is a public configuration change for your app’s users.
Document the new names and decide how long old names should be accepted before
removing the old helper. ZeroSettings deprecation messages guide users through
declared app-setting retirement; they do not automatically alias old prefixes or
copy legacy values into replacement settings.

Once your class is in place, add [validation and dependencies](../usage/validation.md),
[configurable backend imports](../usage/imports.md) and
[versioned setting retirement](../usage/deprecation.md#schedule-deprecation-by-version).
See [typing limits](../usage/typing.md) before relying on annotations for resolved
methods or imported objects.

[Try the quickstart](../usage/quickstart.md){ .md-button .md-button--primary }
