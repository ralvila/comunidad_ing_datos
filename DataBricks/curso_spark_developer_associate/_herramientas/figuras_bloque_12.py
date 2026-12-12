"""Diagramas del Bloque 12 (UDF, Pandas UDF y Arrow)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def viaje(destino):
    """Viaje de los datos: UDF fila a fila frente a Pandas UDF por lotes con Arrow."""
    fig, ax = _lienzo(9, 4.2, (0, 20), (0, 10))
    for y, titulo, color, paquete in [(6.2, "UDF de Python", NARANJA, "fila a fila\n(pickle)"),
                                      (1.4, "Pandas UDF", AQUA, "lotes columnares\n(Arrow)")]:
        ax.text(0.3, y + 2.7, titulo, fontsize=9.5, fontweight="bold", color=TEXTO)
        _caja(ax, 0.3, y, 5.2, 2.2, "Ejecutor\n(JVM / Photon)", AZUL, tam=8.5)
        _caja(ax, 14.5, y, 5.2, 2.2, "Proceso de\nPython", VIOLETA, tam=8.5)
        _caja(ax, 7.4, y + 0.3, 5.2, 1.6, paquete, color, tam=8)
        _flecha(ax, 5.6, y + 1.5, 7.3, y + 1.5)
        _flecha(ax, 12.7, y + 1.5, 14.4, y + 1.5)
        _flecha(ax, 14.4, y + 0.05, 5.6, y + 0.05)
    ax.text(10, 5.3, "Arrow evita convertir cada valor: menos serialización, código vectorizado con pandas",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def preferencia(destino):
    """Escalera de preferencia: de nativo a UDF de Python."""
    fig, ax = _lienzo(9, 3.0, (0, 20), (0, 6.5))
    pasos = [("Función nativa\nF.* / SQL", AQUA), ("Función SQL\nCREATE FUNCTION", AZUL),
             ("Pandas UDF\n(Arrow)", VIOLETA), ("UDF de Python\nfila a fila", NARANJA)]
    for i, (t, c) in enumerate(pasos):
        x = 0.3 + i * 5.0
        _caja(ax, x, 1.0 + i * 0.9, 4.4, 2.0, t, c, tam=8.5)
    _flecha(ax, 0.5, 0.5, 19.5, 0.5)
    ax.text(10, -0.2, "más lento y opaco para Catalyst  →", ha="center", fontsize=8, color=TEXTO_2)
    ax.set_ylim(-0.8, 6.5)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("viaje", viaje), ("preferencia", preferencia)]:
        rutas[k] = carpeta / f"b12_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig12"))
