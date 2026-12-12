"""Diagramas del Bloque 20 (desarrollo en Databricks)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def unity_catalog(destino):
    """Jerarquía de Unity Catalog."""
    fig, ax = _lienzo(9, 3.2, (0, 20), (0, 7.5))
    _caja(ax, 7.5, 6.0, 5.0, 1.2, "metastore", GRIS, TEXTO, tam=8.5)
    _caja(ax, 7.5, 4.2, 5.0, 1.2, "catálogo · workspace", VIOLETA, tam=8.5)
    _caja(ax, 7.5, 2.4, 5.0, 1.2, "esquema · curso_spark", AZUL, tam=8.5)
    _flecha(ax, 10, 5.95, 10, 5.45)
    _flecha(ax, 10, 4.15, 10, 3.65)
    hijos = [("tablas / vistas", 1.0), ("volúmenes", 6.0), ("funciones", 11.0), ("modelos", 16.0)]
    for t, x in hijos:
        _caja(ax, x, 0.4, 3.6, 1.2, t, AQUA, tam=8)
        _flecha(ax, 10, 2.35, x + 1.8, 1.65)
    ax.text(0.2, 6.5, "workspace.curso_spark.ventas", fontsize=8, color=NARANJA, family="monospace")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def delta(destino):
    """Tabla Delta: Parquet + registro de transacciones con versiones."""
    fig, ax = _lienzo(9, 2.8, (0, 20), (0, 6.5))
    ops = ["v0 CREATE", "v1 UPDATE", "v2 DELETE", "v3 MERGE", "v4 RESTORE"]
    for i, t in enumerate(ops):
        _caja(ax, 0.3 + i * 4.0, 3.6, 3.5, 1.4, t, AZUL if i < 4 else NARANJA, tam=8)
        if i:
            _flecha(ax, 0.3 + i * 4.0 - 0.45, 4.3, 0.3 + i * 4.0 - 0.05, 4.3)
    ax.text(10, 5.6, "_delta_log/ (registro de transacciones JSON + checkpoints)", ha="center", fontsize=8,
            color=TEXTO)
    for i in range(6):
        _caja(ax, 1.5 + i * 2.9, 1.0, 2.4, 1.2, f"part-{i}.parquet", GRIS, TEXTO, tam=7)
    ax.text(10, 0.3, "Los datos son Parquet; el log dice qué archivos forman cada versión (time travel)",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("uc", unity_catalog), ("delta", delta)]:
        rutas[k] = carpeta / f"b20_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig20"))
