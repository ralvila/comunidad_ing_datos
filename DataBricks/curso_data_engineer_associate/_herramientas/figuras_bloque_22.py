"""Diagramas del Bloque 22 (objetos de Unity Catalog)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def jerarquia(destino):
    """Metastore → catálogo → esquema → objetos."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    caja(ax, 10.5, 8.8, 9.0, 1.8, "Metastore (región)", VIOLETA, "white", tam=8.6)
    caja(ax, 10.5, 6.2, 9.0, 1.8, "Catálogo: ventas", AZUL, "white", tam=8.6)
    caja(ax, 10.5, 3.6, 9.0, 1.8, "Esquema: ventas.plata", AQUA, "white", tam=8.6)
    flecha(ax, 15, 8.7, 15, 8.1)
    flecha(ax, 15, 6.1, 15, 5.5)
    objetos = ["Tablas", "Vistas", "Volúmenes", "Funciones", "Modelos"]
    for i, o in enumerate(objetos):
        x = 0.6 + i * 5.9
        caja(ax, x, 0.4, 5.2, 1.8, o, AMARILLO, TEXTO, tam=8)
        flecha(ax, 15, 3.5, x + 2.6, 2.3)
    caja(ax, 22.0, 8.8, 7.6, 1.8, "Storage credentials\nExternal locations", GRIS, TEXTO, tam=7.2)
    caja(ax, 0.4, 8.8, 7.6, 1.8, "Shares · Recipients\nConnections", GRIS, TEXTO, tam=7.2)
    guardar(fig, destino)


def drop(destino):
    """DROP TABLE en tablas gestionadas y externas."""
    fig, ax = lienzo(9.5, 2.8, (0, 30), (0, 8.5))
    for x, titulo, color, texto_drop, archivos in [
            (0.5, "Gestionada (sin LOCATION)", AZUL, "DROP TABLE → borra metadatos\ny datos (UNDROP 7 días)", ROJO),
            (15.5, "Externa (LOCATION 's3://...')", NARANJA, "DROP TABLE → borra solo\nmetadatos", AQUA)]:
        caja(ax, x, 5.6, 14.0, 2.0, titulo, color, "white", tam=8.6)
        ax.text(x + 7, 4.2, texto_drop, ha="center", va="center", fontsize=8, color=TEXTO)
        caja(ax, x + 3, 0.6, 8.0, 1.8, "archivos: borrados" if archivos == ROJO else "archivos: siguen ahí",
             archivos, "white", tam=8)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {k: carpeta / f"b22_{k}.png" for k in ("jerarquia", "drop")}
    jerarquia(rutas["jerarquia"])
    drop(rutas["drop"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig22"))
