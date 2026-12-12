"""Diagramas del Bloque 10 (window functions)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def groupby_vs_ventana(destino):
    fig, ax = _lienzo(9, 3.4, (0, 20), (0, 8))
    filas = [("A", 90), ("A", 85), ("A", 70), ("B", 95), ("B", 80)]
    ax.text(2.6, 7.5, "Datos", ha="center", fontsize=9, fontweight="bold", color=TEXTO)
    for i, (g, n) in enumerate(filas):
        c = AZUL if g == "A" else VIOLETA
        _caja(ax, 0.6, 6.3 - i * 1.1, 1.8, 0.9, g, c, tam=8)
        _caja(ax, 2.5, 6.3 - i * 1.1, 1.8, 0.9, str(n), c, tam=8)
    ax.text(9.2, 7.5, "groupBy(\"g\").avg(\"n\")", ha="center", fontsize=8.5, fontweight="bold", color=TEXTO,
            family="monospace")
    _caja(ax, 7.4, 5.2, 1.8, 0.9, "A", AZUL, tam=8); _caja(ax, 9.3, 5.2, 1.8, 0.9, "81.7", AZUL, tam=8)
    _caja(ax, 7.4, 4.1, 1.8, 0.9, "B", VIOLETA, tam=8); _caja(ax, 9.3, 4.1, 1.8, 0.9, "87.5", VIOLETA, tam=8)
    ax.text(9.2, 2.9, "5 filas → 2 filas", ha="center", fontsize=8, color=TEXTO_2)
    ax.text(16.3, 7.5, "avg(\"n\").over(partitionBy(\"g\"))", ha="center", fontsize=8.5, fontweight="bold",
            color=TEXTO, family="monospace")
    prom = {"A": "81.7", "B": "87.5"}
    for i, (g, n) in enumerate(filas):
        c = AZUL if g == "A" else VIOLETA
        _caja(ax, 13.5, 6.3 - i * 1.1, 1.8, 0.9, g, c, tam=8)
        _caja(ax, 15.4, 6.3 - i * 1.1, 1.8, 0.9, str(n), c, tam=8)
        _caja(ax, 17.3, 6.3 - i * 1.1, 1.8, 0.9, prom[g], NARANJA, tam=8)
    ax.text(16.3, 0.5, "5 filas → 5 filas (+ columna)", ha="center", fontsize=8, color=TEXTO_2)
    _flecha(ax, 4.6, 4.5, 7.2, 4.9)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def marcos(destino):
    fig, ax = _lienzo(9, 3.6, (0, 20), (0, 9))
    n = 9; actual = 5
    ax.text(10, 8.5, "Filas de una partición ordenadas; la naranja es la fila actual", ha="center", fontsize=8.5,
            color=TEXTO_2)
    def fila(y, desde, hasta, titulo):
        ax.text(0.2, y + 0.4, titulo, fontsize=8, color=TEXTO, family="monospace", va="center")
        for i in range(n):
            if i == actual:
                c, tc = NARANJA, "white"
            elif desde <= i <= hasta:
                c, tc = AQUA, "white"
            else:
                c, tc = GRIS, TEXTO
            _caja(ax, 8.6 + i * 1.25, y, 1.1, 0.8, str(i + 1), c, tc, tam=8)
    fila(6.6, 0, actual, "rowsBetween(unboundedPreceding, 0)")
    fila(5.0, actual - 2, actual, "rowsBetween(-2, 0)")
    fila(3.4, actual - 1, actual + 1, "rowsBetween(-1, 1)")
    fila(1.8, 0, n - 1, "sin orderBy (toda la partición)")
    ax.text(10, 0.5, "Con orderBy y sin marco: RANGE desde el inicio hasta la fila actual (acumulado, empates incluidos)",
            ha="center", fontsize=8, color=NARANJA, fontweight="bold")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("ventana", groupby_vs_ventana), ("marcos", marcos)]:
        rutas[k] = carpeta / f"b10_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig10"))
