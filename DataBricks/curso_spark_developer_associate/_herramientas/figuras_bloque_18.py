"""Diagramas del Bloque 18 (Spark Connect y modos de despliegue)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def modos(destino):
    """Dónde corre el driver en modo client y en modo cluster."""
    fig, ax = _lienzo(9, 3.8, (0, 20), (0, 9))
    for x0, titulo, driver_fuera in [(0.2, "Modo client", True), (10.4, "Modo cluster", False)]:
        ax.text(x0 + 4.7, 8.5, titulo, ha="center", fontsize=10, color=TEXTO, weight="bold")
        ax.add_patch(plt.Rectangle((x0 + 3.4, 0.6), 5.9, 6.6, fill=False, ec=GRIS, lw=1.5, ls="--"))
        ax.text(x0 + 6.35, 6.7, "clúster", ha="center", fontsize=8, color=TEXTO_2)
        if driver_fuera:
            _caja(ax, x0, 3.2, 2.8, 1.8, "Driver\n(tu máquina)", AZUL, tam=8)
            _flecha(ax, x0 + 2.9, 3.6, x0 + 3.8, 2.4)
        else:
            _caja(ax, x0, 3.2, 2.8, 1.8, "spark-submit\n(tu máquina)", GRIS, TEXTO, tam=8)
            _flecha(ax, x0 + 2.9, 4.6, x0 + 3.8, 5.3)
            _flecha(ax, x0 + 6.35, 4.6, x0 + 6.35, 2.7)
            _caja(ax, x0 + 3.9, 4.7, 4.9, 1.4, "Driver (en el clúster)", AZUL, tam=8)
        for i in range(3):
            _caja(ax, x0 + 3.9 + i * 1.7, 1.0, 1.5, 1.6, f"Ej.\n{i + 1}", AQUA, tam=7.5)
    ax.text(10, 0.0, "local: driver y ejecutores en un solo proceso, sin gestor de clúster", ha="center",
            fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def connect(destino):
    """Arquitectura cliente-servidor de Spark Connect."""
    fig, ax = _lienzo(9, 3.0, (0, 20), (0, 7))
    _caja(ax, 0.3, 2.2, 5.2, 2.6, "Cliente\nPySpark ligero\n(notebook, IDE, app)", VIOLETA, tam=8.5)
    _caja(ax, 9.3, 2.2, 5.2, 2.6, "Servidor\nSpark Connect\n(driver)", AZUL, tam=8.5)
    _flecha(ax, 5.7, 4.2, 9.1, 4.2)
    ax.text(7.4, 4.6, "plan sin resolver (gRPC)", ha="center", fontsize=7.5, color=TEXTO_2)
    _flecha(ax, 9.1, 2.8, 5.7, 2.8)
    ax.text(7.4, 2.2, "resultados (Arrow)", ha="center", fontsize=7.5, color=TEXTO_2)
    for i in range(3):
        _caja(ax, 16.0, 0.6 + i * 2.0, 3.6, 1.6, f"Ejecutor {i + 1}", AQUA, tam=8)
        _flecha(ax, 14.6, 3.5, 15.9, 1.4 + i * 2.0)
    ax.text(10, 6.4, "sc://host:15002", ha="center", fontsize=9, color=NARANJA)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("modos", modos), ("connect", connect)]:
        rutas[k] = carpeta / f"b18_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig18"))
