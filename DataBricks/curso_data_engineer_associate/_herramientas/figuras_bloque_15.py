"""Diagramas del Bloque 15 (calidad de datos)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, BRONCE, GRIS, NARANJA, PLATA, ROJO, TEXTO, TEXTO_2, caja, flecha,
                           guardar, lienzo)


def cuarentena(destino):
    """Bronce → limpiar → reglas → plata / cuarentena + métricas."""
    fig, ax = lienzo(9.5, 3.2, (0, 30), (0, 10))
    caja(ax, 0.2, 4.0, 4.6, 2.0, "Bronce\n(tal como llega)", BRONCE, tam=8.2)
    caja(ax, 6.6, 4.0, 5.2, 2.0, "Limpiar\nlo corregible", AZUL, tam=8.2)
    caja(ax, 13.6, 4.0, 5.0, 2.0, "Evaluar\nreglas", NARANJA, tam=8.5)
    caja(ax, 21.2, 7.0, 8.4, 2.0, "Plata\n(cumple todas)", PLATA, TEXTO, tam=8.2)
    caja(ax, 21.2, 4.0, 8.4, 2.0, "Cuarentena\n(+ reglas fallidas)", ROJO, tam=8.2)
    caja(ax, 21.2, 1.0, 8.4, 2.0, "Métricas\n(correctas / fallidas)", AMARILLO, TEXTO, tam=8.2)
    flecha(ax, 4.9, 5.0, 6.5, 5.0)
    flecha(ax, 11.9, 5.0, 13.5, 5.0)
    flecha(ax, 18.7, 5.4, 21.1, 8.0)
    flecha(ax, 18.7, 5.0, 21.1, 5.0)
    flecha(ax, 18.7, 4.6, 21.1, 2.0)
    ax.text(9.2, 7.0, "dropDuplicates, lower(trim),\nvarios formatos de fecha", ha="center", fontsize=7.4,
            color=TEXTO_2)
    ax.text(16.1, 7.0, "expresiones SQL\n(NULL = fallo)", ha="center", fontsize=7.4, color=TEXTO_2)
    guardar(fig, destino)


def acciones(destino):
    """Expectativas frente a restricciones de Delta: qué pasa con una fila mala."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9.5))
    filas = [("EXPECT (warn)", "La fila se escribe y se cuenta", AQUA),
             ("ON VIOLATION DROP ROW", "La fila no se escribe; se cuenta", NARANJA),
             ("ON VIOLATION FAIL UPDATE", "La actualización falla", ROJO),
             ("CHECK / NOT NULL de Delta", "Falla TODA la transacción", GRIS)]
    for i, (a, b, c) in enumerate(filas):
        y = 7.4 - i * 2.2
        caja(ax, 0.3, y, 11.5, 1.6, a, c, TEXTO if c == GRIS else "white", tam=8.2)
        flecha(ax, 12.0, y + 0.8, 14.2, y + 0.8)
        ax.text(14.6, y + 0.55, b, fontsize=8.6, color=TEXTO)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"cuarentena": carpeta / "b15_cuarentena.png", "acciones": carpeta / "b15_acciones.png"}
    cuarentena(rutas["cuarentena"])
    acciones(rutas["acciones"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig15"))
