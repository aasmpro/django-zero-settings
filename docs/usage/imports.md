---
title: Resolve dotted import paths in Django settings
icon: lucide/dot
description: Resolve configured dotted paths into Python objects once, during construction or first access.
---

# Imports

Decorate a setting method with `@ZeroSettings.resolve` to import its returned value:

```python
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    @ZeroSettings.resolve
    def BACKEND(self, value: str = "builtins.list"):
        """Callable used to collect results."""
        return value
```

```python
settings = Polls()
assert settings.BACKEND is list
assert settings.BACKEND([1, 2]) == [1, 2]
```

With `strict=True`, the configured value or parameter default is checked against the method's input annotation before the method runs. Its return value is then imported and stored. A string resolves to one object; lists and tuples resolve to lists of objects. `None` and already resolved scalar objects pass through unchanged; collections may also contain already resolved objects. The input annotation must allow the supplied form: the example accepts strings only. Use `Any` or `Union[str, type]` to accept imported classes as well.

Project settings can provide paths through either configuration form:

```python
POLLS__BACKEND = "builtins.tuple"
```

Resolution occurs once per setting during construction by default. With `lazy=True`, the method and import wait for first access; unused settings are never imported. Repeated reads return the stored object. A new instance resolves the path again, while Python normally reuses modules already present in `sys.modules`; module code is not forcibly reloaded.

A bad path raises `ImportError` during resolution (construction by default, first access in lazy mode), including the path and qualified setting name, chained from the original error. Other exceptions raised by imported module code propagate unchanged.

The decorator can be stacked with [deprecated](deprecation.md) in either order. To attach import behavior to a simple class attribute, replace it with a setting method and decorate the method.

See [import failures](errors.md#import-failures) for a lazy `ImportError` example and exception chaining, [type errors](errors.md#type-errors) for input checks before imports, and [deprecation behavior](errors.md#deprecation-behavior) for retirement checks that prevent imports from running.
