import math

import pytest

from libhex import FLAT, Hex, HexDirection, HexLayout, POINTY


def test_distance_and_neighbors():
    origin = Hex(0, 0)
    neighbours = origin.neighbors()

    assert len(neighbours) == 6
    assert all(origin.distance(n) == 1 for n in neighbours)


@pytest.mark.parametrize("direction", list(HexDirection))
def test_neighbor_roundtrip(direction):
    origin = Hex(2, -1)
    neighbour = origin.neighbor(direction)
    assert neighbour.distance(origin) == 1


@pytest.mark.parametrize("layout", [POINTY, FLAT])
def test_layout_roundtrip(layout):
    hex_ = Hex(3, -2)
    hex_layout = HexLayout(layout, size=(10.0, 10.0))

    x, y = hex_layout.hex_to_pixel(hex_)
    rounded = hex_layout.pixel_to_hex(x, y).round()

    assert rounded == hex_
