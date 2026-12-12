"""Diagramas del Bloque 13 (caché, persistencia y memoria)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def memoria(destino):
    """Modelo de memoria unificado del ejecutor (ejemplo con 10 GB)."""
    fig, ax = _lienzo(9, 3.6, (0, 20), (0, 9))
    ax.text(10, 8.4, "Heap del ejecutor: spark.executor.memory = 10 GB (10 240 MB)", ha="center", fontsize=9,
            color=TEXTO, fontweight="bold")
    x = 0.5
    # reservada 300 MB (dibujada más ancha para que se lea)
    _caja(ax, x, 3.0, 1.6, 4.2, "Reservada\n300 MB", GRIS, TEXTO, tam=7)
    x += 1.7
    ancho_util = 19.5 - x
    spark_w = ancho_util * 0.6
    _caja(ax, x, 5.2, spark_w / 2 - 0.05, 2.0, "Almacenamiento\n(caché, broadcast)\n2 982 MB", AQUA, tam=7.5)
    _caja(ax, x + spark_w / 2 + 0.05, 5.2, spark_w / 2 - 0.05, 2.0, "Ejecución\n(shuffle, join, sort)\n2 982 MB", AZUL, tam=7.5)
    ax.annotate("", xy=(x + spark_w / 2 + 1.2, 4.7), xytext=(x + spark_w / 2 - 1.2, 4.7),
                arrowprops=dict(arrowstyle="<->", color=NARANJA, lw=1.6))
    ax.text(x + spark_w / 2, 4.0, "frontera flexible: se prestan espacio", ha="center", fontsize=7.5, color=NARANJA)
    _caja(ax, x, 3.0, spark_w, 0.7, "Memoria de Spark = 0,6 × (10 240 − 300) = 5 964 MB", VIOLETA, tam=7.5)
    _caja(ax, x + spark_w + 0.1, 3.0, ancho_util - spark_w - 0.1, 4.2, "Memoria de\nusuario\n0,4 × 9 940\n= 3 976 MB",
          NARANJA, tam=7.5)
    ax.text(10, 1.6, "Fuera del heap: memoryOverhead = máx(384 MB, 10 %) para la JVM, Python y buffers nativos",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def linaje(destino):
    """Caché conserva el linaje; checkpoint lo corta."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 2.8), dpi=200)
    for ax, titulo in [(a1, "cache() / persist()"), (a2, "checkpoint()")]:
        ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
        ax.set_title(titulo, fontweight="bold", color=TEXTO, fontsize=10)
        for i, t in enumerate(["read", "filter", "join"]):
            _caja(ax, 0.2 + i * 2.5, 4.2, 2.1, 1.3, t, GRIS, TEXTO, tam=8)
            if i:
                _flecha(ax, 0.2 + i * 2.5 - 0.35, 4.85, 0.2 + i * 2.5 - 0.05, 4.85)
        _flecha(ax, 7.4, 4.85, 7.65, 4.85)
    _caja(a1, 7.7, 4.0, 2.2, 1.7, "datos en\ncaché", AQUA, tam=8)
    a1.text(5, 1.8, "Si se pierde una partición,\nse recalcula con el linaje", ha="center", fontsize=8, color=TEXTO_2)
    _caja(a2, 7.7, 4.0, 2.2, 1.7, "datos\nguardados", VIOLETA, tam=8)
    a2.add_patch(plt.Rectangle((0.05, 3.9), 7.3, 1.9, fill=False, ec=NARANJA, lw=1.6, ls="--"))
    a2.text(3.55, 6.1, "linaje descartado", ha="center", fontsize=8, color=NARANJA, fontweight="bold")
    a2.text(5, 1.8, "El plan nuevo empieza en los datos\nguardados: el linaje se olvida", ha="center", fontsize=8,
            color=TEXTO_2)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("memoria", memoria), ("linaje", linaje)]:
        rutas[k] = carpeta / f"b13_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig13"))
