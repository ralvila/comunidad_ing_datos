"""Diagramas del Bloque 23 (permisos)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def cadena(destino):
    """USE CATALOG + USE SCHEMA + SELECT."""
    fig, ax = lienzo(9.5, 2.6, (0, 30), (0, 8))
    pasos = [("USE CATALOG\nen ventas", AZUL), ("USE SCHEMA\nen ventas.plata", AQUA),
             ("SELECT en la tabla\n(o heredado)", VIOLETA), ("Lee\nventas.plata.pedidos", AMARILLO)]
    for i, (t, c) in enumerate(pasos):
        x = 0.4 + i * 7.5
        caja(ax, x, 3.4, 6.4, 2.8, t, c, TEXTO if c == AMARILLO else "white", tam=8.2)
        if i:
            ax.text(x - 0.55, 4.6, "+" if i < 3 else "=", fontsize=16, color=TEXTO, ha="center", fontweight="bold")
    ax.text(15, 1.4, "Falta cualquiera de las tres → sin acceso (también para el dueño de la tabla)", ha="center",
            fontsize=8.2, color=ROJO)
    guardar(fig, destino)


def herencia(destino):
    """Un GRANT en el esquema cubre las tablas actuales y futuras."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9.5))
    caja(ax, 10.5, 7.0, 9.0, 1.8, "Catálogo ventas", AZUL, "white", tam=8.4)
    caja(ax, 10.5, 4.3, 9.0, 1.8, "Esquema ventas.oro\nGRANT SELECT TO finanzas", VIOLETA, "white", tam=8)
    flecha(ax, 15, 6.9, 15, 6.2)
    for i, (t, c) in enumerate([("ventas_diarias", AQUA), ("margen_mensual", AQUA), ("(tabla futura)", GRIS)]):
        x = 2 + i * 9.5
        caja(ax, x, 0.8, 7.5, 1.8, t + "\n✓ SELECT heredado", c, TEXTO if c == GRIS else "white", tam=7.6)
        flecha(ax, 15, 4.2, x + 3.75, 2.7)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {k: carpeta / f"b23_{k}.png" for k in ("cadena", "herencia")}
    cadena(rutas["cadena"])
    herencia(rutas["herencia"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig23"))
