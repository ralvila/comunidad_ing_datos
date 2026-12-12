"""Diagramas del Bloque 15 (optimización de rendimiento)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def sesgo(destino):
    """Duración de tareas con sesgo y con salting."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.0), dpi=200, sharey=True)
    sin = [369, 369, 359, 350, 345, 340, 13314]
    con = [369, 369, 359, 350, 345, 340] + [1704, 1680, 1650, 1660, 1670, 1640, 1655, 1655]
    a1.bar(range(len(sin)), sin, color=[AZUL] * 6 + [NARANJA], width=0.8)
    a1.set_title("Sin sal: una tarea con 13 314 filas", fontsize=9, color=TEXTO, fontweight="bold")
    a2.bar(range(len(con)), con, color=[AZUL] * 6 + [AQUA] * 8, width=0.8)
    a2.set_title("Con sal (8): la clave nula en 8 tareas", fontsize=9, color=TEXTO, fontweight="bold")
    for ax in (a1, a2):
        ax.set_xticks([]); ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors=TEXTO_2, labelsize=7)
    a1.set_ylabel("filas por tarea", fontsize=8, color=TEXTO_2)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def poda(destino):
    """Poda de particiones: solo se abre la carpeta filtrada."""
    fig, ax = _lienzo(9, 3.0, (0, 20), (0, 7))
    ax.text(10, 6.5, "spark.read.parquet(ruta).filter(\"metodo_pago = 'efectivo'\")", ha="center", fontsize=8.5,
            color=TEXTO, family="monospace")
    valores = ["billetera_digital", "efectivo", "tarjeta_credito", "tarjeta_debito", "transferencia"]
    for i, v in enumerate(valores):
        color, tc = (AQUA, "white") if v == "efectivo" else (GRIS, TEXTO)
        _caja(ax, 0.3 + i * 3.95, 2.6, 3.6, 2.0, f"metodo_pago=\n{v}", color, tc, tam=7.5)
    ax.text(10, 1.3, "Solo se lee la carpeta que cumple el filtro (PartitionFilters); las demás ni se abren",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("sesgo", sesgo), ("poda", poda)]:
        rutas[k] = carpeta / f"b15_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig15"))
