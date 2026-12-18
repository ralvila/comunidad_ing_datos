"""Diagramas del Bloque 14 (pipelines declarativos)."""
from pathlib import Path

from figuras_comun import (AZUL, BRONCE, GRIS, ORO, PLATA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo)


def grafo(destino):
    """DAG del pipeline del bloque: streaming tables, AUTO CDC y vistas materializadas."""
    fig, ax = lienzo(9.5, 3.8, (0, 30), (0, 12))
    caja(ax, 0.2, 7.6, 4.4, 2.0, "Archivos\npedidos", GRIS, TEXTO, tam=8.3)
    caja(ax, 0.2, 2.4, 4.4, 2.0, "Archivos\nCDC", GRIS, TEXTO, tam=8.3)
    caja(ax, 6.4, 7.6, 5.4, 2.0, "pedidos_bronce\nST", BRONCE, tam=8)
    caja(ax, 6.4, 2.4, 5.4, 2.0, "clientes_cdc_bronce\nST", BRONCE, tam=7.6)
    caja(ax, 14.0, 7.6, 5.6, 2.0, "pedidos_plata\nMV + expectativas", PLATA, TEXTO, tam=7.6)
    caja(ax, 14.0, 3.9, 5.6, 1.7, "clientes_scd1\nST (AUTO CDC)", PLATA, TEXTO, tam=7.6)
    caja(ax, 14.0, 1.0, 5.6, 1.7, "clientes_scd2\nST (AUTO CDC)", PLATA, TEXTO, tam=7.6)
    caja(ax, 22.4, 7.6, 7.4, 2.0, "oro_ventas_diarias\nMV", ORO, tam=8)
    caja(ax, 22.4, 3.9, 7.4, 1.7, "oro_clientes_ciudad\nMV", ORO, tam=8)
    flecha(ax, 4.7, 8.6, 6.3, 8.6)
    flecha(ax, 4.7, 3.4, 6.3, 3.4)
    flecha(ax, 11.9, 8.6, 13.9, 8.6)
    flecha(ax, 11.9, 3.6, 13.9, 4.7)
    flecha(ax, 11.9, 3.2, 13.9, 1.9)
    flecha(ax, 19.7, 8.6, 22.3, 8.6)
    flecha(ax, 19.7, 4.7, 22.3, 4.7)
    ax.text(5.5, 10.6, "STREAM\nread_files", ha="center", fontsize=7.4, color=TEXTO_2)
    ax.text(12.9, 10.6, "DISTINCT\nDROP ROW", ha="center", fontsize=7.4, color=TEXTO_2)
    ax.text(21.0, 10.6, "GROUP BY", ha="center", fontsize=7.4, color=TEXTO_2)
    ax.text(23.0, 1.6, "ST = streaming table\nMV = vista materializada", fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def st_mv(destino):
    """Streaming table frente a vista materializada."""
    fig, ax = lienzo(9.5, 2.9, (0, 30), (0, 9))
    caja(ax, 0.3, 6.3, 14.0, 1.6, "Streaming table", AZUL, tam=9.5)
    caja(ax, 15.7, 6.3, 14.0, 1.6, "Vista materializada", VIOLETA, tam=9.5)
    izq = ["Lee con STREAM(...): solo lo nuevo", "Cada fila se procesa una vez",
           "Fuente append-only (archivos, CDC)", "Cambiar la consulta no recalcula lo viejo"]
    der = ["Lee la fuente completa", "El resultado siempre refleja la consulta",
           "Joins, DISTINCT, agregados, fuentes con cambios", "Refresco incremental cuando puede"]
    for i, (a, b) in enumerate(zip(izq, der)):
        ax.text(0.6, 5.2 - i * 1.3, "• " + a, fontsize=8.2, color=TEXTO)
        ax.text(16.0, 5.2 - i * 1.3, "• " + b, fontsize=8.2, color=TEXTO)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"grafo": carpeta / "b14_grafo.png", "st_mv": carpeta / "b14_st_mv.png"}
    grafo(rutas["grafo"])
    st_mv(rutas["st_mv"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig14"))
