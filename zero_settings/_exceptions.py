"""Keep exception context local to a synchronous settings resolution chain."""

from contextlib import contextmanager
from contextvars import ContextVar
from typing import Generator, List, Optional


_active_errors: ContextVar[Optional[List[Exception]]] = ContextVar(
    "zero_settings_errors", default=None
)


@contextmanager
def setting_error_context() -> Generator[None, None, None]:
    """Share handled errors with dependencies, then release them after resolution."""
    token = None
    if _active_errors.get() is None:
        token = _active_errors.set([])
    try:
        yield
    finally:
        if token is not None:
            _active_errors.reset(token)


def mark_setting_error(exc: Exception) -> None:
    """A dependency error already identifies its failing setting."""
    errors = _active_errors.get()
    if errors is not None and not any(error is exc for error in errors):
        errors.append(exc)


def add_setting_context(exc: Exception, setting: str) -> None:
    """Prefix a getter error once per chain, preserving its original arguments."""
    errors = _active_errors.get()
    if errors is not None and any(error is exc for error in errors):
        return
    original_args = getattr(exc, "_zero_settings_original_args", exc.args)
    setattr(exc, "_zero_settings_original_args", original_args)
    exc.args = original_args
    exc.args = ("%s %s" % (setting, exc),) + original_args[1:]
    mark_setting_error(exc)
