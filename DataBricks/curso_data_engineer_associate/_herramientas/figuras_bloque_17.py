"""Diagramas del Bloque 17 (Lakeflow Jobs II)."""
from pathlib import Path

from figuras_comun import (AQUA, AZUL, BRONCE, GRIS, NARANJA, ORO, PLATA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha,
                           guardar, lienzo)


def flujo(destino):
    """Job del bloque con if/else, for each, reintentos y run_if."""
    fig, ax = lienzo(9.5, 3.9, (0, 32), (0, 12.5))
    caja(ax, 0.2, 8.6, 4.4, 1.7, "bronce_pedidos", BRONCE, tam=7.4)
    caja(ax, 5.4, 8.6, 4.6, 1.7, "revisar_volumen\n(task values)", AZUL, tam=7.2)
    caja(ax, 10.8, 8.6, 3.8, 1.7, "hay_datos\nif/else", VIOLETA, tam=7.4)
    caja(ax, 15.6, 10.3, 4.6, 1.5, "pedidos_plata", PLATA, TEXTO, tam=7.4)
    caja(ax, 15.6, 6.9, 4.6, 1.5, "sin_datos", GRIS, TEXTO, tam=7.4)
    caja(ax, 21.2, 10.3, 5.0, 1.5, "oro_por_canal\nfor each ×3", ORO, tam=7.2)
    caja(ax, 21.2, 7.9, 5.0, 1.5, "oro_ventas", ORO, tam=7.4)
    caja(ax, 27.2, 10.3, 4.6, 1.5, "inestable\nreintentos: 2", NARANJA, tam=7.0)
    caja(ax, 27.2, 5.4, 4.6, 1.5, "validar", AQUA, tam=7.4)
    caja(ax, 27.2, 1.6, 4.6, 1.8, "avisar_fallo\n(si algo falla)", ROJO, tam=7.0)
    flecha(ax, 4.7, 9.45, 5.3, 9.45)
    flecha(ax, 10.1, 9.45, 10.7, 9.45)
    flecha(ax, 14.7, 9.8, 15.5, 11.0)
    ax.text(14.2, 11.3, "true", fontsize=7.4, color=TEXTO_2)
    flecha(ax, 14.7, 9.1, 15.5, 7.6)
    ax.text(13.0, 7.2, "false", fontsize=7.4, color=TEXTO_2)
    flecha(ax, 20.3, 11.05, 21.1, 11.05)
    flecha(ax, 20.3, 10.6, 21.1, 8.8)
    flecha(ax, 26.3, 11.05, 27.1, 11.05)
    flecha(ax, 29.5, 10.2, 29.5, 7.0)
    flecha(ax, 26.3, 8.4, 27.1, 6.5)
    flecha(ax, 29.5, 5.3, 29.5, 3.5)
    ax.text(0.3, 3.6, "{{tasks.revisar_volumen.values.filas}} > 0  →  rama true", fontsize=7.6, color=TEXTO_2)
    ax.text(0.3, 2.4, "for each: inputs = {{tasks.revisar_volumen.values.canales}}, canal = {{input}}",
            fontsize=7.6, color=TEXTO_2)
    ax.text(0.3, 1.2, "la rama no tomada queda excluida", fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def reparar(destino):
    """Ejecución fallida y su reparación."""
    fig, ax = lienzo(9.5, 2.6, (0, 30), (0, 8))
    nombres = ["bronce", "plata", "oro", "validar", "avisar"]
    antes = [AQUA, AQUA, AQUA, ROJO, AQUA]
    despues = [GRIS, GRIS, GRIS, AQUA, GRIS]
    ax.text(0.2, 7.2, "Ejecución 1 (falla validar)", fontsize=8.2, color=TEXTO, fontweight="bold")
    ax.text(0.2, 3.3, "Repair run (repite validar y sus dependientes; conserva el resto)", fontsize=8.2, color=TEXTO, fontweight="bold")
    for i, n in enumerate(nombres):
        x = 0.3 + i * 6.0
        caja(ax, x, 4.6, 4.8, 1.8, n, antes[i], tam=8)
        etiqueta = n if despues[i] != GRIS else n + ("\n(excluida)" if n == "avisar" else "\n(se conserva)")
        caja(ax, x, 0.6, 4.8, 1.8, etiqueta, despues[i],
             TEXTO if despues[i] == GRIS else "white", tam=7.4)
        if i:
            flecha(ax, x - 1.1, 5.5, x - 0.1, 5.5)
            flecha(ax, x - 1.1, 1.5, x - 0.1, 1.5)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"flujo": carpeta / "b17_flujo.png", "reparar": carpeta / "b17_reparar.png"}
    flujo(rutas["flujo"])
    reparar(rutas["reparar"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig17"))
