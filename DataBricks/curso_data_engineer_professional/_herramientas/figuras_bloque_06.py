"""Diagramas del Bloque 6 (ventanas, joins y agregaciones)."""
from pathlib import Path

from matplotlib.patches import Circle

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, PLATA, TEXTO, TEXTO_2, VIOLETA, caja, guardar, lienzo


def joins(destino):
    """Qué devuelve cada tipo de join (diagramas de conjuntos)."""
    fig, ax = lienzo(9.5, 2.9, (0, 36), (0, 9))
    tipos = [("INNER", (False, True, False)), ("LEFT", (True, True, False)), ("FULL", (True, True, True)),
             ("LEFT SEMI", (False, True, False)), ("LEFT ANTI", (True, False, False))]
    for i, (nombre, (izq, centro, der)) in enumerate(tipos):
        cx = 3.6 + i * 7.2
        L, R = (cx - 1.1, 4.8), (cx + 1.1, 4.8)
        if izq:
            ax.add_patch(Circle(L, 2.0, facecolor=AZUL, alpha=0.45, lw=0))
        if der:
            ax.add_patch(Circle(R, 2.0, facecolor=AZUL, alpha=0.45, lw=0))
        borde_izq = Circle(L, 2.0, facecolor="none", lw=0)
        ax.add_patch(borde_izq)
        interseccion = Circle(R, 2.0, facecolor=VIOLETA if centro else "white", alpha=0.75 if centro else 1, lw=0)
        ax.add_patch(interseccion)
        interseccion.set_clip_path(borde_izq)
        for c in (L, R):
            ax.add_patch(Circle(c, 2.0, facecolor="none", edgecolor=TEXTO_2, lw=1.2))
        ax.text(cx, 1.6, nombre, ha="center", fontsize=8.2, fontweight="bold", color=TEXTO)
    ax.text(0.3, 8.3, "Izquierda = ventas · derecha = tiendas · violeta = filas con pareja. SEMI y ANTI solo "
                      "devuelven columnas de la izquierda.", fontsize=7.4, color=TEXTO_2)
    guardar(fig, destino)


def marcos(destino):
    """ROWS frente a RANGE cuando falta un día."""
    fig, ax = lienzo(9.5, 2.9, (0, 36), (0, 9))
    dias = ["1", "2", "3", "4", "(5)", "6"]
    for i, d in enumerate(dias):
        falta = d.startswith("(")
        caja(ax, 1 + i * 5.6, 5.6, 4.6, 1.8, f"día {d.strip('()')}" + (" sin datos" if falta else ""),
             GRIS if falta else PLATA, TEXTO if falta else "white", tam=7.6)
    ax.text(0.3, 4.4, "ROWS 2 PRECEDING en el día 6 → filas de los días 3, 4 y 6", fontsize=8, color=NARANJA,
            fontweight="bold")
    ax.text(0.3, 2.8, "RANGE INTERVAL 2 DAYS PRECEDING en el día 6 → días 4, 5 y 6 (solo hay 4 y 6)", fontsize=8,
            color=AQUA, fontweight="bold")
    ax.text(0.3, 1.2, "ROWS cuenta filas; RANGE cuenta valores del ORDER BY.", fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b06_{n}.png" for n in ("joins", "marcos")}
    joins(rutas["joins"])
    marcos(rutas["marcos"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig06"))
