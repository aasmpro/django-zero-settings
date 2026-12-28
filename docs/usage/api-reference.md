---
icon: lucide/list
description: Look up constructor controls, setting declarations, decorators, and configuration precedence.
---

# API reference

Import `ZeroSettings` from `zero_settings` and subclass it. Version 2.0.0 replaces the v1 constructor and provides no compatibility layer.

## Constructor

```python
def __init__(self, *, strict: bool = True, lazy: bool = False, **overrides: Any) -> None:
    ...
```

`strict` and `lazy` are keyword-only booleans. `lazy=False` resolves every active declaration during construction; `lazy=True` resolves each setting on its first access. All remaining keyword arguments are unprefixed uppercase setting overrides. They have highest precedence. With `strict=True`, reject undeclared names and validate annotated setting inputs. With `strict=False`, skip annotation checks and expose extra names as raw values; setting methods still run. `STRICT` and `LAZY` can themselves be settings because uppercase names are distinct from the lowercase controls.

## Declarations

| Declaration | Behavior |
| --- | --- |
| `PAGE_SIZE = 10` | Default value; configured values pass through unchanged. |
| `def QUERY_LIMIT(self, value=5)` | Optional setting; stores the method's result. |
| `def API_TOKEN(self, value)` | Required configured setting. |
| `def helper(...)` | Ordinary helper, not a setting. |
| `__namespace__ = "POLLS"` | Explicit inherited namespace. |
| `__version__ = "2.4.0"` or a read-only property | App version metadata, captured once during construction. |

Without an explicit namespace, derive `UPPER_SNAKE_CASE` from the concrete class name, preserving acronym groups. Namespace and setting names are public uppercase Python identifiers without `__`. Methods must be regular synchronous instance methods with exactly `self` and positional `value`, optionally defaulted. Declaring classes does not read Django settings. Inheritance follows Python's MRO; replacing a declaration replaces all its metadata, including annotations.

See [Inheritance](inheritance.md) for subclass examples, namespace selection, and shared transformation helpers.

## Decorators

```python
@ZeroSettings.resolve
@ZeroSettings.deprecated("Use BACKEND instead.", fail=False)
def OLD_BACKEND(self, value="builtins.list"):
    return value
```

`resolve` imports the method's result. Strings become objects, lists/tuples become lists of resolved objects, and non-string scalar values pass through. Both decorator orders are supported.

The decorator signature is:

```python
def deprecated(
    message: str,
    *,
    fail: bool = False,
    since: Optional[str] = None,
    removed_in: Optional[str] = None,
):
    ...
```

A nonempty message is required. Without boundaries, explicitly configured names warn once with `FutureWarning`, or raise `ImproperlyConfigured` with `fail=True`. `since` starts warnings at that version; `removed_in` rejects configuration at that version and later. Omitted `since` means immediate deprecation; omitted `removed_in` means no scheduled removal. When both are present, removal must follow deprecation. `fail=True` retires immediately regardless of version, and cannot be combined with `removed_in`.

Versioned declarations require `__version__` as a strict SemVer string or read-only property. Version validation and deprecation checks run during construction in every mode. Unconfigured settings never warn; retired declarations expose no value. See [Deprecation](deprecation.md) for version providers, inheritance, phase tables, and messages.

## Sources and lifecycle

Precedence is keyword overrides → `NAMESPACE__SETTING` → the `NAMESPACE` dictionary → declaration default. No source dictionaries are modified and merging is shallow. Explicit falsy values count as supplied. Environment variables are not read directly. `strict=False` skips annotation checks and exposes extra configured names as raw values; malformed names still fail.

See [Configuration](configuration.md#configuration-sources) for source examples and [Resolution and instance reuse](resolution.md) for snapshots, dependencies, retries, locking, and cached factories. [Typing](typing.md) defines supported input annotations and the limits of static attribute typing.

## Exceptions

See [Errors & warnings](errors.md) for diagnostic messages, fixes, [error timing](errors.md#error-timing), and [strict/lazy combinations](errors.md#mode-combinations).
