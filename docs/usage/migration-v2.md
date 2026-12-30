---
title: Migrate django-zero-settings from v1 to v2
description: Replace the v1 dictionary constructor, import lists and cache controls with v2 settings classes and explicit instance lifetimes.
icon: lucide/arrow-right-left
---

# Migrate from v1 to v2

Version 2.0.0 replaces the dictionary constructor. There is no v1 compatibility
layer. Check your installed version with `python -m pip show django-zero-settings`.
The [v1.1.0 source](https://github.com/aasmpro/django-zero-settings/tree/v1.1.0)
is the reference for the old API; all other usage guides on this site describe v2.

## Replace the constructor

**v1.1.0 only**, after Django settings are configured:

```python
from zero_settings import ZeroSettings

settings = ZeroSettings(
    key="POLLS",
    defaults={"PAGE_SIZE": 10, "BACKEND": "builtins.list"},
    import_strings=["BACKEND"],
)
assert settings.PAGE_SIZE == 10
assert settings.BACKEND is list
```

**v2.0.0**, with the same unconfigured namespace:

```python
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    PAGE_SIZE: int = 10

    @ZeroSettings.resolve
    def BACKEND(self, value: str = "builtins.list"):
        return value


settings = Polls()
assert settings.PAGE_SIZE == 10
assert settings.BACKEND is list
```

Existing `POLLS` dictionaries remain usable. V2 additionally supports
`POLLS__PAGE_SIZE` with higher priority than the dictionary. Audit prefixed
project settings before upgrading so an old unrelated name cannot win silently.

| v1 option or pattern | v2 replacement |
| --- | --- |
| `key` | Class-derived namespace or explicit `__namespace__`. |
| `defaults` | Uppercase attributes or methods with a `value` default. |
| `user_settings` | Constructor keyword overrides, e.g. `Polls(PAGE_SIZE=20)`. |
| `import_strings` | Decorate the corresponding methods with `resolve`. |
| `removed_settings` | Methods decorated with `deprecated(message, fail=True)`. |
| `strict_defaults` | `strict`; this also enables annotated input checks. |
| `use_cache`, cache clearing | Choose when to construct a new instance; optionally cache a factory. |
| `pre_check_*` | No independent switches. Eager by default; `lazy=True` defers resolution. |
| `settings_doc` | Put migration guidance in deprecation messages and app documentation. |

## Review behavior before upgrading

V2 eagerly resolves every active declaration by default. `lazy=True` captures
configuration immediately but delays methods, type checks and imports until
access. Existing instances never refresh themselves. Mutable inputs remain
shallow references. See [resolution](resolution.md) and [testing](testing.md).

Strict mode checks supported annotations before running methods; it does not
coerce strings or validate return annotations. Unknown configured names fail
construction. Add annotations deliberately and use explicit transformations
where needed. Omit a method's `value` default for a required setting.

Update exception assertions: configuration errors now use Django's
`ImproperlyConfigured`; getter exceptions retain their own types. Deprecation
warnings and retirement checks run at construction even in lazy/non-strict mode.
See the [error timing table](errors.md#error-timing) and [changelog](../contributing/changelog.md).
