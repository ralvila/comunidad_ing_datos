"""Diagramas del Bloque 7 (Auto Loader)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar,
                           lienzo, marco)


def arquitectura(destino):
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    marco(ax, 0.2, 3.0, 7.0, 7.4, "Carpeta / volumen")
    for i in range(3):
        caja(ax, 0.7, 7.8 - i * 1.6, 6.0, 1.2, f"archivo_{i + 1}.json", GRIS, TEXTO, tam=7.5)
    caja(ax, 0.7, 3.4, 6.0, 1.2, "archivo_4.json (nuevo)", AQUA, tam=7.5)
    caja(ax, 9.6, 6.6, 8.0, 2.0, "Descubrimiento\nlistado o eventos", NARANJA, tam=8.3)
    caja(ax, 9.6, 3.2, 8.0, 2.4, "cloudFiles\n(Auto Loader)", AZUL, tam=9)
    flecha(ax, 7.3, 6.0, 9.5, 7.6)
    flecha(ax, 13.6, 6.5, 13.6, 5.7)
    caja(ax, 21.0, 3.2, 8.6, 2.4, "Tabla Delta\n(bronce)", VIOLETA, tam=9)
    flecha(ax, 17.7, 4.4, 20.9, 4.4, "availableNow")
    caja(ax, 4.0, 0.2, 10.0, 1.8, "schemaLocation (_schemas)", AMARILLO, TEXTO, tam=8.2)
    caja(ax, 15.5, 0.2, 10.0, 1.8, "checkpoint (archivos procesados)", AMARILLO, TEXTO, tam=8.2)
    flecha(ax, 12.0, 3.1, 9.5, 2.1)
    flecha(ax, 15.2, 3.1, 18.5, 2.1)
    guardar(fig, destino)


def evolucion(destino):
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    caja(ax, 0.3, 4.4, 7.0, 2.4, "Llega una\ncolumna nueva", NARANJA, tam=9)
    modos = [("addNewColumns", "falla, actualiza el esquema;\nal reiniciar sigue con la columna", AZUL),
             ("rescue", "no falla, no evoluciona;\nlo nuevo va a _rescued_data", AQUA),
             ("failOnNewColumns", "falla y no actualiza:\nhay que intervenir", ROJO),
             ("none", "ignora la columna nueva", GRIS)]
    for i, (m, t, c) in enumerate(modos):
        y = 8.6 - i * 2.6
        caja(ax, 10.0, y, 6.4, 1.8, m, c, "white" if c != GRIS else TEXTO, tam=8.5)
        ax.text(17.0, y + 0.9, t, fontsize=8, va="center", color=TEXTO_2)
        flecha(ax, 7.4, 5.6, 9.9, y + 0.9)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("arquitectura", arquitectura), ("evolucion", evolucion)]:
        rutas[k] = carpeta / f"b07_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig07"))
