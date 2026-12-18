"""Diagramas del Bloque 9 (datos semiestructurados y funciones de orden superior)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar,
                           lienzo, marco)


def explode(destino):
    """Un pedido con un array de 3 ítems → explode → 3 filas."""
    fig, ax = lienzo(9.5, 3.4, (0, 30), (0, 10))
    marco(ax, 0.2, 2.2, 11.5, 6.6, "1 fila (pedido)")
    caja(ax, 0.7, 5.6, 3.2, 1.6, "id_pedido\n100001", AZUL, tam=8)
    caja(ax, 4.2, 5.6, 7.0, 1.6, "items: [ ]", NARANJA, tam=8.5)
    for i, t in enumerate(["{prod 24, cant 5}", "{prod 8, cant 3}", "{prod 35, cant 3}"]):
        caja(ax, 4.6, 4.4 - i * 1.0, 6.2, 0.8, t, AMARILLO, TEXTO, tam=7.5)
    flecha(ax, 11.9, 5.0, 15.6, 5.0, "explode(items)")
    marco(ax, 16.0, 2.2, 13.6, 6.6, "3 filas (una por ítem)")
    for i, t in enumerate(["{prod 24, cant 5}", "{prod 8, cant 3}", "{prod 35, cant 3}"]):
        y = 6.4 - i * 1.4
        caja(ax, 16.5, y, 3.6, 1.1, "100001", AZUL, tam=8)
        caja(ax, 20.4, y, 8.7, 1.1, "item = " + t, AMARILLO, TEXTO, tam=7.8)
    ax.text(15, 0.9, "explode_outer conserva las filas con array vacío o nulo (con item = NULL)",
            ha="center", fontsize=8.3, color=TEXTO_2)
    guardar(fig, destino)


def hof(destino):
    """transform, filter y aggregate sobre un array, sin explotarlo."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    caja(ax, 0.3, 4.6, 5.6, 1.8, "[5, -1, 3]", NARANJA, tam=10)
    filas = [("transform(a, x -> x * 2)", "[10, -2, 6]", AZUL, 8.6),
             ("filter(a, x -> x > 0)", "[5, 3]", AQUA, 5.5),
             ("aggregate(a, 0, (acc, x) -> acc + x)", "7", VIOLETA, 2.4)]
    for t, r, c, y in filas:
        flecha(ax, 6.0, 5.5, 9.4, y + 0.8)
        caja(ax, 9.5, y, 12.0, 1.6, t, c, tam=8.5)
        flecha(ax, 21.6, y + 0.8, 23.4, y + 0.8)
        caja(ax, 23.5, y, 6.0, 1.6, r, GRIS, TEXTO, tam=9.5)
    ax.text(15, 0.5, "exists(a, x -> x < 0) = true   ·   forall(a, x -> x > 0) = false",
            ha="center", fontsize=8.5, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    rutas = {"explode": carpeta / "b09_explode.png", "hof": carpeta / "b09_hof.png"}
    explode(rutas["explode"])
    hof(rutas["hof"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig09"))
