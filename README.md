# libhex

Bibliothèque Python légère pour représenter et manipuler des cartes hexagonales.

## Installation

```bash
pip install .
```

## Concepts

- `Hex(q, r)` : coordonnée axiale avec utilitaires pour les voisins, la distance, les conversions cube et offset.
- `HexGrid` : dictionnaire spécialisé pour stocker des valeurs sur une grille hexagonale.
- `HexLayout` : conversions entre coordonnées hex et pixel (orientations pointue ou plate).

## Exemple rapide

```python
from libhex import Hex, HexDirection, HexGrid, HexLayout, POINTY

origin = Hex(0, 0)
print(origin.neighbors())

grid = HexGrid()
grid[origin] = "centre"
for neighbour in origin.neighbors():
    grid[neighbour] = "couronne"

layout = HexLayout(POINTY, size=(20.0, 20.0))
pixel = layout.hex_to_pixel(Hex(1, -1))
print(pixel)
```

## Aller plus loin

La bibliothèque suit la terminologie de [Red Blob Games](https://www.redblobgames.com/grids/hexagons/).
Vous pouvez générer des formes (spirale, hexagone, rectangle offset) via les fonctions du module `libhex.coordinates`.
