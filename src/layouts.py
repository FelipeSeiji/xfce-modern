"""Grade de 12 × 6 unidades, compartilhada pelo menu e pela barra superior."""

layouts = [
    ("Duas metades", [(0, 0, 6, 6), (6, 0, 6, 6)]),
    ("Lateral direita", [(0, 0, 8, 6), (8, 0, 4, 6)]),
    ("Lateral esquerda", [(0, 0, 4, 6), (4, 0, 8, 6)]),
    ("Três colunas", [(i, 0, 4, 6) for i in (0, 4, 8)]),
    ("Principal e duas", [(0, 0, 6, 6), (6, 0, 6, 3), (6, 3, 6, 3)]),
    ("Quatro partes", [(i, j, 6, 3) for j in (0, 3) for i in (0, 6)]),
]


def bounds(area, rect):
    """Arredonda bordas compartilhadas sem deixar faixas entre as janelas."""
    col, row, width, height = rect
    x = area.width * col // 12
    y = area.height * row // 6
    right = area.width * (col + width) // 12
    bottom = area.height * (row + height) // 6
    return area.x + x, area.y + y, right - x, bottom - y
