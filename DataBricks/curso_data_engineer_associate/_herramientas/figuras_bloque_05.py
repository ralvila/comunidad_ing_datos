"""Diagramas del Bloque 5 (consultar archivos e ingesta por lotes)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, BRONCE, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha,
                           guardar, lienzo, marco)


def lectura(destino):
    """Archivos → read_files → columnas de datos + _metadata + _rescued_data."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    marco(ax, 0.2, 0.6, 7.6, 9.8, "Volumen (landing)")
    for i, n in enumerate(["pedidos_01.json", "pedidos_02.json", "pedidos_03.json"]):
        caja(ax, 0.7, 7.0 - i * 2.5, 6.6, 1.8, n, GRIS, TEXTO, tam=8)
    caja(ax, 10.0, 4.2, 6.5, 2.6, "read_files(...)\nformat, header,\nschemaHints...", AZUL, tam=8.5)
    flecha(ax, 7.9, 5.5, 9.9, 5.5)
    cols = [("id_pedido, canal, items...", AQUA, "white"), ("_metadata.file_name ...", VIOLETA, "white"),
            ("_rescued_data", NARANJA, "white")]
    for i, (t, c, tc) in enumerate(cols):
        caja(ax, 19.5, 7.6 - i * 2.8, 10.0, 2.0, t, c, tc, tam=8.5)
        flecha(ax, 16.6, 5.5, 19.4, 8.6 - i * 2.8)
    ax.text(24.5, 0.6, "datos · origen (oculta) · lo que no encaja", ha="center", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def copy_into(destino):
    """COPY INTO recuerda los archivos ya cargados."""
    fig, ax = lienzo(9.5, 3.4, (0, 30), (0, 10))
    ejec = [("Ejecución 1", ["día 01", "día 02", "día 03"], [True, True, True]),
            ("Ejecución 2", ["día 01", "día 02", "día 03"], [False, False, False]),
            ("Ejecución 3", ["día 01", "día 02", "día 03", "día 04"], [False, False, False, True])]
    for j, (t, arch, carga) in enumerate(ejec):
        x0 = 0.4 + j * 10.0
        ax.text(x0 + 4.4, 9.3, t, ha="center", fontsize=9, fontweight="bold", color=TEXTO)
        for i, (a, c) in enumerate(zip(arch, carga)):
            caja(ax, x0, 7.2 - i * 1.9, 4.0, 1.5, a, AQUA if c else GRIS, "white" if c else TEXTO, tam=8)
            ax.text(x0 + 4.4, 7.95 - i * 1.9, "cargado" if c else "omitido", fontsize=7.8, va="center",
                    color=AQUA if c else TEXTO_2)
    ax.text(15, 0.3, "Los archivos ya cargados se omiten: reintentar no duplica (salvo COPY_OPTIONS ('force' = 'true'))",
            ha="center", fontsize=8.3, color=TEXTO_2)
    guardar(fig, destino)


def metodos(destino):
    """Métodos de ingesta de menos a más automatización."""
    fig, ax = lienzo(9.5, 2.6, (0, 30), (0, 8))
    pasos = [("SELECT ... FROM\njson.`ruta`", GRIS, TEXTO), ("CTAS con\nread_files", BRONCE, "white"),
             ("COPY INTO", AZUL, "white"), ("Auto Loader", VIOLETA, "white"), ("Lakeflow\nConnect", AQUA, "white")]
    for i, (t, c, tc) in enumerate(pasos):
        caja(ax, 0.3 + i * 6.0, 3.6, 5.2, 2.8, t, c, tc, tam=8.5)
        if i:
            flecha(ax, i * 6.0 - 0.3, 5.0, i * 6.0 + 0.25, 5.0)
    ax.text(0.3, 2.4, "explorar", fontsize=8, color=TEXTO_2)
    ax.text(6.3, 2.4, "recarga completa", fontsize=8, color=TEXTO_2)
    ax.text(12.3, 2.4, "incremental (miles)", fontsize=8, color=TEXTO_2)
    ax.text(18.3, 2.4, "incremental (millones)", fontsize=8, color=TEXTO_2)
    ax.text(24.3, 2.4, "BD y SaaS", fontsize=8, color=TEXTO_2)
    ax.text(15, 0.6, "más volumen, más automatización  →", ha="center", fontsize=8.5, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("lectura", lectura), ("copy", copy_into), ("metodos", metodos)]:
        rutas[k] = carpeta / f"b05_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig05"))
