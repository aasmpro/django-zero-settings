"""Runtime checks for the supported setting input annotations."""

import inspect
import sys
import types
from typing import (
    Any,
    Callable,
    ClassVar,
    Dict,
    Literal,
    Optional,
    Tuple,
    Type,
    Union,
    get_args,
    get_origin,
    get_type_hints,
)

from django.core.exceptions import ImproperlyConfigured

if sys.version_info >= (3, 14):
    import annotationlib


_Mismatch = Tuple[str, Any, Type[Any]]


def class_annotations(owner: Type[Any]) -> Dict[str, Any]:
    """Read this class's annotations while allowing unresolved forward references."""
    if sys.version_info >= (3, 14):
        return annotationlib.get_annotations(owner, format=annotationlib.Format.FORWARDREF)
    return dict(vars(owner).get("__annotations__", {}))


def method_signature(method: Callable[..., Any]) -> inspect.Signature:
    if sys.version_info >= (3, 14):
        return inspect.signature(method, annotation_format=annotationlib.Format.FORWARDREF)
    return inspect.signature(method)


class _TypeSpec:
    """Validate the entire annotation before checking a value against it."""

    def __init__(self, annotation: Any, setting: str) -> None:
        self.annotation = annotation
        self.origin = get_origin(annotation)
        self.args = get_args(annotation)
        self.children: Tuple[_TypeSpec, ...] = ()
        self.kind = "class"
        if annotation is Any:
            self.kind = "any"
        elif self.origin is Union or (
            self.origin is not None and self.origin is getattr(types, "UnionType", None)
        ):
            self.kind = "union"
            self.children = tuple(_TypeSpec(arg, setting) for arg in self.args)
        elif self.origin is Literal and self.args:
            self.kind = "literal"
        elif self.origin in (list, dict, set, frozenset, tuple):
            self.kind = "container"
            arguments = self.args
            if self.origin is tuple and arguments == ((),):
                # Python 3.8 represents Tuple[()] with an empty-tuple argument.
                arguments = ()
            if self.origin is tuple and len(arguments) == 2 and arguments[1] is Ellipsis:
                self.kind = "variable_tuple"
                arguments = arguments[:1]
            elif self.origin is tuple and (arguments or annotation != Tuple):
                self.kind = "fixed_tuple"
            if (
                self.origin in (list, set, frozenset)
                and len(arguments) not in (0, 1)
                or self.origin is dict
                and len(arguments) not in (0, 2)
            ):
                self._unsupported(setting)
            self.children = tuple(_TypeSpec(arg, setting) for arg in arguments)
        elif not isinstance(annotation, type):
            self._unsupported(setting)
        else:
            # Some typing objects (e.g. TypedDict and non-runtime protocols) are
            # classes but cannot be used with isinstance at all.
            try:
                isinstance(None, annotation)
            except TypeError as exc:
                self._unsupported(setting, exc)

    def _unsupported(self, setting: str, cause: Optional[Exception] = None) -> None:
        raise ImproperlyConfigured(
            "%s has unsupported type annotation %r." % (setting, self.annotation)
        ) from cause

    def mismatch(self, value: Any, path: str) -> Optional[_Mismatch]:
        if self.kind == "any":
            return None
        if self.kind == "union":
            nested = None
            for child in self.children:
                mismatch = child.mismatch(value, path)
                if mismatch is None:
                    return None
                if nested is None and mismatch[0] != path:
                    nested = mismatch
            if nested is not None:
                return nested
        elif self.kind == "literal":
            if any(type(value) is type(option) and value == option for option in self.args):
                return None
        elif self.origin in (list, dict, set, frozenset, tuple):
            if isinstance(value, self.origin):
                if self.kind == "fixed_tuple" and len(value) != len(self.children):
                    return path, self.annotation, type(value)
                if not self.children:
                    return None
                if self.origin is dict:
                    for index, (key, item) in enumerate(value.items()):
                        mismatch = self.children[0].mismatch(key, "%s.keys[%s]" % (path, index))
                        if mismatch is None:
                            mismatch = self.children[1].mismatch(
                                item, "%s.values[%s]" % (path, index)
                            )
                        if mismatch is not None:
                            return mismatch
                else:
                    for index, item in enumerate(value):
                        child = (
                            self.children[index] if self.kind == "fixed_tuple" else self.children[0]
                        )
                        mismatch = child.mismatch(item, "%s[%s]" % (path, index))
                        if mismatch is not None:
                            return mismatch
                return None
        elif isinstance(value, self.annotation):
            return None
        return path, self.annotation, type(value)


def check_type(
    value: Any,
    annotation: Any,
    setting: str,
    owner: Type[Any],
    method: Optional[Callable[..., Any]],
) -> None:
    """Resolve only the input hint, then check it without displaying input values."""
    module = sys.modules.get(owner.__module__)
    globalns = (
        getattr(method, "__globals__") if method is not None else vars(module) if module else {}
    )
    localns: Dict[str, Any] = {}
    for base in reversed(owner.__mro__):
        localns.update(vars(base))
    localns[owner.__name__] = owner

    # A separate annotation holder prevents get_type_hints from evaluating an
    # unrelated return annotation or any of the class's other annotations.
    hint = type("_InputHint", (), {"__annotations__": {"value": annotation}})
    try:
        annotation = get_type_hints(hint, globalns=globalns, localns=localns)["value"]
    except (NameError, TypeError, SyntaxError, AttributeError, RecursionError) as exc:
        raise ImproperlyConfigured("%s could not resolve type annotation." % setting) from exc
    if get_origin(annotation) is ClassVar:
        annotation = get_args(annotation)[0]
    mismatch = _TypeSpec(annotation, setting).mismatch(value, setting)
    if mismatch is not None:
        path, expected, actual = mismatch
        expected_name = getattr(expected, "__name__", None) if isinstance(expected, type) else None
        raise ImproperlyConfigured(
            "%s expected %s, received %s." % (path, expected_name or str(expected), actual.__name__)
        )
