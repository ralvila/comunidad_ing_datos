"""Diagramas del Bloque 12 (Lakeflow Connect y Lakehouse Federation)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, PLATA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def conector(destino):
    """Arquitectura de un conector CDC de Lakeflow Connect."""
    fig, ax = lienzo(9.5, 2.9, (0, 40), (0, 9))
    piezas = [("Base de\norigen", GRIS, TEXTO), ("Gateway\nclásico, continuo", NARANJA, "white"),
              ("Staging\nvolumen UC", VIOLETA, "white"), ("Pipeline de\ningesta\n(serverless)", AZUL, "white"),
              ("Streaming\ntables", AQUA, "white")]
    for i, (t, c, tc) in enumerate(piezas):
        caja(ax, 0.3 + i * 8.0, 3.6, 6.6, 3.0, t, c, tc, tam=7.8)
        if i < 4:
            flecha(ax, 7.0 + i * 8.0, 5.1, 8.2 + i * 8.0, 5.1)
    ax.text(0.3, 2.0, "log de cambios (CT/CDC, binlog, WAL)", fontsize=7.6, color=TEXTO_2)
    ax.text(24.3, 2.0, "SCD 1 o SCD 2 con AUTO CDC", fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def federacion(destino):
    """Consulta federada con y sin pushdown."""
    fig, ax = lienzo(9.5, 3.0, (0, 34), (0, 10))
    caja(ax, 0.3, 3.6, 7.5, 2.8, "Databricks\n(catálogo foráneo)", AZUL, tam=8)
    caja(ax, 25.5, 3.6, 8.0, 2.8, "Base externa\n(PostgreSQL…)", GRIS, TEXTO, tam=8)
    flecha(ax, 7.9, 6.0, 25.4, 6.0, "SQL remoto: SELECT ciudad, sum(monto) … GROUP BY")
    flecha(ax, 25.4, 4.0, 7.9, 4.0, "con pushdown: 5 filas  |  sin pushdown: 2 000 filas", color=NARANJA)
    ax.text(0.3, 1.6, "Solo lectura · credencial de la conexión · permisos de Unity Catalog", fontsize=7.8, color=TEXTO)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b12_{n}.png" for n in ("conector", "federacion")}
    conector(rutas["conector"])
    federacion(rutas["federacion"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig12"))
