"""Diagramas del Bloque 14 (arquitectura de ejecución)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def catalyst(destino):
    """Fases de Catalyst."""
    fig, ax = _lienzo(9, 3.4, (0, 20), (0, 8))
    _caja(ax, 0.2, 5.0, 3.0, 1.8, "SQL /\nDataFrame", GRIS, TEXTO, tam=8)
    pasos = [("Plan lógico\nsin resolver", GRIS, TEXTO), ("Plan lógico\nanalizado", AZUL, "white"),
             ("Plan lógico\noptimizado", VIOLETA, "white"), ("Plan\nfísico", AQUA, "white")]
    for i, (t, c, tc) in enumerate(pasos):
        _caja(ax, 4.0 + i * 4.0, 5.0, 3.2, 1.8, t, c, tc, tam=8)
        _flecha(ax, 3.3 + i * 4.0, 5.9, 3.95 + i * 4.0, 5.9)
    etiquetas = ["", "Análisis\n(catálogo)", "Optimización\nlógica (reglas)", "Planificación\nfísica (costes)"]
    for i, e in enumerate(etiquetas):
        if e:
            ax.text(3.6 + i * 4.0, 3.9, e, ha="center", fontsize=7.5, color=TEXTO_2)
    _caja(ax, 16.0, 1.0, 3.2, 1.6, "Codegen /\nPhoton", NARANJA, tam=8)
    _flecha(ax, 17.6, 4.9, 17.6, 2.7)
    ax.text(7.6, 1.6, "AQE vuelve a optimizar el plan físico\ncon estadísticas reales de cada shuffle",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def particiones(destino):
    """repartition frente a coalesce."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.0), dpi=200)
    for ax, titulo in [(a1, "repartition(3): shuffle, reparto uniforme"), (a2, "coalesce(2): sin shuffle, junta vecinas")]:
        ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
        ax.set_title(titulo, fontsize=9, color=TEXTO, fontweight="bold")
        for i, alto in enumerate([1.6, 0.8, 2.2, 1.2]):
            ax.add_patch(plt.Rectangle((0.5 + i * 2.3, 5.0), 1.6, alto, color=AZUL))
    for j in range(3):
        a1.add_patch(plt.Rectangle((1.2 + j * 2.9, 0.8), 1.8, 1.45, color=AQUA))
    for i in range(4):
        for j in range(3):
            a1.plot([1.3 + i * 2.3, 2.1 + j * 2.9], [4.9, 2.3], color=GRIS, lw=0.8)
    a2.add_patch(plt.Rectangle((1.4, 0.8), 1.8, 2.4, color=VIOLETA))
    a2.add_patch(plt.Rectangle((6.0, 0.8), 1.8, 3.4, color=VIOLETA))
    for i, j in [(0, 0), (1, 0), (2, 1), (3, 1)]:
        a2.plot([1.3 + i * 2.3, 2.3 + j * 4.6], [4.9, 3.3 + j * 1.0], color=GRIS, lw=0.8)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("catalyst", catalyst), ("particiones", particiones)]:
        rutas[k] = carpeta / f"b14_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig14"))
