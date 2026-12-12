"""Diagramas del Bloque 9 (funciones de Spark SQL)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def fechas(destino):
    """Conversiones entre texto, DATE y TIMESTAMP."""
    fig, ax = _lienzo(9, 3.4, (0, 20), (0, 8))
    _caja(ax, 0.3, 3.2, 4.6, 1.6, "STRING\n'15/01/2025 08:05'", GRIS, TEXTO, tam=8.5)
    _caja(ax, 7.7, 5.6, 4.6, 1.6, "TIMESTAMP\n2025-01-15 08:05:00", AZUL, tam=8.5)
    _caja(ax, 7.7, 0.8, 4.6, 1.6, "DATE\n2025-01-15", AQUA, tam=8.5)
    _caja(ax, 15.1, 3.2, 4.6, 1.6, "STRING\n'Wednesday, 15 Jan'", GRIS, TEXTO, tam=8.5)
    _flecha(ax, 5.0, 4.6, 7.6, 6.2, None)
    ax.text(0.3, 6.0, "to_timestamp(s,\n 'dd/MM/yyyy HH:mm')", fontsize=8, color=TEXTO_2)
    _flecha(ax, 5.0, 3.4, 7.6, 1.8, None)
    ax.text(0.3, 1.2, "to_date(s,\n 'dd/MM/yyyy HH:mm')", fontsize=8, color=TEXTO_2)
    _flecha(ax, 10.0, 5.5, 10.0, 2.5, None)
    ax.text(10.3, 3.9, "to_date(ts)", fontsize=8, color=TEXTO_2)
    _flecha(ax, 12.4, 6.2, 15.0, 4.6, None)
    ax.text(15.1, 6.0, "date_format(ts,\n 'EEEE, d MMM')", fontsize=8, color=TEXTO_2)
    _flecha(ax, 12.4, 1.6, 15.0, 3.4, None)
    ax.text(15.1, 1.4, "date_format(d, ...)", fontsize=8, color=TEXTO_2)
    ax.text(10, 7.7, "MM = mes · mm = minutos · HH = hora 0-23 · try_to_timestamp devuelve null si no encaja",
            ha="center", fontsize=8, color=NARANJA, fontweight="bold")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def orden_superior(destino):
    """transform, filter, exists y aggregate sobre un array."""
    fig, ax = _lienzo(9, 3.6, (0, 20), (0, 9))
    def arr(x, y, vals, color, tc="white"):
        for i, v in enumerate(vals):
            _caja(ax, x + i * 1.1, y, 1.0, 0.9, str(v), color, tc, tam=8.5)
    ax.text(2.3, 8.3, "arr", ha="center", fontsize=9, fontweight="bold", color=TEXTO)
    arr(0.6, 7.0, [3, 8, 1, 6], AZUL)
    filas = [("transform(arr, x -> x * 10)", [30, 80, 10, 60], VIOLETA),
             ("filter(arr, x -> x > 2)", [3, 8, 6], AQUA),
             ("exists(arr, x -> x > 7)", ["true"], NARANJA),
             ("aggregate(arr, 0, (acc, x) -> acc + x)", [18], GRIS)]
    for i, (txt, vals, c) in enumerate(filas):
        y = 5.4 - i * 1.5
        ax.text(3.2, y + 0.45, txt, fontsize=8.5, color=TEXTO, family="monospace", va="center")
        arr(14.2, y, vals, c, TEXTO if c == GRIS else "white")
        _flecha(ax, 13.2, y + 0.45, 14.1, y + 0.45)
    ax.text(10, 0.2, "Trabajan dentro de cada fila, sin explode ni groupBy", ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for n, fn in [("fechas", fechas), ("orden_superior", orden_superior)]:
        rutas[n] = carpeta / f"b09_{n}.png"; fn(rutas[n])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig09"))
