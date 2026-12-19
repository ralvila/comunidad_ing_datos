"""Diagramas del Bloque 18 (optimización de consultas)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def joins(destino):
    """Broadcast frente a sort-merge."""
    fig, ax = lienzo(9.5, 3.4, (0, 40), (0, 11))
    ax.text(0.3, 10.2, "Broadcast hash join", fontsize=8.6, color=TEXTO, fontweight="bold")
    caja(ax, 0.3, 6.4, 6.5, 2.4, "clientes\n(pequeña)", NARANJA, tam=7.4)
    for i in range(3):
        caja(ax, 10.0, 8.2 - i * 2.9, 7.5, 2.2, f"ejecutor {i + 1}\nventas + copia", AZUL, tam=6.8)
        flecha(ax, 6.9, 7.6, 9.9, 9.3 - i * 2.9)
    ax.text(0.3, 1.0, "ventas no se mueve", fontsize=7.6, color=TEXTO_2)
    ax.text(21.5, 10.2, "Sort-merge join", fontsize=8.6, color=TEXTO, fontweight="bold")
    caja(ax, 21.5, 7.2, 6.0, 2.0, "ventas", AZUL, tam=7.4)
    caja(ax, 21.5, 3.6, 6.0, 2.0, "clientes", NARANJA, tam=7.4)
    caja(ax, 30.5, 5.0, 4.6, 3.0, "Exchange\n(shuffle)", ROJO, tam=7.2)
    caja(ax, 36.0, 5.0, 3.7, 3.0, "sort +\nmerge", AQUA, tam=7.2)
    flecha(ax, 27.6, 8.2, 30.4, 7.0)
    flecha(ax, 27.6, 4.6, 30.4, 6.0)
    flecha(ax, 35.2, 6.5, 35.9, 6.5)
    ax.text(21.5, 1.0, "ambas tablas viajan por la red", fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def sesgo(destino):
    """Filas por partición con una clave caliente y con salting."""
    fig, ax = lienzo(9.5, 3.0, (0, 40), (0, 10))
    antes = [24.6, 23.8, 23.4, 25.5, 25.0, 225.2, 24.7, 27.7]
    despues = [38.2, 37.7, 24.3, 36.3, 50.5, 62.5, 100.4, 50.2]
    for k, (datos, titulo, color) in enumerate([(antes, "Sin salting: una tarea hace la mitad", ROJO),
                                                (despues, "Con salting: mejor repartido", AQUA)]):
        x0 = 0.5 + k * 20.0
        ax.text(x0, 9.3, titulo, fontsize=8.0, color=TEXTO, fontweight="bold")
        for i, v in enumerate(datos):
            h = v / 225.2 * 7.0
            ax.add_patch(__import__("matplotlib").patches.Rectangle((x0 + i * 2.2, 1.0), 1.7, h,
                                                                    color=color if v == max(datos) else GRIS))
        ax.text(x0, 0.2, "miles de filas por partición (8 particiones)", fontsize=6.8, color=TEXTO_2)
    guardar(fig, destino)


def diagnostico(destino):
    """Las cinco preguntas del diagnóstico."""
    fig, ax = lienzo(9.5, 2.2, (0, 40), (0, 7))
    pasos = [("¿Dónde se va\nel tiempo?", AZUL), ("¿Cuánto\nse lee?", AZUL), ("¿Cuánto\nse mueve?", NARANJA),
             ("¿Está\nequilibrado?", AMARILLO), ("¿Cabe en\nmemoria?", ROJO)]
    for i, (t, c) in enumerate(pasos):
        caja(ax, 0.3 + i * 8.0, 2.0, 7.0, 3.2, t, c, TEXTO if c == AMARILLO else "white", tam=7.6)
        if i < 4:
            flecha(ax, 7.4 + i * 8.0, 3.6, 8.2 + i * 8.0, 3.6)
    ax.text(0.3, 0.4, "Profile/UI  →  pruning  →  shuffle  →  skew  →  spill", fontsize=7.4, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b18_{n}.png" for n in ("joins", "sesgo", "diagnostico")}
    joins(rutas["joins"])
    sesgo(rutas["sesgo"])
    diagnostico(rutas["diagnostico"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig18"))
