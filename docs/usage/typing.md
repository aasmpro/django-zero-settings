---
title: Type-safe Django app settings
icon: lucide/code
description: Check annotated inputs during eager or lazy resolution and understand the limits of static attribute typing.
---

# Typing

With `strict=True` (the default), annotations validate setting inputs during resolution: construction by default, or first access with `lazy=True`. Class attributes use their class annotation; setting methods use the annotation on `value`.

```python
from typing import Optional, List, Union
from zero_settings import ZeroSettings


class Polls(ZeroSettings):
    PAGE_SIZE: int = 10

    def QUERY_LIMIT(self, value: Union[int, str] = 50) -> int:
        return int(value)

    def ALLOWED_IDS(self, value: Optional[List[int]] = None):
        return [] if value is None else value
```

```python
settings = Polls(PAGE_SIZE=20, QUERY_LIMIT="100", ALLOWED_IDS=[1, 2])
assert settings.PAGE_SIZE == 20
assert settings.QUERY_LIMIT == 100
```

`Polls(PAGE_SIZE="large")` raises `ImproperlyConfigured` with `POLLS__PAGE_SIZE expected int, received str.` A bad container element includes its position, such as `POLLS__ALLOWED_IDS[1]`. Error messages identify types and positions without displaying configured values or dictionary keys.

## When checks run

Only the winning input or default is checked, before the method and import resolution. Superseded values are not checked, and repeated attribute reads do not repeat validation. See [Settings resolution](resolution.md) for snapshots and lazy access, or [error timing](errors.md#error-timing) for checks that still run during construction.

No annotation or `Any` accepts any input. The library does not infer a type from an unannotated default. An explicit `None` is checked like any other value: use `Optional[T]` or `Union[T, None]` to allow it. A default of `None` does not implicitly make an annotation optional.

No automatic coercion is performed. Accept `Union[int, str]` and call `int(value)` in a method when string conversion is intentional. Return annotations are not used to validate method results.

With `strict=False`, annotation evaluation and type checks are skipped and extra configured names are allowed. Methods still run and may raise their own exceptions; imports, required-setting checks, name-format checks, and deprecation failures still apply.

## Supported annotations

| Annotation | Check |
| --- | --- |
| Runtime-checkable classes, such as `int`, `str`, or an application class | `isinstance`; subclasses are accepted. |
| `Any`, or no annotation | Accept any input. |
| `None` or `type(None)` | Accept only `None`. |
| `Union[...]`, `Optional[...]` | Accept an input matching any member. |
| `Literal[...]` | Match both a literal's type and value. |
| `List[T]`, `Set[T]`, `FrozenSet[T]` | Check the outer container and every element. |
| `Dict[K, V]` | Check the dictionary and every key and value. |
| `Tuple[T, ...]`, `Tuple[A, B]`, `Tuple[()]` | Check element types and fixed tuple lengths. |
| Bare `list`, `dict`, `tuple`, `set`, `frozenset`, or their `typing` equivalents | Check only the outer container type. |
| `ClassVar[T]` on a class default | Check against `T`. |

Built-in generic syntax such as `list[int]` is supported on Python 3.9+, and union syntax such as `int | str` on Python 3.10+. Use the `typing` spellings for Python 3.8 compatibility.

Plain class checks follow Python's `isinstance` semantics: `bool` is accepted for `int`, while an `int` does not match `float`. Literal checks distinguish `True` from `1` when those are distinct annotation arguments.

Unsupported annotations, including parameterized `Callable`, type variables, `TypedDict`, and non-runtime-checkable protocols, raise `ImproperlyConfigured` during strict resolution. All branches of an annotation must be supported, even when another union member would match. Unresolvable forward references also raise `ImproperlyConfigured`; references must resolve in the declaring module or class scope. Postponed annotations are supported. Unrelated class annotations and method return annotations are not type-checked.

An inherited declaration retains its annotation. Replacing the declaration replaces its annotation too; an unannotated replacement does not inherit the previous type contract. Annotation-only declarations such as `API_TOKEN: str` do not create required settings; use a method without a `value` default.

## Import inputs

The annotation describes the value before the method and import resolution:

```python
class Polls(ZeroSettings):
    @ZeroSettings.resolve
    def BACKEND(self, value: str = "builtins.list") -> str:
        return value
```

The input must be a string, while the stored result is the imported object. To accept an already imported class too, annotate `value` as `Union[str, type]` or `Any`.

## Static typing

The package includes annotations and a `py.typed` marker. Static constructor checking requires boolean `strict` and `lazy` controls; setting override keywords accept arbitrary values because each subclass defines its own schema. Runtime annotation checks enforce those input contracts during resolution.

At runtime declarations become value attributes. Static type checkers may still view an uppercase method as callable, because the conversion happens during class creation. Method return annotations do not automatically describe the type of the corresponding runtime attribute. There is no generated stub or type-checker plugin in v2.

Where needed, read a dynamic setting with `getattr` and use a cast:

```python
from typing import cast

limit = cast(int, getattr(settings, "QUERY_LIMIT"))
```

A cast neither validates nor converts the value.

See [type errors](errors.md#type-errors) for mismatches, container paths, unsupported annotations, and unresolved forward references. [Error timing](errors.md#error-timing) explains when these checks run; [getter failures](errors.md#getter-failures) explains exceptions that still propagate with `strict=False`.
