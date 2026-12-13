---
icon: lucide/list
description: Look up ZeroSettings constructor arguments, defaults, types, exceptions, and validation timing.
---

# Reference

Import `ZeroSettings` from `zero_settings`. `key` and `defaults` are required; all other constructor arguments are optional.

## Constructor

```python
ZeroSettings(
    key,
    defaults,
    user_settings=None,
    import_strings=None,
    removed_settings=None,
    settings_doc=None,
    use_cache=True,
    strict_defaults=True,
    pre_check_defaults=True,
    pre_check_imports=True,
    pre_check_removed=True,
)
```

Arguments can be passed by position or keyword. Construct the instance after Django settings are available; the default prechecks read them. See the [Quickstart](quickstart.md) for a runnable example.

## Options

| Argument | Type | Default | Feature |
| --- | --- | --- | --- |
| `key` | `str` | Required | [Configuration](configuration.md): Django configuration name. |
| `defaults` | Dictionary of names to values | Required | [Configuration](configuration.md): fallback values and supported names. |
| `user_settings` | Dictionary or `None` | `None` | [Configuration](configuration.md): explicit overrides. |
| `import_strings` | List or tuple of names, or `None` | `None` | [Imports](imports.md): names whose values are imported. |
| `removed_settings` | Dictionary of names to messages, or `None` | `None` | [Deprecation](removed-settings.md): retired names; messages are strings or `None`. |
| `settings_doc` | `str` or `None` | `None` | [Deprecation](removed-settings.md): URL for default removal errors. |
| `use_cache` | `bool` | `True` | [Caching](caching.md): cache dictionaries and values. |
| `strict_defaults` | `bool` | `True` | [Validation](validation.md): restrict setting names to defaults. |
| `pre_check_defaults` | `bool` | `True` | [Validation](validation.md): check configured names during construction. |
| `pre_check_imports` | `bool` | `True` | [Imports](imports.md): resolve imports during construction. |
| `pre_check_removed` | `bool` | `True` | [Deprecation](removed-settings.md): check retired names during construction. |

Setting names are strings. Values in `defaults` and `user_settings` can have any type; strict validation checks names, not value types. Explicit `user_settings` values take precedence over Django settings, which take precedence over defaults. The merge is shallow and updates an existing Django settings dictionary in place.

??? note "Exact Python type annotations"

    The implementation uses Python 3.8-compatible types from `typing`:

    ```python
    from typing import Any, Dict, List, Optional, Tuple, Union

    def __init__(
        self,
        key: str,
        defaults: Dict[str, Any],
        user_settings: Optional[Dict[str, Any]] = None,
        import_strings: Optional[Union[List[str], Tuple[str, ...]]] = None,
        removed_settings: Optional[Union[Dict[str, str], Dict[str, Optional[str]]]] = None,
        settings_doc: Optional[str] = None,
        use_cache: bool = True,
        strict_defaults: bool = True,
        pre_check_defaults: bool = True,
        pre_check_imports: bool = True,
        pre_check_removed: bool = True,
    ) -> None:
        ...
    ```

## Exceptions and validation timing

| Condition | Exception | During construction | On attribute access |
| --- | --- | --- | --- |
| A constructor argument fails a type check | `ValueError` | When that argument is checked | Not applicable |
| A configured name is absent from `defaults` | `AttributeError` | If both `strict_defaults` and `pre_check_defaults` are `True` | If `strict_defaults=True` and that name is accessed |
| A name is missing from both overrides and defaults | `AttributeError` | If selected in `import_strings` with `pre_check_imports=True` | When that name is accessed |
| A name appears in `removed_settings` | `RuntimeError` | If `pre_check_removed=True` and the name is present in overrides or defaults | When that name is accessed, even if absent from configuration |
| A selected dotted path cannot be imported | `ImportError` | If `pre_check_imports=True` | When that import setting is resolved |

Constructor prechecks run in this order: imports, removed settings, then strict names. The first failure stops construction. Disabling one precheck leaves the others active; for example, a retired name can still fail strict validation when `pre_check_removed=False`. See [Deprecation](removed-settings.md#behavior) for deferring both checks.

On an uncached attribute read, checks run in this order: removed name, strict name, value lookup, then import resolution. With `use_cache=True`, later reads return the cached attribute without repeating those checks. See [Caching](caching.md) for clearing both cache layers.

Runtime type checks are not exhaustive. For `user_settings`, `import_strings`, `removed_settings`, and `settings_doc`, falsy values are normalized to empty values before their type checks; even `0` is accepted there. Use the documented types. Element types inside collections are not fully validated by the constructor and can fail later during lookup or import resolution.

See [Troubleshooting](troubleshooting.md) for Django setup errors, invalid override dictionaries, import failures, and stale values.
