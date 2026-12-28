---
icon: lucide/database
description: Resolve settings eagerly or lazily from a configuration snapshot and optionally reuse instances with a cached factory.
---

# Resolution and instance reuse

Each new instance captures current Django configuration. By default, construction runs all active setting methods, checks input annotations, resolves decorated imports, and stores the final values. Repeated attribute reads do none of that work again. Existing instances retain their prepared values when Django settings change.

There are no cache flags, cache decorators, or cache-clearing methods in `ZeroSettings`.

## Resolve lazily

Pass `lazy=True` to defer each setting's input checks, method execution, and imports until first access:

```python
from polls.app_settings import Polls

settings = Polls(lazy=True)
settings.QUERY_LIMIT  # Resolve and store this setting and any dependencies.
settings.QUERY_LIMIT  # Return the stored value directly.
```

Unknown names, malformed configuration, version metadata, and configured deprecations are still checked during construction. Missing required values and resolution errors are deferred until the setting is read. An unused setting's method and imports never run.

Only successful results are stored. A failed access can be retried; successfully resolved dependencies are retained. First resolutions are serialized per instance with a reentrant lock, allowing dependency reads and preventing duplicate concurrent execution. Once a setting resolves, reads use its instance attribute directly. Pending resolution state is released when all active settings have resolved. Getters should not wait for another thread to resolve settings on the same instance while they hold the resolution lock.

## Configuration snapshots

Lazy mode captures raw inputs at construction, not at first access:

```python
from django.test import override_settings

with override_settings(POLLS__QUERY_LIMIT=2):
    pending = Polls(lazy=True)

assert pending.QUERY_LIMIT == 2
```

A later Django override does not change values captured by an existing instance. The snapshot is shallow: source dictionaries are copied, but mutable values inside them remain referenced. This matches the handling of mutable values in [Configuration](configuration.md#mutable-values).

Version properties also execute once during construction, even in lazy mode; their captured strings determine deprecation phases. They must not depend on settings values. Django settings must be configured before constructing even a lazy instance. Lazy mode defers setting methods and imports, not Django's own configuration loading. By default `lazy=False` catches resolution failures immediately.

## Reuse an instance

Applications that want to share one instance can cache a factory:

```python
from functools import lru_cache
from polls.app_settings import Polls


@lru_cache(maxsize=1)
def get_settings():
    """Reuse a fully resolved Polls instance."""
    return Polls()
```

Call `get_settings()` wherever the instance is needed. The factory owns its lifetime. `get_settings.cache_clear()` makes the next factory call construct a fresh instance; references to earlier instances still point to those earlier values.

Django ordinarily holds settings in memory. Creating an instance does not reload the project's settings module or reread `.env` files unless application code explicitly does so. Import resolution normally reuses Python's loaded modules.

Use a new instance inside each Django test override, or clear a cached factory before its next call and after the override. See [Testing](testing.md).

See [error timing](errors.md#error-timing) and [mode combinations](errors.md#mode-combinations) for eager/lazy failures and retry behavior. [Dependency cycles](errors.md#dependency-cycles) covers recursive reads and thread waits; [silent pitfalls](errors.md#silent-pitfalls) covers stale instances and shallow snapshots.
