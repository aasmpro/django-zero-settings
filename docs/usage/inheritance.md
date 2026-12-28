---
icon: lucide/layers
description: Extend settings classes, override declarations, and choose how subclasses share configuration namespaces.
---

# Inheritance

Subclass an existing settings class to reuse its declarations and change selected defaults. Inherited methods run against the child instance, so they read the child's settings.

These examples assume Django settings are configured and no project overrides exist for the example namespaces.

```python
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    __namespace__ = "POLLS"
    PAGE_SIZE: int = 10

    def QUERY_LIMIT(self, value: int = 2):
        return self.PAGE_SIZE * value


class LargePolls(Polls):
    PAGE_SIZE: int = 50


assert Polls().QUERY_LIMIT == 20
assert LargePolls().QUERY_LIMIT == 100
assert LargePolls(PAGE_SIZE=30).QUERY_LIMIT == 60
assert LargePolls(lazy=True).QUERY_LIMIT == 100
```

Child declarations leave the parent unchanged. Each instance captures its own configuration; existing instances keep their resolved values. Mutable defaults follow Python's normal sharing rules; see [mutable values](configuration.md#mutable-values).

## Choose the namespace

An explicit `__namespace__` is inherited. Both classes above read the `POLLS` dictionary and `POLLS__SETTING` Django values. Configuration still takes precedence over declaration defaults:

```python
from django.test import override_settings

with override_settings(POLLS__PAGE_SIZE=12):
    assert Polls().PAGE_SIZE == 12
    assert LargePolls().PAGE_SIZE == 12
    assert LargePolls(PAGE_SIZE=30).PAGE_SIZE == 30
```

Set `__namespace__ = "LARGE_POLLS"` on `LargePolls` if it should read a separate configuration namespace.

Without an explicit namespace anywhere in the inheritance chain, each concrete class derives its own namespace:

```python
class Defaults(ZeroSettings):
    PAGE_SIZE = 10


class CustomDefaults(Defaults):
    pass


assert Defaults.__namespace__ == "DEFAULTS"
assert CustomDefaults.__namespace__ == "CUSTOM_DEFAULTS"
```

`CustomDefaults` reads `CUSTOM_DEFAULTS` configuration; it does not fall back to `DEFAULTS` configuration. See [configuration sources](configuration.md#configuration-sources) for precedence.

## Replace a declaration

A child can replace a value with a method or a method with a value:

```python
class CappedPolls(Polls):
    def QUERY_LIMIT(self, value: int = 4):
        return min(self.PAGE_SIZE * value, 30)


class FixedPolls(Polls):
    QUERY_LIMIT = 25


assert CappedPolls().QUERY_LIMIT == 30
assert FixedPolls().QUERY_LIMIT == 25
```

Replacement discards the parent's default, annotation, docstring, and decorator metadata for that setting. Repeat annotations and `@ZeroSettings.resolve` or `@ZeroSettings.deprecated` when the replacement needs them. An inherited declaration retains its metadata; an unannotated replacement does not inherit the parent's type check. See [type checking](typing.md).

## Reuse method logic

Put shared transformation logic in lowercase helpers. Helpers remain ordinary Python methods, so subclasses can extend them with `super()`:

```python
class NamedPolls(ZeroSettings):
    def TITLE(self, value=" Recent questions "):
        return self.normalize_title(value)

    def normalize_title(self, value):
        return value.strip()


class LoudPolls(NamedPolls):
    def normalize_title(self, value):
        return super().normalize_title(value).upper()


assert LoudPolls().TITLE == "RECENT QUESTIONS"
```

Uppercase setting methods become descriptors that resolve values. To extend a parent's transformation, use a helper as above rather than calling `super().SETTING(value)` as an ordinary method.

## Multiple inheritance and versions

Declarations follow Python's method resolution order, including diamond inheritance:

```python
class Left(Polls):
    pass


class Right(Polls):
    PAGE_SIZE: int = 30


class Combined(Left, Right):
    pass


assert Combined().PAGE_SIZE == 30
assert Left().PAGE_SIZE == 10
```

`Combined` searches `Left`, then `Right`, then `Polls`, so `Right` supplies `PAGE_SIZE`.

An inherited `__version__` can also be overridden. Inherited deprecated settings use the concrete class's captured version to decide whether to warn or retire, without changing the parent's declarations. See [version metadata](deprecation.md#declare-the-current-version).
