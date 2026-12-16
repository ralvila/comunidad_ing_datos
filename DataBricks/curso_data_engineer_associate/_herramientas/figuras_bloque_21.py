"""Diagramas del Bloque 21 (optimización)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def skipping(destino):
    """Archivos con rangos de fecha: agrupados por mes frente a mezclados."""
    fig, ax = lienzo(9.5, 3.2, (0, 30), (0, 10))
    meses = "ene feb mar abr may jun jul ago sep oct nov dic".split()
    for fila, (y, titulo, rangos) in enumerate([(6.2, "Agrupados por fecha: WHERE fecha = '15-mar' lee 1 archivo",
                                                [(m, m) for m in meses]),
                                               (1.4, "Mezclados: el mismo filtro lee los 12",
                                                [("ene", "dic")] * 12)]):
        ax.text(0.3, y + 2.5, titulo, fontsize=8.4, color=TEXTO, fontweight="bold")
        for i, (a, b) in enumerate(rangos):
            leido = (a == "mar") or fila == 1
            c = NARANJA if leido else GRIS
            caja(ax, 0.3 + i * 2.45, y, 2.2, 2.0, f"{a}" if a == b else f"{a}–{b}", c,
                 "white" if leido else TEXTO, tam=6.6)
    guardar(fig, destino)


def estrategias(destino):
    """Particiones, Z-ORDER y liquid clustering."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9))
    datos = [("Particiones", "carpeta por valor\nrígidas · baja cardinalidad\n> 1 TB", ROJO),
             ("Z-ORDER", "OPTIMIZE ZORDER BY\nno incremental\nmétodo anterior", AMARILLO),
             ("Liquid clustering", "CLUSTER BY / AUTO\nincremental · claves\ncambiables", AQUA)]
    for i, (t, d, c) in enumerate(datos):
        x = 0.5 + i * 10
        caja(ax, x, 5.4, 9.0, 2.2, t, c, TEXTO if c == AMARILLO else "white", tam=9)
        ax.text(x + 4.5, 3.4, d, ha="center", va="center", fontsize=7.8, color=TEXTO_2)
    ax.text(15, 0.6, "recomendado hoy: liquid clustering + optimización predictiva", ha="center", fontsize=8.4,
            color=AZUL, fontweight="bold")
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b21_{n}.png" for n in ("skipping", "estrategias")}
    skipping(rutas["skipping"])
    estrategias(rutas["estrategias"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig21"))
