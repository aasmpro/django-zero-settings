---
icon: lucide/triangle-alert
description: Find symptoms, diagnostic messages, error timing, and fixes for settings failures.
---

# Errors & warnings

Use this reference to identify an exception, when it occurs, and what to change. Feature guides explain how to [configure settings](configuration.md), [validate values](validation.md), [check types](typing.md), and [schedule deprecations](deprecation.md).

## Troubleshooting

| Symptom | Start here |
| --- | --- |
| A setting name is rejected | [Configuration errors](#configuration-errors) and [declaration errors](#declaration-errors) |
| A required setting is missing | [Required values](#required-values) |
| An input type is rejected | [Type errors](#type-errors) |
| An import fails during startup | [Import failures](#import-failures) |
| A test still reads the old value | [Silent pitfalls](#silent-pitfalls) and [testing cached factories](testing.md#cached-factories) |
| A version or scheduled deprecation fails | [Version errors](#version-errors), [decorator errors](#decorator-errors), and [deprecation behavior](#deprecation-behavior) |
| An expected warning is hidden | [Warning filters](#warning-filters) |
| A lazy setting fails during first use | [Error timing](#error-timing) and the section for its exception |
| A configured value is unexpectedly ignored | [Silent pitfalls](#silent-pitfalls) |
| A method is returned instead of a setting | [Attribute errors](#attribute-errors) |
| Instances share mutable values | [Mutable values](configuration.md#mutable-values) |

## Message formats

Setting-specific messages start with the qualified setting name, such as `POLLS__LIMIT`, followed by a space and the explanation. Python adds the exception type and colon when displaying a traceback:

```text
ValueError: POLLS__LIMIT must be positive.
```

In the tables below, `{N}` is the namespace (`POLLS`), `{S}` is a setting name (`LIMIT`), and `{message}` is custom text. `{name!r}`, `{value!r}`, and `{annotation!r}` mean Python's `repr()` representation. Version metadata uses attribute notation, such as `POLLS.__version__`, because it is not a configurable setting.

Examples run in `python manage.py shell` with Django configured and no project-level `POLLS` overrides. Run this setup first; the assertions verify failures without stopping the shell:

```python
import warnings
from unittest import TestCase

from django.core.exceptions import ImproperlyConfigured
from django.test import override_settings
from zero_settings import ZeroSettings

check = TestCase()
```

## Error timing

| Check | `lazy=False` (default) | `lazy=True` | Effect of `strict=False` |
| --- | --- | --- | --- |
| Namespace, declaration shape, setting method signature | Class definition | Class definition | None |
| Decorator arguments and version boundaries | Decorator creation/application | Decorator creation/application | None |
| Constructor controls and configuration dictionary/name format | Construction | Construction | None |
| Unknown configured names | Construction | Construction | Accepted as raw values |
| Current version and version-property dependencies | Construction | Construction | None |
| Deprecation warnings and configured retirement | Construction | Construction | None |
| Missing required values | Construction | First access, including dependency reads | None |
| Input annotations and type mismatches | Construction | First access, including dependency reads | Checks skipped |
| Setting methods, imports, and dependency cycles | Construction | First access, including dependency reads | None |
| Unknown or retired attribute | Attribute access | Attribute access | None |

Defining a class does not read Django settings. Constructing even a lazy instance requires configured Django settings. Django can raise its own `ImproperlyConfigured` before the library captures configuration; create instances after Django setup or inside a configured management command.

For retry behavior and captured inputs, see [Settings resolution](resolution.md#resolve-lazily).

## Mode combinations

| `strict` | `lazy` | Unknown names | Annotated inputs | Methods/imports |
| --- | --- | --- | --- | --- |
| `True` | `False` | Reject at construction | Check at construction | Run at construction |
| `True` | `True` | Reject at construction | Check on access | Run on access |
| `False` | `False` | Expose raw values | Skip checks | Run declared settings at construction |
| `False` | `True` | Expose raw values immediately | Skip checks | Run declared settings on access |

All four combinations still reject malformed configuration, missing required values, invalid versions, and configured retired settings. `strict=False` does not suppress exceptions raised by setting methods or imported code. Undeclared extra values never run setting methods or import resolution. Supply the correct name/type rather than disabling strict checks to silence an accidental configuration error.

## Constructor arguments

| Invalid input | Exception/message | Fix |
| --- | --- | --- |
| `strict=1`, `strict="false"`, or `strict=None` | `TypeError: strict must be boolean` | Use `True` or `False`. |
| `lazy=1`, `lazy="true"`, or `lazy=None` | `TypeError: lazy must be boolean` | Use `True` or `False`. |
| Positional arguments, including the v1 constructor form | Python `TypeError` | Use keyword-only controls and uppercase overrides. |
| Lowercase override such as `page_size=10` | `ImproperlyConfigured: {N} invalid setting name {name!r}` | Use `PAGE_SIZE=10`. |
| A prefixed override such as `POLLS__PAGE_SIZE=10` | Same invalid-name error | Constructor keys are unprefixed: `PAGE_SIZE=10`. |

`STRICT` and `LAZY` are uppercase setting names, distinct from constructor controls. They must be declared when strict mode is enabled. See the [constructor reference](api-reference.md#constructor).

## Declaration errors

These errors occur while the class body or decorators are evaluated, before any instance exists.

| Situation | Exception/message | Fix |
| --- | --- | --- |
| Empty, lowercase, non-string, private, or double-underscore namespace | `ValueError: __namespace__ must be a nonempty uppercase identifier without '__'.` | Use a namespace such as `POLLS`. |
| Uppercase declaration with an embedded `__` or invalid identifier | `ValueError: {N}__{S} is an invalid setting name.` | Use a public uppercase identifier without `__`. |
| Uppercase property, static method, or class method | `TypeError: {N}__{S} must be a value or a regular instance method.` | Declare a value or synchronous non-generator instance method. |
| Wrong method signature, a default for `self`, coroutine, generator, or async generator method | `TypeError: {N}__{S} must have signature (self, value) or (self, value=default).` | Use a synchronous non-generator method with the required signature; positional-only parameters are accepted. |
| Decorated method with a lowercase/private name | `TypeError: {N}__{name} must have a public uppercase name.` | Use a public uppercase setting name. |
| `resolve` applied to a non-function | `TypeError: resolve must decorate a regular setting method` | Decorate a regular setting method. |
| `deprecated` applied to a non-function | `TypeError: deprecated must decorate a regular setting method` | Decorate a regular setting method. |

Lowercase undecorated methods are helpers. Annotation-only names such as `API_TOKEN: str` do not declare settings. Use a method without a default for a required value. See [Configuration](configuration.md) and [Validation](validation.md).

## Configuration errors

All configuration sources are merged before names are validated. These checks happen during construction, even with `lazy=True`.

| Situation | Exception/message | Fix |
| --- | --- | --- |
| Namespace value is present but is not a `dict`, including `None` | `ImproperlyConfigured: {N} must be a dictionary.` | Supply a dictionary or omit it. Prefixed/constructor values do not bypass this check. |
| Non-string, lowercase, private, malformed, or double-underscore key | `ImproperlyConfigured: {N} invalid setting name {name!r}` | Correct the key in the dictionary, prefixed settings, or constructor. This also fails with `strict=False`. |
| Valid but undeclared key in any source, with `strict=True` | `ImproperlyConfigured: {N}__{S} is unknown` | Correct the spelling or declare the setting. |

```python
class Polls(ZeroSettings):
    PAGE_SIZE = 10


with override_settings(POLLS=None):
    with check.assertRaisesRegex(ImproperlyConfigured, "must be a dictionary"):
        Polls(strict=False, lazy=True, PAGE_SIZE=20)
```

Invalid keys use the namespace as context because the key may not be a valid setting name. A valid but unexpected value may be winning from a higher-priority source; see [configuration sources](configuration.md#configuration-sources).

## Required values

Omitting a required method input raises `ImproperlyConfigured` with `{N}__{S} is required.` followed by the method docstring, if present. Supply the value through Django settings or constructor keywords.

```python
class Polls(ZeroSettings):
    def API_TOKEN(self, value):
        """Supply the API token."""
        return value


pending = Polls(strict=False, lazy=True)
with check.assertRaisesRegex(ImproperlyConfigured, "POLLS__API_TOKEN is required"):
    pending.API_TOKEN

assert Polls(API_TOKEN=None).API_TOKEN is None
```

Explicit `None` counts as supplied; reject it in the method or use an annotation that excludes it when invalid. With lazy mode, an unread required setting does not fail. See [required settings](validation.md#validate-values-and-require-settings).

## Type errors

Strict input checks raise `ImproperlyConfigured` before methods and imports. See [Typing](typing.md) for supported annotations, input/default selection, and conversion rules.

| Message | Fix |
| --- | --- |
| `{N}__{S} expected {expected_type}, received {actual_type}.` | Supply the declared type or accept and convert alternatives in a method. Use an optional annotation if `None` is allowed. |
| `{N}__{S} has unsupported type annotation {annotation!r}.` | Use a [supported annotation](typing.md#supported-annotations) or validate explicitly in the method. Every union/container branch must be supported. |
| `{N}__{S} could not resolve type annotation.` | Correct the annotation and make forward references resolvable in the declaring module/class scope. The parsing failure is chained as the cause. |

Container mismatches identify positions without displaying configured values or dictionary keys:

| Position | Example message |
| --- | --- |
| Sequence or set member | `POLLS__IDS[1] expected int, received str.` |
| Dictionary key | `POLLS__OPTIONS.keys[0] expected str, received int.` |
| Nested dictionary value | `POLLS__OPTIONS.values[0][1] expected int, received str.` |

`strict=False` skips annotation evaluation and validation, including unsupported annotations, but setting methods and imports still run.

## Getter failures

Exceptions raised by setting methods retain their original type and traceback, with the failing setting name prefixed: `{N}__{S} {message}`. Errors from dependencies keep the failing dependency's name without adding the calling setting's name, including dependencies on other settings instances.

The original exception object is preserved. Each resolution attempt builds its prefix from the original arguments, so retries do not accumulate prefixes. If another setting raises the same exception object in a later attempt, its message identifies that setting. Custom exceptions can define their own string formatting; the prefix is applied through the exception's arguments.

```python
class Polls(ZeroSettings):
    def PAGE_SIZE(self, value=10):
        if value < 1:
            raise ValueError("must be positive.")
        return value


pending = Polls(strict=False, lazy=True, PAGE_SIZE=0)
with check.assertRaisesRegex(ValueError, "POLLS__PAGE_SIZE must be positive"):
    pending.PAGE_SIZE
```

Fix the configured value or failing application code. Avoid side effects in getters because failed resolutions can run again. See [value validation](validation.md).

## Dependency cycles

Direct recursion and cycles through other settings raise `ImproperlyConfigured` with `{N}__{S} has a circular settings dependency ({dependency_chain}).`.

```python
class Polls(ZeroSettings):
    def FIRST(self, value=None):
        return self.SECOND

    def SECOND(self, value=None):
        return self.FIRST


pending = Polls(lazy=True)
with check.assertRaisesRegex(
    ImproperlyConfigured, "POLLS__FIRST -> POLLS__SECOND -> POLLS__FIRST"
):
    pending.FIRST
```

Remove the circular read or introduce an independent base setting. A getter reading an unknown or retired attribute instead raises `AttributeError`. See [dependencies](validation.md#read-dependencies).

!!! warning "Thread dependencies"
    First resolutions are serialized per instance. A getter must not wait for another thread that needs to resolve a setting on that same instance; that can deadlock rather than produce a cycle exception.

## Import failures

An invalid dotted path, missing module, or missing target attribute raises `ImportError` with `{N}__{S} could not resolve '{import_path}' ({original_error}).`, chained from the original import failure. A failure in a list/tuple item fails the setting's resolution.

```python
class Polls(ZeroSettings):
    @ZeroSettings.resolve
    def BACKEND(self, value="builtins.missing_backend"):
        return value


pending = Polls(strict=False, lazy=True)
with check.assertRaisesRegex(ImportError, "POLLS__BACKEND") as failure:
    pending.BACKEND

assert isinstance(failure.exception.__cause__, ImportError)
```

Correct the path and install its dependency. Other exceptions raised by module code propagate unchanged, including Django initialization failures. If an import needs app models, construct the instance after Django initialization or defer it with `lazy=True` and read it only after initialization. Even lazy construction requires configured Django settings. See [Imports](imports.md) for accepted input forms and type checks before imports.

## Deprecation behavior

| Situation | Exception or warning | Fix |
| --- | --- | --- |
| Deprecated setting explicitly configured during its warning phase | `FutureWarning` at construction | Configure the replacement and remove the old key. |
| Retired setting explicitly configured | `ImproperlyConfigured` at construction | Remove the old key from every configuration source. |
| Unconfigured retired setting accessed | `AttributeError` at access | Update the caller to use the replacement. |

A value counts as explicitly configured even when it is `None`, equals the default, or overrides a deprecated Django value through constructor keywords. The decorator does not transfer it to the replacement automatically.

Messages identify the setting and migration guidance:

| Case | Message |
| --- | --- |
| Unversioned deprecation or retirement | `{N}__{S} {message}` |
| Only `since` | `{N}__{S} is deprecated since {since}. {message}` |
| Only `removed_in`, before removal | `{N}__{S} is deprecated and will be removed in {removed_in}. {message}` |
| Both boundaries, warning phase | `{N}__{S} is deprecated since {since} and will be removed in {removed_in}. {message}` |
| Scheduled removal reached | `{N}__{S} was removed in {removed_in}. {message}` |
| `fail=True` with `since` | `{N}__{S} is no longer supported (deprecated since {since}). {message}` |

See [Deprecation](deprecation.md) for version phases, unconfigured defaults, retirement, and behavior across strict/lazy modes.

### Warning filters

The library emits a `FutureWarning` for each configured setting in its warning phase on each construction that reaches that check. Python's warning filters determine whether it is displayed, suppressed, or raised as an exception; repeated warnings from the same location may be hidden by default. Attribute reads never re-emit it.

To make deprecated configuration fail a test or migration check:

```python
class Polls(ZeroSettings):
    @ZeroSettings.deprecated("Use PAGE_SIZE instead.")
    def OLD_SIZE(self, value=10):
        return value


with warnings.catch_warnings():
    warnings.simplefilter("error", FutureWarning)
    with check.assertRaisesRegex(FutureWarning, "Use PAGE_SIZE instead"):
        Polls(lazy=True, OLD_SIZE=10)
```

Warnings can be emitted before a later retirement or resolution error aborts construction. A warning promoted to an exception also stops construction at that warning. Correct the deprecated configuration rather than globally hiding `FutureWarning`. See [testing warnings](testing.md#failure-assertions).

## Decorator errors

These errors occur when calling/applying `deprecated`, independently of constructor modes or whether the setting is configured.

| Invalid argument | Exception/message | Fix |
| --- | --- | --- |
| Missing required `message` or unknown keyword | Python `TypeError` | Supply the documented decorator arguments. |
| Non-string `message` | `TypeError: deprecated message must be a string` | Provide migration guidance as text. |
| Empty/whitespace-only `message` | `ValueError: deprecated message must not be empty` | Name the replacement or explain removal. |
| Non-boolean `fail` | `TypeError: deprecated fail must be boolean` | Use `True` or `False`. |
| Non-string `since`/`removed_in`, except `None` | `TypeError: version must be a string` | Supply strict SemVer strings or omit the boundary. |
| Malformed boundary | `ValueError: version must be a valid SemVer string (received {value!r}).` | Use a value such as `2.3.0`. |
| Removal earlier than or equal to deprecation | `ValueError: removed_in must be later than since` | Choose a later removal boundary. Build metadata does not change precedence. |
| `fail=True` combined with `removed_in` | `ValueError: fail=True cannot be combined with removed_in` | Choose immediate retirement or scheduled removal. |

See [API reference](api-reference.md#decorators) for signatures and [Semantic Versioning](deprecation.md#semantic-versioning) for accepted boundary strings.

## Version errors

Version-property declaration errors occur at class definition; missing or invalid current versions fail during construction in every mode.

| Message | Exception | Fix |
| --- | --- | --- |
| `__version__ must be a string or a read-only property` | `TypeError` | Replace non-string values, plain methods, or static/class methods. |
| `__version__ must be a string or a read-only synchronous property` | `TypeError` | Use a synchronous non-generator property getter without setters or deleters. |
| `__version__ property must have signature (self)` | `TypeError` | Use only the instance parameter. |
| `{N}.__version__ is required for versioned deprecations.` | `ImproperlyConfigured` | Declare the current app version, even if the deprecated setting is unconfigured or uses `fail=True`. |
| `{N}.__version__ must be a valid SemVer string.` | `ImproperlyConfigured`, chained from parsing failure | Supply or return a strict SemVer string. |
| `{N}.__version__ cannot depend on setting '{N}__{S}'.` | `ImproperlyConfigured` | Read independent package/module metadata instead. |
| `{N}.__version__ is not available during version resolution.` | `ImproperlyConfigured` | Return the version without reading its own `self.__version__`. |

Exceptions raised by the version property's own code propagate unchanged. See [Declare the current version](deprecation.md#declare-the-current-version) for property examples and [Semantic Versioning](deprecation.md#semantic-versioning) for accepted strings and comparison rules.

## Attribute errors

Reading an unknown attribute raises Python's `AttributeError`. The library's setting resolver uses `{N}__{S} is unknown`; ordinary missing Python attributes use Python's native message. Reading an unconfigured retired setting raises `AttributeError` with migration guidance.

Check spelling and declaration shape. Only public uppercase names declare settings; lowercase helpers and old `get_` methods remain methods. Read `instance.QUERY_LIMIT` without parentheses. Calling a non-callable resolved value raises Python's `TypeError`; callable imported values can still be called normally.

`strict=False` only makes explicitly configured extra uppercase names available. It does not supply a value for an absent attribute.

## Silent pitfalls

These situations do not emit a library warning or exception by themselves:

| Situation | Behavior and remedy |
| --- | --- |
| Existing instance used after a Django override | Retains captured values, including pending lazy inputs; [construct a fresh instance inside the override](testing.md). |
| Cached factory reused across tests | Keeps its old instance; [clear the factory before the next read and after the override](testing.md#cached-factories). Existing references still point to the old instance. |
| Mutable class/default/configuration value reused | Can be shared; [return fresh containers](configuration.md#mutable-values) when isolation is needed. Snapshots are shallow. |
| Higher-priority source replaces a value | Only the winning input is checked; inspect [configuration precedence](configuration.md#configuration-sources). Nested dictionaries are replaced as whole values. |
| Subclass replaces a declaration | Replaces its annotation and decorator metadata too; [redeclare intended checks/deprecation](inheritance.md#replace-a-declaration). |
| Environment variable set without Django configuration | Not read directly; map it into Django settings. |
| Cast or return annotation used as validation | Does not validate the stored result; [validate explicitly in the method](validation.md). |
