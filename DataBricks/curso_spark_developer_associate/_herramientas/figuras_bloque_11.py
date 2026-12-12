"""Diagramas del Bloque 11 (Spark SQL)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def alcance(destino):
    """Alcance de vistas temporales, globales y tablas."""
    fig, ax = _lienzo(9, 3.8, (0, 20), (0, 9))
    ax.add_patch(plt.Rectangle((0.2, 0.3), 13.6, 8.2, fill=False, ec=GRIS, lw=1.5, ls="--"))
    ax.text(7.0, 8.0, "Aplicación Spark (un driver)", ha="center", fontsize=8.5, color=TEXTO_2)
    for i, nombre in enumerate(["SparkSession 1", "SparkSession 2"]):
        x = 0.7 + i * 6.6
        ax.add_patch(plt.Rectangle((x, 3.6), 6.0, 3.9, fill=False, ec=AZUL, lw=1.5))
        ax.text(x + 3.0, 7.0, nombre, ha="center", fontsize=8.5, color=AZUL, fontweight="bold")
        _caja(ax, x + 0.4, 4.0, 5.2, 1.4, "vista temporal\n(solo esta sesión)", AZUL, tam=8)
    _caja(ax, 1.1, 1.0, 11.8, 1.6, "global_temp.vista  (todas las sesiones de la aplicación)", VIOLETA, tam=8.5)
    _caja(ax, 14.6, 3.0, 5.0, 3.0, "Tabla / vista\npermanente\n(catálogo: persiste\nentre aplicaciones)", AQUA, tam=8)
    ax.text(17.1, 1.5, "Unity Catalog o\nmetastore", ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def tablas(destino):
    """DROP TABLE en tablas administradas y externas."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.0), dpi=200)
    for ax in (a1, a2):
        ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
    a1.set_title("Administrada (managed)", fontweight="bold", color=TEXTO, fontsize=10)
    _caja(a1, 0.5, 5.2, 4.0, 1.4, "metadatos", AZUL, tam=8.5)
    _caja(a1, 5.5, 5.2, 4.0, 1.4, "archivos de datos", AZUL, tam=8.5)
    a1.text(5, 3.6, "DROP TABLE", ha="center", fontsize=9, color=NARANJA, fontweight="bold", family="monospace")
    _caja(a1, 0.5, 1.2, 4.0, 1.4, "borrados", GRIS, TEXTO, tam=8.5)
    _caja(a1, 5.5, 1.2, 4.0, 1.4, "borrados", GRIS, TEXTO, tam=8.5)
    a2.set_title("Externa (LOCATION)", fontweight="bold", color=TEXTO, fontsize=10)
    _caja(a2, 0.5, 5.2, 4.0, 1.4, "metadatos", VIOLETA, tam=8.5)
    _caja(a2, 5.5, 5.2, 4.0, 1.4, "archivos de datos", AQUA, tam=8.5)
    a2.text(5, 3.6, "DROP TABLE", ha="center", fontsize=9, color=NARANJA, fontweight="bold", family="monospace")
    _caja(a2, 0.5, 1.2, 4.0, 1.4, "borrados", GRIS, TEXTO, tam=8.5)
    _caja(a2, 5.5, 1.2, 4.0, 1.4, "se conservan", AQUA, tam=8.5)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("alcance", alcance), ("tablas", tablas)]:
        rutas[k] = carpeta / f"b11_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig11"))
