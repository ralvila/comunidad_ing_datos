"""Diagramas del Bloque 3 (Delta Lake)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha,
                           guardar, lienzo, marco)


def log(destino):
    """Versiones del log y archivos que forman cada versión."""
    fig, ax = lienzo(9.5, 4.0, (0, 30), (0, 13))
    versiones = [("v0 CREATE", "add A, B"), ("v1 INSERT", "add C"), ("v2 UPDATE", "remove B\nadd D"),
                 ("v3 DELETE", "remove C\nadd E"), ("v4 OPTIMIZE", "remove A, D, E\nadd F")]
    for i, (v, acc) in enumerate(versiones):
        x = 0.4 + i * 5.9
        caja(ax, x, 9.4, 5.3, 1.8, v, AZUL if i < 4 else VIOLETA, tam=8.5)
        ax.text(x + 2.65, 8.1, acc, ha="center", va="center", fontsize=8, color=TEXTO_2)
        if i:
            flecha(ax, x - 0.55, 10.3, x - 0.05, 10.3)
    ax.text(15, 12.4, "_delta_log/  →  00000000000000000000.json, ...001.json, ... + checkpoints (Parquet)",
            ha="center", fontsize=8.5, color=TEXTO)
    archivos = [("A", True), ("B", False), ("C", False), ("D", False), ("E", False), ("F", True)]
    for i, (a, vivo) in enumerate(archivos):
        caja(ax, 0.8 + i * 4.9, 3.4, 4.0, 2.0, f"part-{a}.parquet", AQUA if a == "F" else GRIS,
             "white" if a == "F" else TEXTO, tam=8)
    ax.text(15, 2.2, "Versión actual (v4) = solo F.  Los demás siguen en disco para el time travel "
            "hasta que VACUUM los borra.", ha="center", fontsize=8.3, color=TEXTO_2)
    ax.text(15, 6.3, "Archivos Parquet de la tabla (inmutables)", ha="center", fontsize=8.5, color=TEXTO)
    guardar(fig, destino)


def merge(destino):
    """Cómo empareja MERGE el origen con el destino."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    marco(ax, 0.3, 0.5, 8.5, 9.8, "ORIGEN (cambios)")
    filas_o = [("101 devuelto", NARANJA), ("102 eliminado", ROJO), ("205 nuevo", AQUA)]
    for i, (t, c) in enumerate(filas_o):
        caja(ax, 0.9, 6.8 - i * 2.6, 7.3, 1.9, t, c, tam=8.5)
    marco(ax, 21.2, 0.5, 8.5, 9.8, "DESTINO (tabla Delta)")
    filas_d = [("101 → devuelto", GRIS, TEXTO), ("102 → (borrada)", GRIS, TEXTO), ("205 (insertada)", AQUA, "white")]
    for i, (t, c, tc) in enumerate(filas_d):
        caja(ax, 21.8, 6.8 - i * 2.6, 7.3, 1.9, t, c, tc, tam=8.5)
    flecha(ax, 8.3, 7.75, 21.7, 7.75, "WHEN MATCHED THEN UPDATE")
    flecha(ax, 8.3, 5.15, 21.7, 5.15, "WHEN MATCHED AND ... THEN DELETE")
    flecha(ax, 8.3, 2.55, 21.7, 2.55, "WHEN NOT MATCHED THEN INSERT")
    ax.text(15, 0.2, "ON t.id_pedido = s.id_pedido   ·   una sola transacción ACID", ha="center", fontsize=8.5,
            color=TEXTO_2)
    guardar(fig, destino)


def clustering(destino):
    """Archivos pequeños, OPTIMIZE y clustering."""
    fig, ax = lienzo(9.5, 3.4, (0, 30), (0, 10))
    ax.text(4.8, 9.3, "Antes: muchos archivos pequeños", ha="center", fontsize=9, fontweight="bold")
    colores = [AZUL, NARANJA, AQUA, VIOLETA]
    k = 0
    for f in range(4):
        for c in range(4):
            caja(ax, 0.4 + c * 2.3, 6.6 - f * 1.9, 2.0, 1.5, "", colores[(f * 3 + c * 2) % 4], tam=6)
            k += 1
    flecha(ax, 10.2, 4.5, 13.0, 4.5, "OPTIMIZE")
    ax.text(21.5, 9.3, "Después: pocos archivos grandes, agrupados por la columna de clustering", ha="center",
            fontsize=9, fontweight="bold")
    for i, c in enumerate(colores):
        caja(ax, 13.6 + i * 4.1, 2.6, 3.7, 4.4, f"cliente\n{['1-125', '126-250', '251-375', '376-500'][i]}", c,
             tam=8.5)
    ax.text(21.5, 1.4, "WHERE id_cliente = 7 → lee 1 archivo (data skipping con estadísticas mín./máx.)",
            ha="center", fontsize=8.3, color=TEXTO_2)
    guardar(fig, destino)


def clones(destino):
    fig, ax = lienzo(9.5, 2.8, (0, 30), (0, 8))
    caja(ax, 0.5, 4.5, 7.5, 2.6, "pedidos_pruebas\nSHALLOW CLONE", AMARILLO, TEXTO, tam=9)
    caja(ax, 11.25, 4.5, 7.5, 2.6, "pedidos\n(original)", AZUL, tam=9)
    caja(ax, 22.0, 4.5, 7.5, 2.6, "pedidos_backup\nDEEP CLONE", AQUA, tam=9)
    caja(ax, 11.25, 0.5, 7.5, 2.4, "archivos Parquet\ndel original", GRIS, TEXTO, tam=8.5)
    caja(ax, 22.0, 0.5, 7.5, 2.4, "COPIA de los\narchivos", GRIS, TEXTO, tam=8.5)
    flecha(ax, 15.0, 4.4, 15.0, 3.0)
    flecha(ax, 25.75, 4.4, 25.75, 3.0)
    flecha(ax, 4.25, 4.4, 11.1, 1.7)
    ax.text(3.5, 2.2, "solo metadatos:\napunta a los archivos\ndel original", ha="center", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("log", log), ("merge", merge), ("clustering", clustering), ("clones", clones)]:
        rutas[k] = carpeta / f"b03_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig03"))
