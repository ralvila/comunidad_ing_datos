"""Diagramas del Bloque 4 (bases de datos, tablas y vistas)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar,
                           lienzo, marco)


def espacio_nombres(destino):
    """Metastore → catálogo → esquema → objetos."""
    fig, ax = lienzo(9.5, 4.0, (0, 30), (0, 13))
    caja(ax, 10.5, 11.0, 9.0, 1.6, "Metastore (uno por región)", GRIS, TEXTO, tam=9)
    caja(ax, 2.5, 8.2, 9.0, 1.6, "Catálogo: workspace", AZUL, tam=9)
    caja(ax, 18.5, 8.2, 9.0, 1.6, "Catálogo: samples", AZUL, tam=9)
    flecha(ax, 13.5, 10.9, 7.0, 9.9)
    flecha(ax, 16.5, 10.9, 23.0, 9.9)
    caja(ax, 0.3, 5.4, 6.4, 1.6, "Esquema: curso_de", NARANJA, tam=8.5)
    caja(ax, 7.3, 5.4, 6.4, 1.6, "Esquema: default", NARANJA, tam=8.5)
    flecha(ax, 5.0, 8.1, 3.5, 7.1)
    flecha(ax, 9.0, 8.1, 10.5, 7.1)
    marco(ax, 0.1, 1.6, 29.8, 3.3, "Objetos dentro de cada esquema", tam=8)
    objetos = [("Tablas", AQUA), ("Vistas", AQUA), ("Volúmenes", VIOLETA), ("Funciones", VIOLETA),
               ("Modelos", VIOLETA)]
    for i, (o, c) in enumerate(objetos):
        caja(ax, 0.5 + i * 5.9, 2.0, 5.2, 1.5, o, c, tam=8.5)
    flecha(ax, 3.5, 5.3, 3.5, 4.95)
    ax.text(15, 0.8, "Nombre completo:  catalogo.esquema.objeto   →   workspace.curso_de.pedidos",
            ha="center", fontsize=9, color=TEXTO, fontweight="bold")
    ax.text(25.5, 6.2, "SCHEMA = DATABASE", ha="center", fontsize=8.5, color=TEXTO_2)
    guardar(fig, destino)


def gestionada_externa(destino):
    """Qué pasa con los archivos al borrar una tabla gestionada o externa."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    marco(ax, 0.3, 0.4, 14.0, 10.0, "TABLA GESTIONADA (managed)")
    caja(ax, 1.3, 6.6, 12.0, 1.8, "Metadatos en Unity Catalog", AZUL, tam=8.5)
    caja(ax, 1.3, 3.8, 12.0, 1.8, "Datos en el almacenamiento gestionado", AQUA, tam=8.5)
    ax.text(7.3, 2.0, "DROP TABLE → borra metadatos Y datos\n(UNDROP durante 7 días)", ha="center",
            fontsize=8.3, color=TEXTO)
    marco(ax, 15.7, 0.4, 14.0, 10.0, "TABLA EXTERNA (external)")
    caja(ax, 16.7, 6.6, 12.0, 1.8, "Metadatos en Unity Catalog", AZUL, tam=8.5)
    caja(ax, 16.7, 3.8, 12.0, 1.8, "Datos en TU ruta (LOCATION)", AMARILLO, TEXTO, tam=8.5)
    ax.text(22.7, 2.0, "DROP TABLE → borra solo metadatos\nlos archivos siguen en la ruta", ha="center",
            fontsize=8.3, color=TEXTO)
    guardar(fig, destino)


def vistas(destino):
    """Alcance y duración de cada tipo de vista."""
    fig, ax = lienzo(9.5, 3.8, (0, 30), (0, 12))
    filas = [("Vista temporal", "sesión (notebook)", 7.5, AMARILLO, TEXTO),
             ("Vista temporal global", "cluster clásico (global_temp)", 11.5, NARANJA, "white"),
             ("Vista", "Unity Catalog (sin datos)", 16.5, AZUL, "white"),
             ("Vista materializada", "Unity Catalog (con datos guardados)", 19.5, VIOLETA, "white")]
    for i, (n, alcance, ancho, c, tc) in enumerate(filas):
        y = 9.4 - i * 2.6
        ax.text(0.2, y + 0.8, n, ha="left", va="center", fontsize=8.5, color=TEXTO, fontweight="bold")
        caja(ax, 10.0, y, ancho, 1.6, alcance, c, tc, tam=8)
    ax.text(18.5, 0.5, "más alcance y más duración  →", ha="center", fontsize=8.5, color=TEXTO_2)
    guardar(fig, destino)


def sql_df(destino):
    """SQL y DataFrames comparten el mismo motor."""
    fig, ax = lienzo(9.5, 2.8, (0, 30), (0, 8))
    caja(ax, 0.5, 5.0, 8.0, 2.2, "spark.sql(\"SELECT ...\")", AZUL, tam=8.5)
    caja(ax, 0.5, 1.0, 8.0, 2.2, "df.filter(...).groupBy(...)", NARANJA, tam=8.5)
    caja(ax, 11.0, 3.0, 8.0, 2.2, "Plan lógico\n(Catalyst)", VIOLETA, tam=8.5)
    caja(ax, 21.5, 3.0, 8.0, 2.2, "Mismo plan físico\n→ Photon / Spark", AQUA, tam=8.5)
    flecha(ax, 8.6, 6.1, 10.9, 4.4)
    flecha(ax, 8.6, 2.1, 10.9, 3.8)
    flecha(ax, 19.1, 4.1, 21.4, 4.1)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("nombres", espacio_nombres), ("tipos", gestionada_externa), ("vistas", vistas),
                  ("sql_df", sql_df)]:
        rutas[k] = carpeta / f"b04_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig04"))
