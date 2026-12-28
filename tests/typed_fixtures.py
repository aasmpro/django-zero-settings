"""Postponed input annotations, including unrelated annotations we must ignore."""

from __future__ import annotations

from typing import ClassVar, Union

from zero_settings import ZeroSettings


class PostponedSettings(ZeroSettings):
    __namespace__ = "APP"
    number_type = int
    PAGE_SIZE: ClassVar[number_type] = 10
    DOCUMENTATION_ONLY: UnavailableClass  # noqa: F821 - deliberately unresolved

    def QUERY_LIMIT(self, value: Union[int, str] = 50) -> UnavailableReturnType:  # noqa: F821
        return int(value)

    def COUNT(self, value: number_type = 3):
        return value


class UnresolvedSettings(ZeroSettings):
    def VALUE(self, value: UnavailableInputType = 1):  # noqa: F821
        return value
