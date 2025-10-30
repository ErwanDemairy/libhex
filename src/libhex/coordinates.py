"""Core coordinate primitives for working with hexagonal grids.

This module follows the excellent guide at https://www.redblobgames.com/grids/hexagons/
and exposes axial (q, r) coordinates with utility helpers for neighbours,
distance calculation, conversions to cube and offset coordinates, and common
shape generation routines.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntEnum
from typing import Iterable, Iterator, List, Sequence, Tuple


@dataclass(frozen=True)
class Hex:
    """Represents a hex cell using axial (q, r) coordinates."""

    q: int
    r: int

    @property
    def s(self) -> int:
        """Return the implicit third cube coordinate (-q - r)."""
        return -self.q - self.r

    def __add__(self, other: Hex) -> Hex:
        return Hex(self.q + other.q, self.r + other.r)

    def __sub__(self, other: Hex) -> Hex:
        return Hex(self.q - other.q, self.r - other.r)

    def __mul__(self, k: int) -> Hex:
        return Hex(self.q * k, self.r * k)

    def __rmul__(self, k: int) -> Hex:
        return self.__mul__(k)

    def length(self) -> int:
        """Distance from the origin."""
        return (abs(self.q) + abs(self.r) + abs(self.s)) // 2

    def distance(self, other: Hex) -> int:
        """Compute the hex distance to another cell."""
        return (self - other).length()

    def neighbor(self, direction: HexDirection | int) -> Hex:
        """Return the neighbour hex in the given direction."""
        vector = _vector_from_direction(direction)
        return self + vector

    def neighbors(self) -> Tuple[Hex, ...]:
        """Return the six axial neighbours of this hex."""
        return tuple(self.neighbor(direction) for direction in HexDirection)

    def ring(self, radius: int) -> Iterator[Hex]:
        """Yield the ring of hexes at the specified radius."""
        if radius < 0:
            raise ValueError("radius must be non-negative")
        if radius == 0:
            yield self
            return
        hex_ = self + HexDirection.SOUTHWEST.vector * radius
        for direction in HexDirection:
            for _ in range(radius):
                yield hex_
                hex_ = hex_.neighbor(direction)

    def range(self, radius: int) -> Iterator[Hex]:
        """Yield all hexes within the given radius (inclusive)."""
        if radius < 0:
            raise ValueError("radius must be non-negative")
        for dq in range(-radius, radius + 1):
            for dr in range(
                max(-radius, -dq - radius), min(radius, -dq + radius) + 1
            ):
                yield Hex(self.q + dq, self.r + dr)

    def to_cube(self) -> Tuple[int, int, int]:
        """Return the equivalent cube coordinates (x, y, z)."""
        return (self.q, self.r, self.s)

    @classmethod
    def from_cube(cls, x: int, y: int, z: int) -> Hex:
        if x + y + z != 0:
            raise ValueError("cube coordinates must sum to zero")
        return cls(x, z)

    def to_fractional(self) -> FractionalHex:
        """Return fractional cube coordinates for interpolation."""
        return FractionalHex(float(self.q), float(self.r), float(self.s))

    def lerp(self, other: Hex, t: float) -> FractionalHex:
        """Linear interpolation between two hex coordinates."""
        return FractionalHex(
            self.q + (other.q - self.q) * t,
            self.r + (other.r - self.r) * t,
            self.s + (other.s - self.s) * t,
        )

    def linedraw(self, other: Hex) -> List[Hex]:
        """Return the straight line (inclusive) between two hexes."""
        n = self.distance(other)
        if n == 0:
            return [self]
        step = 1.0 / max(n, 1)
        results: List[Hex] = []
        for i in range(n + 1):
            results.append(self.lerp(other, step * i).round())
        return results

    def to_offset(self, mode: OffsetMode) -> Tuple[int, int]:
        """Convert axial coordinates to offset (row/column) coordinates."""
        q, r = self.q, self.r
        if mode is OffsetMode.EVEN_Q:
            col = q
            row = r + ((q + (q & 1)) // 2)
        elif mode is OffsetMode.ODD_Q:
            col = q
            row = r + ((q - (q & 1)) // 2)
        elif mode is OffsetMode.EVEN_R:
            col = q + ((r + (r & 1)) // 2)
            row = r
        elif mode is OffsetMode.ODD_R:
            col = q + ((r - (r & 1)) // 2)
            row = r
        else:  # pragma: no cover - defensive
            raise TypeError(f"Unsupported offset mode {mode!r}")
        return col, row

    @classmethod
    def from_offset(cls, col: int, row: int, mode: OffsetMode) -> Hex:
        """Create a hex from offset (row/column) coordinates."""
        if mode is OffsetMode.EVEN_Q:
            q = col
            r = row - ((col + (col & 1)) // 2)
        elif mode is OffsetMode.ODD_Q:
            q = col
            r = row - ((col - (col & 1)) // 2)
        elif mode is OffsetMode.EVEN_R:
            q = col - ((row + (row & 1)) // 2)
            r = row
        elif mode is OffsetMode.ODD_R:
            q = col - ((row - (row & 1)) // 2)
            r = row
        else:  # pragma: no cover - defensive
            raise TypeError(f"Unsupported offset mode {mode!r}")
        return cls(q, r)


@dataclass(frozen=True)
class FractionalHex:
    """Cube coordinates with floating point components."""

    q: float
    r: float
    s: float

    def __post_init__(self) -> None:
        total = self.q + self.r + self.s
        if abs(total) > 1e-6:
            raise ValueError(
                "fractional coordinates must satisfy q + r + s == 0 (within tolerance)"
            )

    def round(self) -> Hex:
        """Return the nearest Hex with integer coordinates."""
        qi = round(self.q)
        ri = round(self.r)
        si = round(self.s)

        q_diff = abs(qi - self.q)
        r_diff = abs(ri - self.r)
        s_diff = abs(si - self.s)

        if q_diff > r_diff and q_diff > s_diff:
            qi = -ri - si
        elif r_diff > s_diff:
            ri = -qi - si
        else:
            si = -qi - ri

        return Hex(int(qi), int(ri))


class HexDirection(IntEnum):
    """Six canonical movement directions around a hex."""

    EAST = 0
    NORTHEAST = 1
    NORTHWEST = 2
    WEST = 3
    SOUTHWEST = 4
    SOUTHEAST = 5

    @property
    def vector(self) -> Hex:
        return _HEX_DIRECTIONS[self.value]


class OffsetMode(Enum):
    """Supported offset coordinate systems."""

    EVEN_Q = "even-q"
    ODD_Q = "odd-q"
    EVEN_R = "even-r"
    ODD_R = "odd-r"


_HEX_DIRECTIONS: Tuple[Hex, ...] = (
    Hex(1, 0),  # EAST
    Hex(1, -1),  # NORTHEAST
    Hex(0, -1),  # NORTHWEST
    Hex(-1, 0),  # WEST
    Hex(-1, 1),  # SOUTHWEST
    Hex(0, 1),  # SOUTHEAST
)


def _vector_from_direction(direction: HexDirection | int) -> Hex:
    if isinstance(direction, HexDirection):
        return direction.vector
    index = int(direction) % 6
    return _HEX_DIRECTIONS[index]


def polygon(center: Hex, radius: int) -> List[Hex]:
    """Return all hexes inside a hexagon of the given radius."""
    return list(center.range(radius))


def spiral(center: Hex, radius: int) -> List[Hex]:
    """Return a spiral starting at the center up to the given radius."""
    cells: List[Hex] = [center]
    for r in range(1, radius + 1):
        cells.extend(center.ring(r))
    return cells


def rectangle(width: int, height: int, mode: OffsetMode = OffsetMode.EVEN_R) -> List[Hex]:
    """Generate a rectangular set of hexes in the chosen offset layout."""
    cells: List[Hex] = []
    for row in range(height):
        for col in range(width):
            cells.append(Hex.from_offset(col, row, mode))
    return cells
