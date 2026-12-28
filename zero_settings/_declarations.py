"""Compile class declarations, descriptors, and namespace metadata."""

import inspect
import re
from typing import TYPE_CHECKING, Any, Callable, Dict, Optional, Type, TypeVar

from django.core.exceptions import ImproperlyConfigured

from ._deprecation import Deprecation
from ._exceptions import mark_setting_error
from ._typing import class_annotations, method_signature

if TYPE_CHECKING:
    from .settings import ZeroSettings


MISSING = object()
_Function = TypeVar("_Function", bound=Callable[..., Any])


def valid_name(name: Any) -> bool:
    return (
        isinstance(name, str)
        and name.isidentifier()
        and name.isupper()
        and not name.startswith("_")
        and "__" not in name
    )


class Namespace:
    def __get__(self, instance: Any, owner: Type[Any]) -> str:
        name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", owner.__name__)
        return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).upper()


class Setting:
    """A non-data descriptor, shadowed by the resolved instance attribute."""

    def __init__(self, name: str, declaration: Any, owner: Type[Any], annotation: Any) -> None:
        self.name = name
        self.owner = owner
        self.annotation = annotation
        self.method: Optional[Callable[..., Any]] = None
        self.default = declaration
        self.doc = ""
        self.resolve = False
        self.deprecation: Optional[Deprecation] = None
        if isinstance(declaration, (staticmethod, classmethod, property)):
            raise TypeError(
                "%s__%s must be a value or a regular instance method." % (owner.__namespace__, name)
            )
        if inspect.isfunction(declaration):
            parameters = list(method_signature(declaration).parameters.values())
            if (
                len(parameters) != 2
                or [p.name for p in parameters] != ["self", "value"]
                or any(
                    p.kind not in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD) for p in parameters
                )
                or parameters[0].default is not inspect.Parameter.empty
                or inspect.iscoroutinefunction(declaration)
                or inspect.isgeneratorfunction(declaration)
                or inspect.isasyncgenfunction(declaration)
            ):
                raise TypeError(
                    "%s__%s must have signature (self, value) or (self, value=default)."
                    % (owner.__namespace__, name)
                )
            self.method = declaration
            annotation = parameters[1].annotation
            self.annotation = MISSING if annotation is inspect.Parameter.empty else annotation
            default = parameters[1].default
            self.default = MISSING if default is inspect.Parameter.empty else default
            self.doc = inspect.getdoc(declaration) or ""
            self.resolve = getattr(declaration, "_zero_settings_resolve", False)
            self.deprecation = getattr(declaration, "_zero_settings_deprecation", None)

    def __get__(self, instance: Optional["ZeroSettings"], owner: Type[Any]) -> Any:
        if instance is None:
            return self
        try:
            removed = instance.__dict__.get("_retired_settings", {})
            if self.name in removed:
                raise AttributeError(removed[self.name])
            return instance._resolve_setting(self.name)
        except Exception as exc:
            # This dependency already supplies its own setting context.
            mark_setting_error(exc)
            raise


class VersionProvider:
    """Materialize string/property metadata as an ordinary instance attribute."""

    def __init__(self, declaration: Any) -> None:
        if not isinstance(declaration, (str, property)):
            raise TypeError("__version__ must be a string or a read-only property")
        if isinstance(declaration, property):
            getter = declaration.fget
            if (
                getter is None
                or not inspect.isfunction(getter)
                or declaration.fset is not None
                or declaration.fdel is not None
                or inspect.iscoroutinefunction(getter)
                or inspect.isgeneratorfunction(getter)
                or inspect.isasyncgenfunction(getter)
            ):
                raise TypeError("__version__ must be a string or a read-only synchronous property")
            parameters = list(method_signature(getter).parameters.values())
            if (
                len(parameters) != 1
                or parameters[0].name != "self"
                or parameters[0].kind
                not in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
                or parameters[0].default is not inspect.Parameter.empty
            ):
                raise TypeError("__version__ property must have signature (self)")
        self.declaration = declaration

    def __get__(self, instance: Any, owner: Type[Any]) -> Any:
        if instance is None:
            return self.declaration
        raise ImproperlyConfigured(
            "%s.__version__ is not available during version resolution." % instance.__namespace__
        )

    def value(self, instance: Any) -> str:
        if isinstance(self.declaration, property):
            assert self.declaration.fget is not None
            return self.declaration.fget(instance)
        return self.declaration


def collect_declarations(cls: Type["ZeroSettings"]) -> Dict[str, Setting]:
    """Validate and compile declarations according to Python's method resolution order."""
    if not valid_name(cls.__namespace__):
        raise ValueError("__namespace__ must be a nonempty uppercase identifier without '__'.")
    version = inspect.getattr_static(cls, "__version__", MISSING)
    if version is not MISSING and not isinstance(version, VersionProvider):
        setattr(cls, "__version__", VersionProvider(version))
    annotations = class_annotations(cls)
    for name, declaration in list(vars(cls).items()):
        marked = getattr(declaration, "_zero_settings_resolve", False) or getattr(
            declaration, "_zero_settings_deprecation", None
        )
        if marked and not valid_name(name):
            raise TypeError("%s__%s must have a public uppercase name." % (cls.__namespace__, name))
        if name.isupper() and not name.startswith("_"):
            if not valid_name(name):
                raise ValueError("%s__%s is an invalid setting name." % (cls.__namespace__, name))
            setattr(cls, name, Setting(name, declaration, cls, annotations.get(name, MISSING)))

    # Read actual attributes through the C3 MRO, rather than merging registries:
    # a later branch may override a declaration inherited by an earlier branch.
    declarations: Dict[str, Setting] = {}
    for base in cls.__mro__:
        for name in vars(base):
            if valid_name(name) and name not in declarations:
                declaration = inspect.getattr_static(cls, name)
                if isinstance(declaration, Setting):
                    declarations[name] = declaration
    return declarations


def mark_resolve(method: _Function) -> _Function:
    """Mark an original setting method for import resolution without wrapping it."""
    if not inspect.isfunction(method):
        raise TypeError("resolve must decorate a regular setting method")
    setattr(method, "_zero_settings_resolve", True)
    return method
