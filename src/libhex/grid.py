"""In-memory storage helpers for values mapped to hex coordinates."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping, MutableMapping
from typing import Dict, Generic, ItemsView, List, Optional, Tuple, TypeVar, ValuesView

from .coordinates import Hex, HexDirection

T = TypeVar("T")


class HexGrid(Generic[T]):
    """Mutable mapping that uses :class:`~libhex.coordinates.Hex` keys."""

    def __init__(
        self,
        initial: Optional[Mapping[Hex, T]] = None,
        *,
        default_factory: Callable[[Hex], T] | None = None,
    ) -> None:
        """
        Args:
            initial: Optional mapping used to pre-populate the grid.
            default_factory: Callable to lazily create missing values when accessed
                with ``grid[coord]``. Leave ``None`` to raise ``KeyError`` instead.
        """
        self._cells: Dict[Hex, T] = dict(initial or {})
        self._default_factory = default_factory

    def copy(self) -> "HexGrid[T]":
        return HexGrid(self._cells, default_factory=self._default_factory)

    def __len__(self) -> int:
        return len(self._cells)

    def __contains__(self, coord: Hex) -> bool:
        return coord in self._cells

    def __getitem__(self, coord: Hex) -> T:
        if coord in self._cells:
            return self._cells[coord]
        if self._default_factory is None:
            raise KeyError(coord)
        value = self._default_factory(coord)
        self._cells[coord] = value
        return value

    def __setitem__(self, coord: Hex, value: T) -> None:
        self._cells[coord] = value

    def __delitem__(self, coord: Hex) -> None:
        del self._cells[coord]

    def get(self, coord: Hex, default: Optional[T] = None) -> Optional[T]:
        return self._cells.get(coord, default)

    def pop(self, coord: Hex) -> T:
        return self._cells.pop(coord)

    def clear(self) -> None:
        self._cells.clear()

    def items(self) -> ItemsView[Hex, T]:
        return self._cells.items()

    def values(self) -> ValuesView[T]:
        return self._cells.values()

    def coords(self) -> Iterator[Hex]:
        return iter(self._cells.keys())

    def neighbors(self, coord: Hex, *, include_empty: bool = False) -> Iterator[Tuple[Hex, Optional[T]]]:
        """Iterate over neighbours, optionally returning missing cells as ``None``."""
        for direction in HexDirection:
            neighbour = coord.neighbor(direction)
            if neighbour in self._cells:
                yield neighbour, self._cells[neighbour]
            elif include_empty:
                yield neighbour, None

    def fill(self, coords: Iterable[Hex], value: T) -> None:
        """Assign the provided value to every coordinate."""
        for coord in coords:
            self._cells[coord] = value

    def setdefault(self, coord: Hex, default: T) -> T:
        return self._cells.setdefault(coord, default)

    def update(self, mapping: Mapping[Hex, T] | Iterable[Tuple[Hex, T]]) -> None:
        self._cells.update(mapping)

    def grow(self, coord: Hex, value_factory: Callable[[Hex], T], radius: int = 1) -> None:
        """Populate neighbours within the given radius using ``value_factory``."""
        for hex_ in coord.range(radius):
            if hex_ not in self._cells:
                self._cells[hex_] = value_factory(hex_)

    def to_dict(self) -> Dict[Hex, T]:
        return dict(self._cells)

    @classmethod
    def from_iterable(cls, items: Iterable[Tuple[Hex, T]]) -> "HexGrid[T]":
        return cls(dict(items))
