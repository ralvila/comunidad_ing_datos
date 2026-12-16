"""Diagramas del Bloque 6 (Structured Streaming)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar,
                           lienzo, marco)


def modelo(destino):
    """Fuente → consulta incremental → destino, con checkpoint."""
    fig, ax = lienzo(9.5, 3.4, (0, 30), (0, 10))
    marco(ax, 0.2, 2.6, 7.2, 7.0, "Fuente (tabla sin fin)")
    for i in range(5):
        caja(ax, 0.7, 7.6 - i * 1.0, 6.2, 0.8, f"fila {i + 1}" if i < 4 else "...", AQUA if i >= 2 else GRIS,
             "white" if i >= 2 else TEXTO, tam=7.5)
    ax.text(3.8, 2.9, "nuevas →", fontsize=7.5, color=AQUA, ha="center")
    caja(ax, 10.5, 5.0, 8.5, 2.6, "Consulta incremental\nreadStream → writeStream", AZUL, tam=8.5)
    flecha(ax, 7.5, 6.3, 10.4, 6.3, "micro-lote")
    caja(ax, 22.0, 5.0, 7.6, 2.6, "Destino\n(tabla Delta)", VIOLETA, tam=9)
    flecha(ax, 19.1, 6.3, 21.9, 6.3)
    caja(ax, 10.5, 0.8, 8.5, 2.2, "Checkpoint\n(offsets, commits, estado)", AMARILLO, TEXTO, tam=8.5)
    flecha(ax, 14.75, 4.9, 14.75, 3.1)
    ax.text(25.8, 2.0, "checkpoint + Delta\n= exactly-once", ha="center", fontsize=8.3, color=TEXTO_2)
    guardar(fig, destino)


def triggers(destino):
    """Línea de tiempo de los triggers."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9))
    filas = [("processingTime=1 min", [(9, 1.8), (14, 1.8), (19, 1.8), (24, 1.8)], AZUL, "sigue viva"),
             ("availableNow=True", [(9, 1.8), (11.1, 1.8), (13.2, 1.8)], AQUA, "procesa todo y para"),
             ("once=True (obsoleto)", [(9, 4.5)], GRIS, "un solo lote y para")]
    for i, (t, lotes, c, nota) in enumerate(filas):
        y = 6.8 - i * 2.6
        ax.text(0.2, y + 0.6, t, fontsize=8.5, fontweight="bold", color=TEXTO, va="center")
        ax.plot([9, 29], [y + 0.6, y + 0.6], color=GRIS, lw=1)
        for x, w in lotes:
            caja(ax, x, y, w, 1.2, "", c, tam=6)
        ax.text(29.8, y + 1.6, nota, fontsize=7.8, color=TEXTO_2, va="center", ha="right")
    ax.text(17, 0.2, "tiempo →   (cada caja es un micro-lote)", ha="center", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def modos(destino):
    """Qué escribe cada modo de salida."""
    fig, ax = lienzo(9.5, 3.2, (0, 30), (0, 10))
    datos = [("append", ["web 1 (nueva)"], AQUA), ("complete", ["app 5", "tienda 9", "web 7"], AZUL),
             ("update", ["web 7 (cambió)"], NARANJA)]
    for i, (m, filas, c) in enumerate(datos):
        x = 0.4 + i * 10.0
        ax.text(x + 4.5, 9.2, m, ha="center", fontsize=10, fontweight="bold", color=c)
        for j, f in enumerate(filas):
            caja(ax, x, 6.8 - j * 1.9, 9.0, 1.5, f, c, tam=8.3)
    ax.text(5.0, 1.2, "solo filas nuevas\nque no cambiarán", ha="center", fontsize=8, color=TEXTO_2)
    ax.text(14.9, 1.2, "todo el resultado\n(reescrito)", ha="center", fontsize=8, color=TEXTO_2)
    ax.text(24.9, 1.2, "solo filas del resultado\nque cambiaron", ha="center", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("modelo", modelo), ("triggers", triggers), ("modos", modos)]:
        rutas[k] = carpeta / f"b06_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig06"))
