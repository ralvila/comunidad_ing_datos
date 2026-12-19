"""Diagramas del Bloque 11 (expectations, cuarentena y event log)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, BRONCE, GRIS, PLATA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def acciones(destino):
    """Qué pasa con una fila que no cumple según la acción de la expectation."""
    fig, ax = lienzo(9.5, 3.4, (0, 34), (0, 11))
    caja(ax, 0.3, 4.0, 6.5, 3.0, "Fila que\nno cumple", GRIS, TEXTO, tam=8.5)
    filas = [("expect", "se escribe + métrica", AMARILLO, 8.4), ("expect_or_drop", "se descarta + métrica", AZUL, 5.0),
             ("expect_or_fail", "la actualización falla", ROJO, 1.6)]
    for nombre, efecto, color, y in filas:
        flecha(ax, 6.9, 5.5, 10.4, y + 1.0)
        caja(ax, 10.5, y, 9.0, 2.0, nombre, color, tam=8.5)
        ax.text(20.3, y + 1.0, efecto, fontsize=8.2, color=TEXTO, va="center")
    guardar(fig, destino)


def cuarentena(destino):
    """Bronce se reparte entre plata y cuarentena con las mismas reglas."""
    fig, ax = lienzo(9.5, 3.2, (0, 34), (0, 10))
    caja(ax, 0.3, 3.6, 7.0, 2.8, "Bronce\n40 pedidos", BRONCE, tam=8.5)
    caja(ax, 13.0, 6.2, 9.0, 2.6, "Plata\nTODAS las reglas", PLATA, tam=8.5)
    caja(ax, 13.0, 1.2, 9.0, 2.6, "Cuarentena\nNOT (reglas) + motivo", VIOLETA, tam=8.5)
    flecha(ax, 7.4, 5.4, 12.9, 7.5, "32")
    flecha(ax, 7.4, 4.6, 12.9, 2.5, "8")
    caja(ax, 25.0, 6.2, 8.5, 2.6, "Oro / MV", AQUA, tam=8.5)
    flecha(ax, 22.1, 7.5, 24.9, 7.5)
    ax.text(22.6, 2.3, "corregir y\nreenviar", fontsize=7.8, color=TEXTO_2, va="center")
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b11_{n}.png" for n in ("acciones", "cuarentena")}
    acciones(rutas["acciones"])
    cuarentena(rutas["cuarentena"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig11"))
