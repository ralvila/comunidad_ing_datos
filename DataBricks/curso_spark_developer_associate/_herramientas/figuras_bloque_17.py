"""Diagramas del Bloque 17 (Structured Streaming)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def tabla_ilimitada(destino):
    """El flujo como una tabla que crece y se procesa en micro-lotes."""
    fig, ax = _lienzo(9, 3.4, (0, 20), (0, 8))
    _caja(ax, 0.2, 3.0, 3.4, 2.0, "Fuente\narchivos, Kafka,\ntabla Delta", GRIS, TEXTO, tam=8)
    colores = [AQUA, AQUA, AZUL]
    for i, c in enumerate(colores):
        _caja(ax, 4.6, 1.2 + i * 1.9, 3.6, 1.6, f"lote {i}\n(filas nuevas)" if i < 2 else "lote 2\n(llega ahora)",
              c, tam=8)
    ax.text(6.4, 7.3, "tabla de entrada\n(no deja de crecer)", ha="center", fontsize=8, color=TEXTO_2)
    _flecha(ax, 3.7, 4.0, 4.5, 4.0)
    _caja(ax, 9.4, 3.0, 3.6, 2.0, "consulta\n(DataFrame API)", VIOLETA, tam=8.5)
    _flecha(ax, 8.3, 4.0, 9.3, 4.0)
    _caja(ax, 14.0, 3.0, 2.6, 2.0, "resultado", NARANJA, tam=8.5)
    _flecha(ax, 13.1, 4.0, 13.9, 4.0)
    _caja(ax, 17.4, 3.0, 2.4, 2.0, "sink", GRIS, TEXTO, tam=8.5)
    _flecha(ax, 16.7, 4.0, 17.3, 4.0)
    ax.text(10, 0.4, "Checkpoint: offsets leídos + commits + estado  →  reiniciar continúa donde se quedó",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def watermark(destino):
    """Ventanas fijas, watermark y datos atrasados."""
    fig, ax = _lienzo(9, 3.2, (0, 20), (0, 7))
    for i in range(5):
        c = GRIS if i < 3 else AQUA
        tc = TEXTO if i < 3 else "white"
        _caja(ax, 0.5 + i * 3.6, 3.2, 3.3, 1.6, f"ventana {i + 1}\n" + ("cerrada" if i < 3 else "abierta"), c, tc,
              tam=8)
    ax.plot([11.3, 11.3], [1.6, 5.6], color=NARANJA, lw=2)
    ax.text(11.3, 6.0, "watermark = máx. tiempo visto − retraso", ha="center", fontsize=8, color=TEXTO)
    ax.plot([17.0, 17.0], [2.8, 5.2], color=AZUL, lw=2, ls="--")
    ax.text(17.0, 5.5, "máx. tiempo\nvisto", ha="center", fontsize=7.5, color=TEXTO_2)
    ax.text(5.4, 1.9, "evento atrasado aquí → se descarta", ha="center", fontsize=8, color=TEXTO_2)
    ax.text(14.9, 1.9, "atrasado aquí → aún se cuenta", ha="center", fontsize=8, color=TEXTO_2)
    ax.text(10, 0.5, "tiempo del evento →", ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("tabla", tabla_ilimitada), ("watermark", watermark)]:
        rutas[k] = carpeta / f"b17_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig17"))
