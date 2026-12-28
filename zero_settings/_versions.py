"""Private Semantic Versioning parsing and comparison."""

import re
from dataclasses import dataclass, field
from functools import total_ordering
from typing import Tuple


_NUMBER = r"(?:0|[1-9][0-9]*)"
_PRERELEASE = r"(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
_SEMVER = re.compile(
    r"(?P<major>" + _NUMBER + r")\.(?P<minor>" + _NUMBER + r")\.(?P<patch>" + _NUMBER + r")"
    r"(?:-(?P<prerelease>" + _PRERELEASE + r"(?:\." + _PRERELEASE + r")*))?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


@total_ordering
@dataclass(frozen=True)
class Version:
    text: str = field(compare=False)
    release: Tuple[str, str, str]
    prerelease: Tuple[str, ...]

    @classmethod
    def parse(cls, value: str) -> "Version":
        if not isinstance(value, str):
            raise TypeError("version must be a string")
        match = _SEMVER.fullmatch(value)
        if match is None:
            raise ValueError("version must be a valid SemVer string (received %r)." % value)
        prerelease = match.group("prerelease")
        return cls(
            value,
            (match.group("major"), match.group("minor"), match.group("patch")),
            tuple(prerelease.split(".")) if prerelease else (),
        )

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        # Length and lexical ordering compare normalized decimal strings exactly,
        # without the interpreter's limit on conversion of very long integers.
        release = tuple((len(part), part) for part in self.release)
        other_release = tuple((len(part), part) for part in other.release)
        if release != other_release:
            return release < other_release
        if not self.prerelease or not other.prerelease:
            return bool(self.prerelease) and not other.prerelease
        for left, right in zip(self.prerelease, other.prerelease):
            if left == right:
                continue
            if left.isdigit() and right.isdigit():
                return (len(left), left) < (len(right), right)
            if left.isdigit() != right.isdigit():
                return left.isdigit()
            return left < right
        return len(self.prerelease) < len(other.prerelease)
