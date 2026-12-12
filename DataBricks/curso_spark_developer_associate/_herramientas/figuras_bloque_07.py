"""Diagramas del Bloque 7 (joins)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def tipos_join(destino):
    """Seis diagramas de Venn: qué filas conserva cada tipo de join."""
    tipos = [("inner", "Solo coincidencias", (False, True, False)),
             ("left", "Todo A + coincidencias", (True, True, False)),
             ("right", "Todo B + coincidencias", (False, True, True)),
             ("full / outer", "Todo A y todo B", (True, True, True)),
             ("left_semi", "Filas de A con pareja\n(solo columnas de A)", (False, True, False)),
             ("left_anti", "Filas de A sin pareja", (True, False, False))]
    fig, axes = plt.subplots(2, 3, figsize=(9, 5), dpi=200)
    for ax, (nombre, desc, (sa, sab, sb)) in zip(axes.flat, tipos):
        ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off"); ax.set_aspect("equal")
        semi = nombre in ("left_semi", "left_anti")
        ca = AZUL if not semi else VIOLETA
        # Relleno por regiones con dos círculos y un recorte simple
        a = Circle((3.8, 3.8), 2.2, fc=ca if sa else "white", ec=TEXTO, lw=1.2, alpha=0.85 if sa else 1)
        b = Circle((6.2, 3.8), 2.2, fc=AQUA if sb else "white", ec=TEXTO, lw=1.2, alpha=0.85 if sb else 1)
        ax.add_patch(a); ax.add_patch(b)
        inter = Circle((6.2, 3.8), 2.2, fc=NARANJA if sab else "white", ec="none", lw=0)
        inter.set_clip_path(Circle((3.8, 3.8), 2.2, transform=ax.transData))
        ax.add_patch(inter)
        ax.add_patch(Circle((3.8, 3.8), 2.2, fc="none", ec=TEXTO, lw=1.2))
        ax.add_patch(Circle((6.2, 3.8), 2.2, fc="none", ec=TEXTO, lw=1.2))
        ax.text(2.7, 3.8, "A", ha="center", va="center", fontsize=10, fontweight="bold", color=TEXTO)
        ax.text(7.3, 3.8, "B", ha="center", va="center", fontsize=10, fontweight="bold", color=TEXTO)
        ax.text(5, 6.6, nombre, ha="center", fontsize=10, fontweight="bold", color=TEXTO)
        ax.text(5, 0.7, desc, ha="center", va="center", fontsize=7.5, color=TEXTO_2)
    fig.tight_layout()
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def estrategias(destino):
    """Broadcast hash join frente a sort-merge join."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.8), dpi=200)
    for ax in (a1, a2):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    a1.set_title("Broadcast hash join", fontweight="bold", color=TEXTO, fontsize=10)
    _caja(a1, 3.5, 8.0, 3, 1.2, "tabla pequeña", AQUA, tam=8)
    for i in range(3):
        x = 0.4 + i * 3.2
        _caja(a1, x, 2.6, 2.9, 1.3, f"partición {i + 1}\ntabla grande", AZUL, tam=7.5)
        _caja(a1, x, 4.1, 2.9, 0.9, "copia", AQUA, tam=7.5)
        _flecha(a1, 5, 7.9, x + 1.45, 5.1)
    a1.text(5, 1.2, "Sin shuffle de la tabla grande:\nla pequeña viaja a cada executor",
            ha="center", fontsize=8, color=TEXTO_2)
    a2.set_title("Sort-merge join", fontweight="bold", color=TEXTO, fontsize=10)
    _caja(a2, 0.5, 8.0, 3.8, 1.2, "tabla A", AZUL, tam=8)
    _caja(a2, 5.7, 8.0, 3.8, 1.2, "tabla B", VIOLETA, tam=8)
    _caja(a2, 0.5, 5.4, 9, 1.1, "SHUFFLE por la clave (ambas tablas)", NARANJA, tam=8)
    _flecha(a2, 2.4, 7.9, 2.4, 6.6); _flecha(a2, 7.6, 7.9, 7.6, 6.6)
    for i in range(3):
        x = 0.4 + i * 3.2
        _caja(a2, x, 2.6, 2.9, 1.6, f"clave {'ABC'[i]}\nordenar + mezclar", GRIS, TEXTO, tam=7.5)
        _flecha(a2, 5, 5.3, x + 1.45, 4.3)
    a2.text(5, 1.2, "Escala con dos tablas grandes,\npero mueve todos los datos",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.tight_layout()
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta: Path) -> dict:
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"tipos": carpeta / "b07_tipos.png", "estrategias": carpeta / "b07_estrategias.png"}
    tipos_join(rutas["tipos"])
    estrategias(rutas["estrategias"])
    return rutas


if __name__ == "__main__":
    print(generar_todas(Path("/tmp/fig07")))
