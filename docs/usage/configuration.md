---
title: Configure reusable Django app settings
icon: lucide/settings
description: Declare class settings, select namespaces, and combine dictionary, prefixed, and constructor configuration.
---

# Configuration

Subclass `ZeroSettings` and declare settings using public uppercase names:

```python
from typing import Union
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    PAGE_SIZE: int = 10

    def QUERY_LIMIT(self, value: Union[int, str] = 50):
        """Maximum number of questions."""
        return int(value)
```

`Polls().PAGE_SIZE` returns the configured value or `10`. `Polls().QUERY_LIMIT` returns the method's result. In strict mode, class annotations and method input annotations are checked first; see [Typing](typing.md). Lowercase methods are helpers. To use a Python function as a default value, supply it as a setting method's parameter default; an uppercase function declaration is always a setting method.

## Namespaces

The class name becomes `UPPER_SNAKE_CASE`, keeping acronyms together:

| Class | Namespace |
| --- | --- |
| `Polls` | `POLLS` |
| `PollAppSettings` | `POLL_APP_SETTINGS` |
| `HTTPSettings` | `HTTP_SETTINGS` |

Choose a namespace explicitly:

```python
class PollAppSettings(ZeroSettings):
    __namespace__ = "POLLS"
    PAGE_SIZE = 10
```

Namespaces and setting names must be public uppercase Python identifiers without `__`. The separator identifies the namespace; it does not create nested dictionaries. Configuration is read from Django settings, not directly from environment variables or `.env` files.

## Configuration sources

For the `Polls` class above, the project can configure both forms:

```python
POLLS = {"PAGE_SIZE": 20, "QUERY_LIMIT": 100}
POLLS__QUERY_LIMIT = 200
```

```python
settings = Polls(PAGE_SIZE=30)
assert settings.PAGE_SIZE == 30
assert settings.QUERY_LIMIT == 200
```

Precedence, highest first:

1. Unprefixed constructor keyword overrides.
2. Prefixed Django settings such as `POLLS__QUERY_LIMIT`.
3. Keys in the Django `POLLS` dictionary.
4. Declaration defaults.

Merging is shallow and never updates Django's dictionary. Explicit `None`, `False`, `0`, and empty collections override defaults. The namespace dictionary must be a `dict` when present, including when prefixed settings are also provided.

## Check configured names

With `strict=True` (the default), construction rejects undeclared names from every configuration source. With `strict=False`, extra public uppercase names are exposed as raw values without setting methods or import resolution:

```python
settings = Polls(strict=False, EXTRA_TITLE="Recent questions")
assert settings.EXTRA_TITLE == "Recent questions"
```

Malformed names fail in both modes. `strict` and `lazy` are lowercase constructor controls; all setting overrides use unprefixed uppercase names. See [Typing](typing.md) for the annotation checks also controlled by `strict`.

## Inheritance

Settings follow Python's method resolution order. A subclass may replace a value with a method or a method with a value. Replacement discards the old default, annotation, docstring, and decorator metadata. Explicit `__namespace__` values are inherited; without one, each concrete class derives its own namespace from its own name.

See [Inheritance](inheritance.md) for examples of overriding defaults and methods, sharing namespaces, reusing helpers, and multiple inheritance.

## Mutable values

Class attributes and Python parameter defaults can be shared mutable objects. Return a fresh object from a setting method when instances need independent defaults:

```python
class Polls(ZeroSettings):
    def OPTIONS(self, value=None):
        return {} if value is None else dict(value)
```

The library does not deep-copy configuration objects. Each instance captures raw configuration at construction and stores its resolved results. Replacing Django configuration affects only newly created instances, including when `lazy=True` leaves some settings unresolved. See [Resolution and instance reuse](resolution.md).

For invalid namespaces or methods, see [declaration errors](errors.md#declaration-errors). For malformed dictionaries, invalid keys, and unknown names, see [configuration errors](errors.md#configuration-errors). Shared defaults and replaced inheritance metadata are covered under [silent pitfalls](errors.md#silent-pitfalls).
