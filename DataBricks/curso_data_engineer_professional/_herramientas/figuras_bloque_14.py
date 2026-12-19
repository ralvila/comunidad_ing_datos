"""Diagramas del Bloque 14 (Lakeflow Jobs)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def dag(destino):
    """El job del bloque: If/else, For each y auditoría con ALL_DONE."""
    fig, ax = lienzo(9.5, 3.4, (0, 42), (0, 12))
    caja(ax, 0.3, 5.0, 5.6, 2.4, "ingestar\n(2 reintentos)", AZUL, tam=7.4)
    caja(ax, 7.3, 5.0, 5.0, 2.4, "validar\ntask value", AZUL, tam=7.4)
    caja(ax, 13.8, 5.0, 5.4, 2.4, "hay_datos\nIf/else", AMARILLO, tam=7.4)
    caja(ax, 21.6, 8.2, 7.6, 2.4, "por_ciudad\nFor each (×3)", VIOLETA, tam=7.4)
    caja(ax, 21.6, 1.8, 7.6, 2.4, "avisar_sin_datos", NARANJA, tam=7.4)
    caja(ax, 32.0, 5.0, 9.4, 2.4, "auditar\nrun_if = ALL_DONE", AQUA, tam=7.4)
    flecha(ax, 6.0, 6.2, 7.2, 6.2)
    flecha(ax, 12.4, 6.2, 13.7, 6.2)
    flecha(ax, 19.3, 6.6, 21.5, 9.4, "true")
    flecha(ax, 19.3, 5.8, 21.5, 3.0, "false")
    flecha(ax, 29.3, 9.4, 31.9, 6.6)
    flecha(ax, 29.3, 3.0, 31.9, 5.8)
    guardar(fig, destino)


def reparar(destino):
    """Qué vuelve a ejecutar un repair run."""
    fig, ax = lienzo(9.5, 2.4, (0, 42), (0, 8))
    for i, (t, c, tc) in enumerate([("ingestar\n✔ se conserva", GRIS, TEXTO), ("validar\n✔ se conserva", GRIS, TEXTO),
                                    ("por_ciudad\n✖ se repite", ROJO, "white"), ("auditar\n↻ depende: se repite", NARANJA, "white")]):
        caja(ax, 0.3 + i * 10.5, 2.6, 9.0, 2.8, t, c, tc, tam=7.6)
        if i < 3:
            flecha(ax, 9.4 + i * 10.5, 4.0, 10.7 + i * 10.5, 4.0)
    ax.text(0.3, 0.9, "Repair: mismas task values y resultados de lo exitoso; parámetros nuevos opcionales",
            fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b14_{n}.png" for n in ("dag", "reparar")}
    dag(rutas["dag"])
    reparar(rutas["reparar"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig14"))
