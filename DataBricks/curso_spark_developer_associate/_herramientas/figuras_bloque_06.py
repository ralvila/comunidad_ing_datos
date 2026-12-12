"""Diagramas del Bloque 6 (transformaciones avanzadas)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo


def union(destino):
    fig, ax = _lienzo(9, 3.6, (0, 20), (0, 9))
    def tabla(x, y, cab, filas, color):
        for j, c in enumerate(cab):
            _caja(ax, x + j * 2.2, y, 2.1, 0.8, c, color, tam=7.5)
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                _caja(ax, x + j * 2.2, y - 0.9 * (i + 1), 2.1, 0.8, v, "#e9f1fb", TEXTO, tam=7.5)
    ax.text(2.3, 8.4, "A", ha="center", fontsize=9, color=TEXTO, fontweight="bold")
    tabla(0.2, 7.2, ["nombre", "apellido"], [["Ana", "Pérez"]], AZUL)
    ax.text(2.3, 5.2, "B (otro orden)", ha="center", fontsize=9, color=TEXTO, fontweight="bold")
    tabla(0.2, 4.0, ["apellido", "nombre"], [["Gómez", "Luis"]], VIOLETA)
    ax.text(9.5, 8.4, "A.union(B)  (por posición)", ha="center", fontsize=9, color=NARANJA, fontweight="bold")
    tabla(7.3, 7.2, ["nombre", "apellido"], [["Ana", "Pérez"], ["Gómez", "Luis"]], NARANJA)
    ax.text(9.5, 4.4, "¡Gómez quedó como nombre!", ha="center", fontsize=8, color=NARANJA)
    ax.text(16.6, 8.4, "A.unionByName(B)", ha="center", fontsize=9, color=AQUA, fontweight="bold")
    tabla(14.4, 7.2, ["nombre", "apellido"], [["Ana", "Pérez"], ["Luis", "Gómez"]], AQUA)
    ax.text(16.6, 4.4, "Correcto", ha="center", fontsize=8, color=AQUA)
    ax.text(10, 1.0, "union y unionByName conservan duplicados (UNION ALL). Para UNION de SQL: .distinct()",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def rollup_cube(destino):
    fig, ax = _lienzo(9, 2.8, (0, 20), (0, 6.5))
    cols = [("groupBy(a, b)", AZUL, ["(a, b)"]), ("rollup(a, b)", AQUA, ["(a, b)", "(a)", "( ) total"]),
            ("cube(a, b)", VIOLETA, ["(a, b)", "(a)", "(b)", "( ) total"])]
    for i, (t, c, items) in enumerate(cols):
        x = 0.4 + i * 6.6
        _caja(ax, x, 5.0, 6.0, 1.2, t, c, tam=9)
        for j, it in enumerate(items):
            _caja(ax, x + 0.8, 3.9 - j * 1.0, 4.4, 0.8, it, "#e9f1fb", TEXTO, tam=8)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for n, fn in [("union", union), ("rollup", rollup_cube)]:
        rutas[n] = carpeta / f"{n}.png"; fn(rutas[n])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig06"))
