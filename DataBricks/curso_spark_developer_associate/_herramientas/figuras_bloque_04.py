"""Diagramas del Bloque 4 (DataFrames)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def distribuido(destino):
    fig, ax = _lienzo(9, 3.8, (0, 20), (0, 9))
    _caja(ax, 0.3, 6.6, 5.4, 1.2, "id_venta | canal | cantidad", AZUL, tam=8)
    filas = ["1 | tienda | 1", "2 | tienda | 1", "3 | web | 2", "4 | app | 1", "5 | web | 3", "6 | tienda | 2"]
    colores = [AQUA, AQUA, VIOLETA, VIOLETA, NARANJA, NARANJA]
    for i, (f, c) in enumerate(zip(filas, colores)):
        _caja(ax, 0.3, 5.7 - i * 0.95, 5.4, 0.8, f, c, tam=7.5)
    ax.text(3.0, 8.3, "DataFrame lógico (lo que ves)", ha="center", fontsize=8.5, color=TEXTO)
    for j, (c, n) in enumerate([(AQUA, "Partición 0"), (VIOLETA, "Partición 1"), (NARANJA, "Partición 2")]):
        x = 8.2 + j * 4.0
        _caja(ax, x, 1.0, 3.5, 5.5, "", "#e9f1fb", TEXTO)
        ax.text(x + 1.75, 6.0, f"Executor {j + 1}", ha="center", fontsize=8, color=TEXTO, fontweight="bold")
        _caja(ax, x + 0.3, 2.4, 2.9, 2.6, f"{n}\n2 filas", c, tam=8)
    ax.text(14.2, 8.3, "Distribución física (lo que hace Spark)", ha="center", fontsize=8.5, color=TEXTO)
    _flecha(ax, 5.9, 4.0, 8.0, 4.0)
    ax.text(14.2, 0.2, "Cada partición la procesa una tarea, en paralelo", ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def complejos(destino):
    fig, ax = _lienzo(9, 3.4, (0, 20), (0, 8))
    _caja(ax, 0.3, 5.6, 6.0, 2.0, "STRUCT\nproveedor\n{nombre, pais}", AZUL, tam=8.5)
    _caja(ax, 7.0, 5.6, 6.0, 2.0, "ARRAY\netiquetas\n[\"popular\", \"eco\"]", AQUA, tam=8.5)
    _caja(ax, 13.7, 5.6, 6.0, 2.0, "MAP\natributos\n{\"color\" -> \"rojo\"}", VIOLETA, tam=8.5)
    textos = [
        "F.col(\"proveedor.pais\")\nF.col(\"proveedor\").getField(\"pais\")\nselect(\"proveedor.*\")",
        "F.col(\"etiquetas\")[0]\nF.size(\"etiquetas\")\nF.explode(\"etiquetas\")",
        "F.col(\"atributos\")[\"color\"]\nF.map_keys(\"atributos\")\nF.map_values(\"atributos\")",
    ]
    for i, t in enumerate(textos):
        ax.text(3.3 + i * 6.7, 3.2, t, ha="center", va="center", fontsize=7.8, color=TEXTO, family="DejaVu Sans Mono")
    ax.text(10, 0.6, "Campos con nombre fijo · lista ordenada del mismo tipo · pares clave-valor",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for nombre, fn in [("distribuido", distribuido), ("complejos", complejos)]:
        rutas[nombre] = carpeta / f"{nombre}.png"
        fn(rutas[nombre])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig04"))
