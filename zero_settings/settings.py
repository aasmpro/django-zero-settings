"""Class-declared Django settings, resolved once for each instance."""

import inspect
import warnings
from threading import RLock
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from django.core.exceptions import ImproperlyConfigured
from django.utils.module_loading import import_string

from ._configuration import capture_configuration
from ._declarations import MISSING, Namespace, Setting, collect_declarations, mark_resolve
from ._deprecation import deprecation_decorator, evaluate_deprecations
from ._exceptions import add_setting_context, setting_error_context
from ._typing import check_type
from ._versions import Version


_Function = TypeVar("_Function", bound=Callable[..., Any])


class _Resolution:
    """Construction-time configuration retained only while settings are pending."""

    def __init__(self, inputs: Dict[str, Any], strict: bool, pending: Set[str]) -> None:
        self.inputs = inputs
        self.strict = strict
        self.pending = pending
        self.stack: List[str] = []
        self.lock = RLock()


class ZeroSettings:
    """Declare uppercase settings and resolve their values once per instance.

    Uppercase attributes supply defaults. Uppercase methods accept (self, value)
    and can validate or transform configuration; a missing parameter default makes
    a setting required. Lowercase methods are ordinary helpers.

    Configuration precedence is keyword overrides, NAMESPACE__SETTING, the
    NAMESPACE dictionary in Django settings, then declaration defaults. Each new
    instance captures current Django configuration. By default all declarations
    resolve during construction; lazy=True resolves each setting on first access.
    Later reads return stored values without rerunning methods or imports.
    """

    __namespace__ = Namespace()
    _declarations: ClassVar[Dict[str, Setting]] = {}
    _resolution: _Resolution

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        cls._declarations = collect_declarations(cls)

    def __init__(self, *, strict: bool = True, lazy: bool = False, **overrides: Any) -> None:
        if not isinstance(strict, bool):
            raise TypeError("strict must be boolean")
        if not isinstance(lazy, bool):
            raise TypeError("lazy must be boolean")
        namespace = self.__namespace__
        inputs = capture_configuration(namespace, self._declarations, overrides, strict)
        version = self._resolve_version()
        retired, notices = evaluate_deprecations(
            namespace,
            ((name, item.deprecation) for name, item in self._declarations.items()),
            inputs,
            version,
        )
        for message, fail in notices:
            if fail:
                raise ImproperlyConfigured(message)
            warnings.warn(message, FutureWarning, stacklevel=2)
        if retired:
            self._retired_settings = retired

        for name, value in inputs.items():
            if name not in self._declarations:
                self.__dict__[name] = value
        pending = set(self._declarations).difference(retired)
        if pending:
            self._resolution = _Resolution(inputs, strict, pending)
        if not lazy:
            try:
                for name in self._declarations:
                    if name not in retired:
                        self._resolve_setting(name)
            finally:
                self.__dict__.pop("_resolution", None)

    def _resolve_version(self) -> Optional[Version]:
        provider = inspect.getattr_static(type(self), "__version__", None)
        if provider is None:
            if any(
                item.deprecation is not None and item.deprecation.versioned
                for item in self._declarations.values()
            ):
                raise ImproperlyConfigured(
                    "%s.__version__ is required for versioned deprecations." % self.__namespace__
                )
            return None
        self._evaluating_version = True
        try:
            value = provider.value(self)
        finally:
            del self._evaluating_version
        try:
            version = Version.parse(value)
        except (TypeError, ValueError) as exc:
            raise ImproperlyConfigured(
                "%s.__version__ must be a valid SemVer string." % self.__namespace__
            ) from exc
        self.__dict__["__version__"] = value
        return version

    def _resolve_setting(self, name: str) -> Any:
        if self.__dict__.get("_evaluating_version", False):
            raise ImproperlyConfigured(
                "%s.__version__ cannot depend on setting '%s__%s'."
                % (self.__namespace__, self.__namespace__, name)
            )
        state = self.__dict__.get("_resolution")
        if name in self.__dict__:
            return self.__dict__[name]
        if state is None:
            raise AttributeError("%s__%s is unknown" % (self.__namespace__, name))
        # Keep a local reference: another thread may finish the last setting and
        # remove the instance's pending state while this reader waits for the lock.
        with state.lock, setting_error_context():
            if name in self.__dict__:
                return self.__dict__[name]
            if name not in state.pending:
                raise AttributeError("%s__%s is unknown" % (self.__namespace__, name))
            if name in state.stack:
                cycle = state.stack[state.stack.index(name) :] + [name]
                raise ImproperlyConfigured(
                    "%s__%s has a circular settings dependency (%s)."
                    % (
                        self.__namespace__,
                        name,
                        " -> ".join("%s__%s" % (self.__namespace__, item) for item in cycle),
                    )
                )
            declaration = self._declarations[name]
            value = state.inputs.get(name, declaration.default)
            if value is MISSING:
                message = "%s__%s is required." % (self.__namespace__, name)
                if declaration.doc:
                    message += " " + declaration.doc
                raise ImproperlyConfigured(message)
            state.stack.append(name)
            try:
                if state.strict and declaration.annotation is not MISSING:
                    check_type(
                        value,
                        declaration.annotation,
                        "%s__%s" % (self.__namespace__, name),
                        declaration.owner,
                        declaration.method,
                    )
                if declaration.method is not None:
                    try:
                        value = declaration.method(self, value)
                    except Exception as exc:
                        add_setting_context(exc, "%s__%s" % (self.__namespace__, name))
                        raise
                if declaration.resolve:
                    value = self._resolve_import(value, name)
                self.__dict__[name] = value
                state.pending.remove(name)
                return value
            finally:
                state.stack.pop()
                if not state.pending and not state.stack:
                    self.__dict__.pop("_resolution", None)

    def _resolve_import(self, value: Any, name: str) -> Any:
        if isinstance(value, str):
            try:
                return import_string(value)
            except ImportError as exc:
                raise ImportError(
                    "%s__%s could not resolve '%s' (%s)." % (self.__namespace__, name, value, exc)
                ) from exc
        if isinstance(value, (list, tuple)):
            return [self._resolve_import(item, name) for item in value]
        return value

    @staticmethod
    def resolve(method: _Function) -> _Function:
        """Resolve the method's returned dotted path(s) before storing its value."""
        return mark_resolve(method)

    @staticmethod
    def deprecated(
        message: str,
        *,
        fail: bool = False,
        since: Optional[str] = None,
        removed_in: Optional[str] = None,
    ) -> Callable[[_Function], _Function]:
        """Warn or retire explicitly configured settings, optionally by SemVer boundaries."""
        return deprecation_decorator(message, fail=fail, since=since, removed_in=removed_in)
