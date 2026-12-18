"""Diagramas del Bloque 13 (multi-hop)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, BRONCE, GRIS, NARANJA, ORO, PLATA, TEXTO, TEXTO_2, VIOLETA, caja,
                           flecha, guardar, lienzo)


def flujo(destino):
    """Archivos → bronce → plata → oro, con checkpoints, MERGE y CDF."""
    fig, ax = lienzo(9.5, 3.4, (0, 30), (0, 10))
    caja(ax, 0.2, 6.0, 4.6, 2.0, "Archivos\npedidos", GRIS, TEXTO, tam=8.5)
    caja(ax, 0.2, 2.2, 4.6, 2.0, "Archivos\nCDC clientes", GRIS, TEXTO, tam=8.5)
    caja(ax, 7.2, 6.0, 5.0, 2.0, "Bronce\npedidos", BRONCE, tam=8.5)
    caja(ax, 7.2, 2.2, 5.0, 2.0, "Bronce\nCDC", BRONCE, tam=8.5)
    caja(ax, 15.0, 6.0, 5.4, 2.0, "Plata pedidos\n(MERGE, CDF)", PLATA, TEXTO, tam=8.3)
    caja(ax, 15.0, 2.2, 5.4, 2.0, "Plata clientes\n(SCD 1, CDF)", PLATA, TEXTO, tam=8.3)
    caja(ax, 23.6, 4.1, 6.0, 2.0, "Oro\nventas", ORO, tam=9)
    for y in (7.0, 3.2):
        flecha(ax, 4.9, y, 7.1, y)
        flecha(ax, 12.3, y, 14.9, y)
    flecha(ax, 20.5, 7.0, 23.5, 5.6)
    flecha(ax, 20.5, 3.2, 23.5, 4.6)
    ax.text(6.0, 9.0, "readStream +\ncheckpoint", ha="center", fontsize=7.6, color=TEXTO_2)
    ax.text(13.6, 9.0, "foreachBatch\n+ MERGE", ha="center", fontsize=7.6, color=TEXTO_2)
    ax.text(22.0, 8.8, "recalcular\no CDF", ha="center", fontsize=7.6, color=TEXTO_2)
    ax.text(15, 0.4, "cada salto: availableNow, idempotente y con su propio checkpoint", ha="center", fontsize=8.2,
            color=TEXTO_2)
    guardar(fig, destino)


def scd(destino):
    """SCD 1 frente a SCD 2 para el mismo cliente."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9))
    ax.text(0.3, 8.2, "Cambios: email a@x (sec 1) → b@x (sec 5) → c@x (sec 9)", fontsize=8.5, color=TEXTO)
    ax.text(3.5, 6.6, "SCD tipo 1", fontsize=9, fontweight="bold", color=AZUL, ha="center")
    caja(ax, 0.3, 4.6, 6.6, 1.4, "id 7 · c@x", AZUL, tam=8.5)
    ax.text(3.6, 3.6, "solo el último valor", fontsize=7.8, color=TEXTO_2, ha="center")
    ax.text(19.5, 6.6, "SCD tipo 2", fontsize=9, fontweight="bold", color=VIOLETA, ha="center")
    filas = [("id 7 · a@x · desde sec 1 · hasta sec 5 · actual: no", GRIS, TEXTO),
             ("id 7 · b@x · desde sec 5 · hasta sec 9 · actual: no", GRIS, TEXTO),
             ("id 7 · c@x · desde sec 9 · hasta NULL · actual: sí", VIOLETA, "white")]
    for i, (t, c, tc) in enumerate(filas):
        caja(ax, 10.0, 4.8 - i * 1.6, 19.6, 1.3, t, c, tc, tam=7.8)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"flujo": carpeta / "b13_flujo.png", "scd": carpeta / "b13_scd.png"}
    flujo(rutas["flujo"])
    scd(rutas["scd"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig13"))
