"""Exact support bounds and separating witnesses for finite reflection columns."""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from typing import Iterable


def _integer(value: object) -> int:
    if type(value) is not int:
        raise TypeError("points and targets must be integers")
    return value


@dataclass(frozen=True)
class SupportBounds:
    minimum: int
    maximum: int


@dataclass(frozen=True)
class Separation:
    point: int
    first_has_point: bool
    second_has_point: bool


class SupportIndex:
    """Index one finite set A, for queries on A intersect (target - A)."""

    def __init__(self, points: Iterable[int]) -> None:
        self._points = frozenset(_integer(point) for point in points)
        self._ordered = tuple(sorted(self._points))
        self._known: dict[int, SupportBounds | None] = {}

    def _contains(self, target: int, point: int) -> bool:
        return point in self._points and target - point in self._points

    def contains(self, target: int, point: int) -> bool:
        """Whether this point and its reflection about target / 2 lie in A."""
        return self._contains(_integer(target), _integer(point))

    def bounds(self, target: int) -> SupportBounds | None:
        """The exact extreme points, or None when the support is empty."""
        target = _integer(target)
        if target in self._known:
            return self._known[target]
        answer = None
        if self._ordered:
            lo = bisect_left(self._ordered, target - self._ordered[-1])
            hi = bisect_right(self._ordered, target // 2, lo)
            for index in range(lo, hi):
                point = self._ordered[index]
                if target - point in self._points:
                    answer = SupportBounds(point, target - point)
                    break
        self._known[target] = answer
        return answer

    def separator(self, first: int, second: int) -> Separation | None:
        """Return an exact one-point difference, or None for identical supports."""
        first, second = _integer(first), _integer(second)
        if first == second:
            return None
        if first > second:
            reversed_result = self.separator(second, first)
            if reversed_result is None:
                return None
            return Separation(
                reversed_result.point,
                reversed_result.second_has_point,
                reversed_result.first_has_point,
            )
        initial = self.bounds(first)
        if initial is None:
            later = self.bounds(second)
            return None if later is None else Separation(later.minimum, False, True)
        point = initial.minimum
        if not self._contains(second, point):
            return Separation(point, True, False)
        # Reflection at the larger target maps the minimum beyond the old maximum.
        return Separation(second - point, False, True)
