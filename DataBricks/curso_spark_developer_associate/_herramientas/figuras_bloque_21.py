"""Diagramas del Bloque 21 (buenas prácticas)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def capas(destino):
    """Separar lectura, transformación y escritura."""
    fig, ax = _lienzo(9, 2.8, (0, 20), (0, 6.5))
    _caja(ax, 0.3, 3.2, 4.2, 1.8, "config\n(rutas, tablas,\numbrales)", GRIS, TEXTO, tam=7.5)
    _caja(ax, 5.3, 3.2, 3.6, 1.8, "lectura.py\nleer_ventas()", AZUL, tam=8)
    _caja(ax, 9.7, 3.2, 4.6, 1.8, "transformaciones.py\nfunciones puras\nDataFrame → DataFrame", VIOLETA, tam=7)
    _caja(ax, 15.1, 3.2, 4.4, 1.8, "escritura.py\nescribir_resumen()", AZUL, tam=8)
    for x0, x1 in [(4.6, 5.2), (9.0, 9.6), (14.4, 15.0)]:
        _flecha(ax, x0, 4.1, x1, 4.1)
    _caja(ax, 9.7, 0.6, 4.6, 1.4, "tests/\ndatos pequeños", AQUA, tam=8)
    _flecha(ax, 12.0, 2.05, 12.0, 3.1)
    ax.text(10, 6.0, "El notebook del Job solo orquesta: lee la config y llama a las funciones", ha="center",
            fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def transform(destino):
    """Encadenar transformaciones con DataFrame.transform."""
    fig, ax = _lienzo(9, 2.2, (0, 20), (0, 5))
    pasos = [("ventas", GRIS), ("limpiar", VIOLETA), ("con_importe", VIOLETA), ("solo_canal('web')", VIOLETA),
             ("resumir_por('mes')", NARANJA)]
    for i, (t, c) in enumerate(pasos):
        _caja(ax, 0.2 + i * 4.0, 1.8, 3.5, 1.5, t, c, TEXTO if c == GRIS else "white", tam=7.5)
        if i:
            _flecha(ax, 0.2 + i * 4.0 - 0.45, 2.55, 0.2 + i * 4.0 - 0.05, 2.55)
    ax.text(10, 0.6, "ventas.transform(limpiar).transform(con_importe).transform(solo_canal('web'))...",
            ha="center", fontsize=8, color=TEXTO, family="monospace")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("capas", capas), ("transform", transform)]:
        rutas[k] = carpeta / f"b21_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig21"))
