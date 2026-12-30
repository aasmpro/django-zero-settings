---
title: Validate Django app settings and require values
icon: lucide/check
description: Write custom value checks, require configured values, and derive settings from other settings.
---

# Validation

Use setting methods to validate application rules, transform inputs, and derive values from other settings. Methods run during construction by default, or on first access with `lazy=True`; see [Settings resolution](resolution.md) for the lifecycle.

## Validate values and require settings

```python
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    def QUERY_LIMIT(self, value: int = 5):
        """Maximum number of questions; must be positive."""
        if value < 1:
            raise ValueError("must be positive.")
        return value

    def API_TOKEN(self, value):
        """Supply the project's API token."""
        return value
```

Without a `value` default, the setting must be supplied by configuration. Explicit `None` counts as supplied; reject it in the method if inappropriate. Missing required settings raise `ImproperlyConfigured` with the qualified name and method docstring.

Getter exceptions retain their original types and tracebacks, with the setting name prefixed to the message, such as `POLLS__QUERY_LIMIT must be positive.`. Custom checks still run with `strict=False`. [Typing](typing.md) covers annotation checks that run before the method; [declaration errors](errors.md#declaration-errors) lists supported method signatures.

## Read dependencies

Methods may access other settings through attributes, regardless of declaration order:

```python
class Polls(ZeroSettings):
    def QUERY_LIMIT(self, value=None):
        return self.PAGE_SIZE * 2 if value is None else value

    PAGE_SIZE = 10
```

Dependencies resolve once and store their final values, including imported objects. Lazy reads resolve only the accessed setting and its dependencies. A cycle raises `ImproperlyConfigured` with a chain such as `POLLS__FIRST -> POLLS__SECOND -> POLLS__FIRST`.

Getters should avoid side effects. Eager construction may import modules and execute application code, so instantiate settings after any Django initialization those methods require. Lazy instances can defer that work until first access, but still require Django settings to be configured during construction. Defining the class does not resolve its configuration.

See the failure examples for [required values](errors.md#required-values), [getter exceptions](errors.md#getter-failures), and [dependency cycles](errors.md#dependency-cycles). The [mode table](errors.md#mode-combinations) distinguishes checks skipped by `strict=False` from checks deferred by `lazy=True`.
