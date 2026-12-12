"""Diagramas del Bloque 8 (lectura y escritura)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def filas_columnas(destino):
    """Almacenamiento por filas (CSV/JSON) frente a columnar (Parquet/ORC)."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 2.2), dpi=200)
    for ax in (a1, a2):
        ax.set_xlim(0, 10); ax.set_ylim(1.8, 6); ax.axis("off")
    filas = [("1", "web", "12.5"), ("2", "app", "40.0"), ("3", "web", "7.9")]
    colores = [AZUL, VIOLETA, AQUA]
    a1.set_title("Por filas (CSV, JSON, Avro)", fontweight="bold", color=TEXTO, fontsize=10)
    x = 0.3
    for f in filas:
        for j, v in enumerate(f):
            _caja(a1, x, 4.2, 1.0, 1.1, v, colores[j], tam=8)
            x += 1.05
    a1.text(5, 2.6, "Para leer solo 'canal' hay que\nrecorrer todas las filas completas",
            ha="center", fontsize=8, color=TEXTO_2)
    a2.set_title("Columnar (Parquet, ORC, Delta)", fontweight="bold", color=TEXTO, fontsize=10)
    x = 0.3
    for j in range(3):
        for f in filas:
            _caja(a2, x, 4.2, 1.0, 1.1, f[j], colores[j], tam=8)
            x += 1.05
    a2.add_patch(plt.Rectangle((3.4, 4.0), 3.2, 1.5, fill=False, ec=NARANJA, lw=2.2))
    a2.text(5, 2.6, "Leer 'canal' = leer un bloque contiguo\n(column pruning + mejor compresión)",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def particionado(destino):
    """partitionBy crea carpetas; un filtro sobre la columna de partición poda carpetas."""
    fig, ax = _lienzo(9, 4.0, (0, 20), (0, 9))
    _caja(ax, 0.0, 6.6, 6.3, 1.4, "df.write.partitionBy(\"canal\")\n.parquet(\"ventas\")", AZUL, tam=7.5)
    _caja(ax, 7.0, 7.4, 4.0, 1.0, "ventas/", GRIS, TEXTO, tam=8.5)
    nombres = ["canal=app/", "canal=tienda/", "canal=web/"]
    for i, n in enumerate(nombres):
        y = 5.6 - i * 1.8
        color = NARANJA if n == "canal=web/" else "#e9f1fb"
        tcolor = "white" if n == "canal=web/" else TEXTO
        _caja(ax, 8.0, y, 4.2, 1.0, n, color, tcolor, tam=8)
        _caja(ax, 12.8, y, 3.0, 1.0, "part-0.parquet", "#f4f6f8", TEXTO_2, tam=7, negrita=False)
        _caja(ax, 16.1, y, 3.0, 1.0, "part-1.parquet", "#f4f6f8", TEXTO_2, tam=7, negrita=False)
    _flecha(ax, 6.4, 7.3, 6.95, 7.8)
    ax.text(2.8, 3.8, "spark.read.parquet(\"ventas\")\n.filter(\"canal = 'web'\")", ha="center", fontsize=8,
            color=TEXTO, family="monospace")
    ax.text(2.8, 2.2, "Solo se lee la carpeta naranja\n(partition pruning)", ha="center", fontsize=8,
            color=NARANJA, fontweight="bold")
    ax.text(10, 0.2, "La columna canal no se guarda dentro de los archivos: se reconstruye desde el nombre de la carpeta",
            ha="center", fontsize=7.5, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for n, fn in [("columnar", filas_columnas), ("particionado", particionado)]:
        rutas[n] = carpeta / f"b08_{n}.png"; fn(rutas[n])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig08"))
