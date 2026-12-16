"""Diagramas del Bloque 10 (limpieza bronce → plata y joins)."""
from pathlib import Path

from matplotlib.patches import Circle

from figuras_comun import (AQUA, AZUL, BRONCE, GRIS, NARANJA, PLATA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar,
                           lienzo)


def flujo(destino):
    """Bronce → reglas → plata / cuarentena."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9))
    caja(ax, 0.3, 3.2, 6.0, 2.6, "Bronce\n(tal como llega)", BRONCE, tam=9)
    caja(ax, 8.3, 3.2, 7.6, 2.6, "Limpiar y tipar\ntry_cast · trim · fechas", AZUL, tam=8.5)
    caja(ax, 17.6, 3.2, 5.2, 2.6, "Deduplicar\nrow_number", AZUL, tam=8.5)
    flecha(ax, 6.4, 4.5, 8.2, 4.5)
    flecha(ax, 16.0, 4.5, 17.5, 4.5)
    caja(ax, 25.0, 5.6, 4.8, 2.2, "Plata\n(válidos)", PLATA, TEXTO, tam=9)
    caja(ax, 25.0, 1.2, 4.8, 2.2, "Cuarentena\n(+ motivo)", ROJO, tam=9)
    flecha(ax, 22.9, 5.0, 24.9, 6.7)
    flecha(ax, 22.9, 4.0, 24.9, 2.3)
    ax.text(22.6, 7.0, "reglas OK", ha="right", fontsize=8, color=TEXTO_2)
    ax.text(22.6, 1.8, "fallan", ha="right", fontsize=8, color=TEXTO_2)
    ax.text(15, 0.4, "bronce no se modifica nunca: si cambian las reglas, se reprocesa", ha="center", fontsize=8.3,
            color=TEXTO_2)
    guardar(fig, destino)


def _venn(ax, cx, cy, titulo, izq, inter, der, nota):
    r = 1.6
    for dx, activo in ((-0.9, izq), (0.9, der)):
        ax.add_patch(Circle((cx + dx, cy), r, facecolor=AZUL if activo else "white", alpha=0.35 if activo else 1,
                            edgecolor=TEXTO_2, lw=1.2))
    if inter:
        ax.add_patch(Circle((cx, cy), 0.75, facecolor=NARANJA, alpha=0.6, edgecolor="none"))
    ax.text(cx, cy + 2.4, titulo, ha="center", fontsize=8.8, fontweight="bold", color=TEXTO)
    ax.text(cx, cy - 2.5, nota, ha="center", fontsize=7.4, color=TEXTO_2)
    ax.text(cx - 1.9, cy, "A", ha="center", va="center", fontsize=8, color=TEXTO)
    ax.text(cx + 1.9, cy, "B", ha="center", va="center", fontsize=8, color=TEXTO)


def joins(destino):
    """Tipos de join (A = izquierda, B = derecha)."""
    fig, ax = lienzo(9.5, 3.3, (0, 30), (0, 9))
    _venn(ax, 3.2, 4.6, "INNER", False, True, False, "solo coincidencias")
    _venn(ax, 10.6, 4.6, "LEFT", True, True, False, "todo A (+ B o NULL)")
    _venn(ax, 18.0, 4.6, "LEFT ANTI", True, False, False, "A sin coincidencia")
    _venn(ax, 25.6, 4.6, "FULL", True, True, True, "todo A y todo B")
    ax.text(15, 0.4, "LEFT SEMI = filas de A con coincidencia, sin columnas de B  ·  CROSS = todas las combinaciones",
            ha="center", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"flujo": carpeta / "b10_flujo.png", "joins": carpeta / "b10_joins.png"}
    flujo(rutas["flujo"])
    joins(rutas["joins"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig10"))
