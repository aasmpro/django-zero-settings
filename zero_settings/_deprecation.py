"""Deprecation metadata, decorator validation, and ordered retirement decisions."""

import inspect
from dataclasses import dataclass
from typing import Any, Callable, Container, Dict, Iterable, List, Optional, Tuple, TypeVar

from ._versions import Version


_Function = TypeVar("_Function", bound=Callable[..., Any])


@dataclass(frozen=True)
class Deprecation:
    message: str
    fail: bool = False
    since: Optional[Version] = None
    removed_in: Optional[Version] = None

    @property
    def versioned(self) -> bool:
        return self.since is not None or self.removed_in is not None

    def phase(self, version: Optional[Version]) -> str:
        if self.fail:
            return "removed"
        if self.removed_in is not None:
            assert version is not None
            if version >= self.removed_in:
                return "removed"
        if self.since is not None:
            assert version is not None
            if version < self.since:
                return "active"
        return "deprecated"

    def describe(self, setting: str, phase: str) -> str:
        if not self.versioned:
            return "%s %s" % (setting, self.message)
        if self.fail:
            assert self.since is not None
            return "%s is no longer supported (deprecated since %s). %s" % (
                setting,
                self.since.text,
                self.message,
            )
        if phase == "removed":
            assert self.removed_in is not None
            return "%s was removed in %s. %s" % (setting, self.removed_in.text, self.message)
        description = "%s is deprecated" % setting
        if self.since is not None:
            description += " since %s" % self.since.text
        if self.removed_in is not None:
            description += " and will be removed in %s" % self.removed_in.text
        return "%s. %s" % (description, self.message)


def deprecation_decorator(
    message: str,
    *,
    fail: bool = False,
    since: Optional[str] = None,
    removed_in: Optional[str] = None,
) -> Callable[[_Function], _Function]:
    """Validate decorator arguments and attach immutable metadata to the method."""
    if not isinstance(message, str):
        raise TypeError("deprecated message must be a string")
    if not message.strip():
        raise ValueError("deprecated message must not be empty")
    if not isinstance(fail, bool):
        raise TypeError("deprecated fail must be boolean")
    if fail and removed_in is not None:
        raise ValueError("fail=True cannot be combined with removed_in")
    start = Version.parse(since) if since is not None else None
    end = Version.parse(removed_in) if removed_in is not None else None
    if start is not None and end is not None and end <= start:
        raise ValueError("removed_in must be later than since")
    deprecation = Deprecation(message, fail, start, end)

    def decorate(method: _Function) -> _Function:
        if not inspect.isfunction(method):
            raise TypeError("deprecated must decorate a regular setting method")
        setattr(method, "_zero_settings_deprecation", deprecation)
        return method

    return decorate


def evaluate_deprecations(
    namespace: str,
    policies: Iterable[Tuple[str, Optional[Deprecation]]],
    configured: Container[str],
    version: Optional[Version],
) -> Tuple[Dict[str, str], List[Tuple[str, bool]]]:
    """Return retired names and ordered (message, fail) notices for the caller."""
    retired: Dict[str, str] = {}
    notices: List[Tuple[str, bool]] = []
    for name, policy in policies:
        if policy is None:
            continue
        phase = policy.phase(version)
        message = policy.describe("%s__%s" % (namespace, name), phase)
        if phase == "removed":
            retired[name] = message
        if name in configured and phase != "active":
            notices.append((message, phase == "removed"))
    return retired, notices
