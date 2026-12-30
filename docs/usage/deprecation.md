---
title: Deprecate Django app settings by version
icon: lucide/git-branch
description: Warn about deprecated configuration or reject retired settings with an explicit migration message.
---

# Deprecation

Provide a required message to explain the replacement:

```python
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    QUERY_LIMIT = 5

    @ZeroSettings.deprecated("Use QUERY_LIMIT instead.")
    def QUESTION_LIMIT(self, value=5):
        return value
```

If `QUESTION_LIMIT` is explicitly supplied through any configuration source, construction emits one `FutureWarning` containing `POLLS__QUESTION_LIMIT` and the message. The method still resolves normally and its result is stored. With `lazy=True`, the warning is emitted during construction, while method execution waits until first access. The decorator does not transfer the value to `QUERY_LIMIT` automatically.

An unconfigured deprecated setting resolves its default without warning. Attribute reads never emit additional warnings. The method docstring documents the setting; migration guidance comes from the decorator's message.

## Reject a retired setting

```python
class Polls(ZeroSettings):
    QUERY_LIMIT = 5

    @ZeroSettings.deprecated("OLD_LIMIT was removed. Use QUERY_LIMIT instead.", fail=True)
    def OLD_LIMIT(self, value=None):
        return value
```

Explicit configuration raises `ImproperlyConfigured` during construction, even with `strict=False` or `lazy=True`. The method is never run. Without explicit configuration, construction succeeds and no value is exposed. Accessing `settings.OLD_LIMIT` raises `AttributeError` with migration guidance.

`message` must be a nonempty string and `fail` must be a boolean. `fail=False` is the default. Stack `deprecated` and `resolve` in either order; failure is checked before running methods or imports.

## Schedule deprecation by version

Declare the reusable app's current version and the setting's deprecation boundaries:

```python
class Polls(ZeroSettings):
    __version__ = "2.4.0"
    QUERY_LIMIT: int = 50

    @ZeroSettings.deprecated(
        "Use QUERY_LIMIT instead.",
        since="2.3.0",
        removed_in="3.0.0",
    )
    def OLD_QUERY_LIMIT(self, value: int = 50):
        return value
```

For an explicitly configured `OLD_QUERY_LIMIT`:

| Current `__version__` | Construction behavior |
| --- | --- |
| Before `2.3.0` | No warning; the setting works normally. |
| At or after `2.3.0`, before `3.0.0` | Emit `FutureWarning`; the setting remains available. |
| At or after `3.0.0` | Raise `ImproperlyConfigured`; the setting method and imports never run. |

During the warning period, the message is:

```text
POLLS__OLD_QUERY_LIMIT is deprecated since 2.3.0 and will be removed in 3.0.0. Use QUERY_LIMIT instead.
```

At removal:

```text
POLLS__OLD_QUERY_LIMIT was removed in 3.0.0. Use QUERY_LIMIT instead.
```

An unconfigured setting never warns. Before removal it resolves its default normally; after removal it is omitted and attribute access raises `AttributeError` with the removal message.

`since` without `removed_in` starts an indefinite warning period. `removed_in` without `since` warns immediately until the removal boundary. Supplying neither retains the unversioned behavior above. `removed_in` must be later than `since` when both are supplied.

`fail=True` means immediate retirement, independently of the current version. It cannot be combined with `removed_in`; that combination raises `ValueError`. It may include `since` as historical metadata, but immediate failure still takes precedence, even before that boundary.

## Declare the current version

`__version__` accepts a string or a read-only property. A property can obtain the version from the app's package or a module constant:

```python
APP_VERSION = "2.4.0"


class Polls(ZeroSettings):
    @property
    def __version__(self) -> str:
        return APP_VERSION
```

Construction resolves the property once and stores its result. Later `instance.__version__` reads return the captured string, including with `lazy=True`. Property exceptions propagate unchanged. The getter must be a synchronous regular function with only `self`, and must not read setting attributes or its own `self.__version__`. Coroutine, generator, and async generator getters are rejected at class definition, as are setters, deleters, plain methods, static methods, and class methods.

Versions belong to the reusable app, independently of Django and the Django Zero Settings package. Declarations follow Python's MRO. A subclass can override its version; inherited settings use the concrete class's captured version. Different instances can have different property-backed versions without affecting each other.

A current version is required whenever any declaration supplies `since` or `removed_in`, even if that setting is unconfigured. Unversioned classes may omit it. A declared version is always validated, even when no deprecation uses it.

## Semantic Versioning

All versions use strict [Semantic Versioning 2.0.0](https://semver.org/) strings:

```text
2.4.0
3.0.0-rc.1
2.4.0+build.7
```

Short versions (`2.4`), a leading `v`, whitespace, numeric leading zeros, and PEP 440 prerelease spellings such as `3.0.0rc1` are rejected. Numeric components compare numerically, so `2.10.0` follows `2.9.0`. Prereleases precede the corresponding final release; `3.0.0-rc.1` therefore remains before a `removed_in="3.0.0"` boundary. Use an explicit prerelease boundary to retire a setting earlier. Build metadata does not change precedence, so boundaries differing only in build metadata are equal.

## Strict and lazy modes

Current-version validation and deprecation decisions always happen during construction, before setting methods and imports. Neither `strict=False` nor `lazy=True` bypasses version errors, deprecation warnings, or retirement errors. Available settings retain their normal strict/lazy behavior: type checks and methods run eagerly by default, or on first access with lazy mode.

| Invalid declaration or value | Exception and timing |
| --- | --- |
| Unsupported `__version__` declaration shape | `TypeError` during class definition. |
| Non-string decorator boundary | `TypeError` when the decorator is created. |
| Malformed boundary, reversed/equal boundaries, or `fail=True` with `removed_in` | `ValueError` when the decorator is created. |
| Missing required current version, malformed current version, or non-string property result | `ImproperlyConfigured` during construction. |
| Version property reads a setting or recursively reads itself | `ImproperlyConfigured` during construction. |

When a retired setting is referenced by another setting method, its attribute read raises `AttributeError` and that exception propagates normally.

See [deprecation behavior](errors.md#deprecation-behavior) for every configured/unconfigured phase, including `fail=True`, and [warning filters](errors.md#warning-filters) for capturing warnings or treating them as errors. [Decorator errors](errors.md#decorator-errors) and [version errors](errors.md#version-errors) include invalid-option examples and fixes.
