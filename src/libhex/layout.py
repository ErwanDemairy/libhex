"""Convert hex coordinates to cartesian space and back."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, List, Sequence, Tuple

from .coordinates import FractionalHex, Hex


@dataclass(frozen=True)
class Orientation:
    """Matrix coefficients for axial<->pixel conversion."""

    f0: float
    f1: float
    f2: float
    f3: float
    b0: float
    b1: float
    b2: float
    b3: float
    start_angle: float


POINTY = Orientation(
    f0=math.sqrt(3.0),
    f1=math.sqrt(3.0) / 2.0,
    f2=0.0,
    f3=3.0 / 2.0,
    b0=math.sqrt(3.0) / 3.0,
    b1=-1.0 / 3.0,
    b2=0.0,
    b3=2.0 / 3.0,
    start_angle=0.5,
)

FLAT = Orientation(
    f0=3.0 / 2.0,
    f1=0.0,
    f2=math.sqrt(3.0) / 2.0,
    f3=math.sqrt(3.0),
    b0=2.0 / 3.0,
    b1=0.0,
    b2=-1.0 / 3.0,
    b3=math.sqrt(3.0) / 3.0,
    start_angle=0.0,
)


@dataclass(frozen=True)
class HexLayout:
    """Represents the conversion between hex coordinates and screen-space."""

    orientation: Orientation
    size: Tuple[float, float]
    origin: Tuple[float, float] = (0.0, 0.0)

    def hex_to_pixel(self, hex_: Hex) -> Tuple[float, float]:
        """Convert a hex coordinate to a pixel coordinate."""
        o = self.orientation
        size_x, size_y = self.size
        x = (o.f0 * hex_.q + o.f1 * hex_.r) * size_x
        y = (o.f2 * hex_.q + o.f3 * hex_.r) * size_y
        return x + self.origin[0], y + self.origin[1]

    def pixel_to_hex(self, x: float, y: float) -> FractionalHex:
        """Convert a pixel coordinate to fractional hex coordinates."""
        o = self.orientation
        size_x, size_y = self.size
        px = (x - self.origin[0]) / size_x
        py = (y - self.origin[1]) / size_y
        q = o.b0 * px + o.b1 * py
        r = o.b2 * px + o.b3 * py
        return FractionalHex(q, r, -q - r)

    def nearest_hex(self, x: float, y: float) -> Hex:
        """Convert a pixel coordinate to the nearest hex cell."""
        return self.pixel_to_hex(x, y).round()

    def corner_offset(self, corner: int) -> Tuple[float, float]:
        """Return the offset from the center to the given corner."""
        angle = 2.0 * math.pi * (self.orientation.start_angle + corner) / 6.0
        return self.size[0] * math.cos(angle), self.size[1] * math.sin(angle)

    def polygon_corners(self, hex_: Hex) -> List[Tuple[float, float]]:
        """Return the six corners of the hex in pixel coordinates."""
        center_x, center_y = self.hex_to_pixel(hex_)
        return [
            (center_x + offset_x, center_y + offset_y)
            for offset_x, offset_y in map(self.corner_offset, range(6))
        ]
