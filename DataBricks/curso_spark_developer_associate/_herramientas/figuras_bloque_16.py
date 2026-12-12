"""Diagramas del Bloque 16 (depuración)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def anatomia(destino):
    """Anatomía de un error de PySpark."""
    fig, ax = _lienzo(9, 3.6, (0, 20), (0, 9))
    _caja(ax, 0.3, 6.2, 13.0, 2.0, "Traceback de Python\nCell In[12], line 3 → tu código", AZUL, tam=8.5)
    _caja(ax, 0.3, 3.6, 13.0, 2.0, "[DIVIDE_BY_ZERO] Division by zero. Use `try_divide`...\nSQLSTATE: 22012",
          NARANJA, tam=8.5)
    _caja(ax, 0.3, 1.0, 13.0, 2.0, "at org.apache.spark.sql... (stack de la JVM)", GRIS, TEXTO, tam=8.5)
    notas = [(7.2, "1. ¿Dónde? Busca tu línea"), (4.6, "2. ¿Qué? Clase de error + SQLSTATE"),
             (2.0, "3. Casi siempre puedes ignorarlo")]
    for y, t in notas:
        _flecha(ax, 13.5, y, 14.2, y)
        ax.text(14.4, y, t, va="center", fontsize=8, color=TEXTO)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def biseccion(destino):
    """Dividir el pipeline para encontrar el primer paso que falla."""
    fig, ax = _lienzo(9, 2.6, (0, 20), (0, 6))
    pasos = [("filtrar", AQUA), ("añadir neto", AQUA), ("fecha", AQUA), ("col. errónea", NARANJA), ("agrupar", GRIS)]
    for i, (t, c) in enumerate(pasos):
        tc = TEXTO if c == GRIS else "white"
        _caja(ax, 0.3 + i * 4.0, 2.6, 3.3, 1.8, t, c, tc, tam=8)
        if i:
            _flecha(ax, 0.3 + i * 4.0 - 0.6, 3.5, 0.3 + i * 4.0 - 0.05, 3.5)
        ax.text(1.95 + i * 4.0, 1.9, ["✓", "✓", "✓", "✗ primer fallo", "sin probar"][i], ha="center", fontsize=8,
                color=TEXTO_2)
    ax.text(10, 0.9, "Tras cada paso: df.limit(1).collect() fuerza el análisis y la ejecución", ha="center",
            fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("anatomia", anatomia), ("biseccion", biseccion)]:
        rutas[k] = carpeta / f"b16_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig16"))
