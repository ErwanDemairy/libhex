"""Exemple rapide d'utilisation de la bibliothèque libhex."""

from libhex import Hex, HexDirection, HexGrid, HexLayout, POINTY


def main() -> None:
    origin = Hex(0, 0)
    neighbours = origin.neighbors()
    print("Voisins de l'origine :", neighbours)

    grid = HexGrid()
    grid[origin] = "centre"
    for neighbour in neighbours:
        grid[neighbour] = "couronne"
    print("Contenu de la grille :", list(grid.items()))

    layout = HexLayout(POINTY, size=(20.0, 20.0))
    pixel = layout.hex_to_pixel(Hex(1, -1))
    print("Position pixel de Hex(1, -1) :", pixel)


if __name__ == "__main__":
    main()
