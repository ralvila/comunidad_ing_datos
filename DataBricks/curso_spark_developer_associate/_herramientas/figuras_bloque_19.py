"""Diagramas del Bloque 19 (Pandas API on Spark)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def conversiones(destino):
    """Conversiones entre pandas, pandas-on-Spark y Spark DataFrame."""
    fig, ax = _lienzo(9, 3.0, (0, 20), (0, 7))
    _caja(ax, 0.3, 2.4, 4.4, 2.2, "pandas\n(driver, memoria)", GRIS, TEXTO, tam=9)
    _caja(ax, 7.8, 2.4, 4.4, 2.2, "pandas-on-Spark\n(distribuido + índice)", VIOLETA, tam=8)
    _caja(ax, 15.3, 2.4, 4.4, 2.2, "Spark DataFrame\n(distribuido)", AZUL, tam=9)
    _flecha(ax, 4.9, 4.1, 7.6, 4.1)
    ax.text(6.25, 4.5, "ps.from_pandas", ha="center", fontsize=7.5, color=TEXTO_2)
    _flecha(ax, 7.6, 2.9, 4.9, 2.9)
    ax.text(6.25, 2.2, "to_pandas()", ha="center", fontsize=7.5, color=NARANJA)
    _flecha(ax, 12.4, 4.1, 15.1, 4.1)
    ax.text(13.75, 4.5, "to_spark(index_col)", ha="center", fontsize=7.5, color=TEXTO_2)
    _flecha(ax, 15.1, 2.9, 12.4, 2.9)
    ax.text(13.75, 2.2, "pandas_api(index_col)", ha="center", fontsize=7.5, color=TEXTO_2)
    ax.text(10, 0.6, "to_pandas() trae TODOS los datos al driver: solo con resultados pequeños", ha="center",
            fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def indices(destino):
    """Tipos de índice por defecto."""
    fig, ax = _lienzo(9, 2.8, (0, 20), (0, 6.5))
    datos = [("sequence", "0 1 2 3 4 5", "todo pasa por 1 partición", NARANJA),
             ("distributed-sequence", "0 1 2 3 4 5", "por defecto, 2 pasadas", AQUA),
             ("distributed", "0 1 2 | 8589934592 ...", "rápido, con saltos", AZUL)]
    for i, (n, v, nota, c) in enumerate(datos):
        x = 0.3 + i * 6.6
        _caja(ax, x, 3.4, 6.0, 1.6, n, c, tam=8.5)
        ax.text(x + 3.0, 2.6, v, ha="center", fontsize=8, color=TEXTO, family="monospace")
        ax.text(x + 3.0, 1.8, nota, ha="center", fontsize=7.5, color=TEXTO_2)
    ax.text(10, 0.6, "Mejor: index_col=\"id\" (usa una columna existente, sin coste extra)", ha="center",
            fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("conversiones", conversiones), ("indices", indices)]:
        rutas[k] = carpeta / f"b19_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig19"))
