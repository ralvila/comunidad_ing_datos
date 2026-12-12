"""Diagramas del Bloque 5 (transformaciones básicas)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo


def mapa(destino):
    fig, ax = _lienzo(9, 4.2, (0, 20), (0, 10))
    grupos = [
        ("COLUMNAS", AZUL, ["select / selectExpr", "alias", "withColumn(s)", "withColumnRenamed", "cast / try_cast", "drop"]),
        ("FILAS", AQUA, ["filter = where", "isin / between", "like / rlike", "isNull / isNotNull", "sample", "limit"]),
        ("NULOS", VIOLETA, ["dropna(how, thresh,\n subset)", "fillna(valor | dict)", "na.replace", "coalesce / ifnull", "<=> (eqNullSafe)"]),
        ("WIDE (shuffle)", NARANJA, ["orderBy = sort", "distinct", "dropDuplicates", "describe / summary\n(agregación)"]),
    ]
    for i, (t, c, items) in enumerate(grupos):
        x = 0.2 + i * 5.0
        _caja(ax, x, 8.2, 4.6, 1.4, t, c, tam=9)
        for j, it in enumerate(items):
            ax.text(x + 2.3, 7.3 - j * 1.15, it, ha="center", va="center", fontsize=7.8, color=TEXTO,
                    family="DejaVu Sans Mono")
    ax.text(10, 0.2, "Las tres primeras columnas son transformaciones narrow; la última provoca shuffle",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"mapa": carpeta / "mapa.png"}
    mapa(rutas["mapa"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig05"))
