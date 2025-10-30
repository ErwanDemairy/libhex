"""libhex - utilities for representing and manipulating hex grids."""

from __future__ import annotations

from .coordinates import (
    FractionalHex,
    Hex,
    HexDirection,
    OffsetMode,
    polygon,
    rectangle,
    spiral,
)
from .grid import HexGrid
from .layout import FLAT, POINTY, HexLayout, Orientation

__all__ = [
    "Hex",
    "FractionalHex",
    "HexDirection",
    "OffsetMode",
    "HexGrid",
    "HexLayout",
    "Orientation",
    "POINTY",
    "FLAT",
    "polygon",
    "rectangle",
    "spiral",
]

__version__ = "0.1.0"
