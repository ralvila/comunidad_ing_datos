"""Diagramas del Bloque 2 (arquitectura de Spark)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AMARILLO, AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo


def _flecha(ax, x1, y1, x2, y2, texto=None, color=TEXTO_2, estilo="->", desplaz=0.3):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle=estilo, lw=1.6, color=color))
    if texto:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + desplaz, texto, ha="center", va="bottom", fontsize=8,
                color=TEXTO_2)


def arquitectura(destino):
    fig, ax = _lienzo(9, 4.8, (0, 20), (0, 11))
    _caja(ax, 0.3, 6.5, 5.6, 4, "DRIVER\n\nSparkSession\nDAG Scheduler\nTask Scheduler", AZUL, tam=9.5)
    _caja(ax, 8.2, 8.2, 6.4, 2.3, "CLUSTER MANAGER\nYARN · Kubernetes · Standalone", GRIS, TEXTO, tam=8.5)
    for i in range(3):
        x = 0.3 + i * 6.6
        _caja(ax, x, 0.4, 6.0, 4.6, "", "#e9f1fb", TEXTO)
        ax.text(x + 3.0, 4.6, f"Worker node {i + 1}", ha="center", va="center", fontsize=9, color=TEXTO,
                fontweight="bold")
        _caja(ax, x + 0.4, 0.8, 5.2, 3.2, "", AQUA)
        ax.text(x + 3.0, 3.6, "EXECUTOR (JVM)", ha="center", color="white", fontsize=8.5, fontweight="bold")
        for j in range(3):
            _caja(ax, x + 0.7 + j * 1.6, 1.1, 1.4, 1.2, "Task", NARANJA, tam=7.5)
        ax.text(x + 3.0, 2.65, "caché / memoria", ha="center", color="white", fontsize=7.5)
    _flecha(ax, 5.9, 9.3, 8.1, 9.3)
    ax.text(7.0, 9.6, "1. pide\nrecursos", ha="center", fontsize=7.5, color=TEXTO_2)
    _flecha(ax, 11.4, 8.1, 11.4, 5.1)
    ax.text(11.6, 6.5, "2. lanza\nexecutors", fontsize=7.5, color=TEXTO_2)
    for i in range(3):
        _flecha(ax, 3.1, 6.4, 0.3 + i * 6.6 + 3.0, 5.1, color=AZUL)
    ax.text(15.2, 6.9, "3. el driver envía tareas\n    y recibe resultados", fontsize=8, color=AZUL)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def jerarquia(destino):
    fig, ax = _lienzo(9, 4.2, (0, 20), (0, 10))
    _caja(ax, 0.2, 7.8, 19.6, 1.8, "Acción  →  JOB  (por ejemplo: df.groupBy(...).count().show())", AZUL, tam=10)
    _caja(ax, 0.2, 4.6, 9.4, 2.4, "STAGE 0\nleer + filter + select (narrow)", AQUA, tam=9)
    _caja(ax, 10.4, 4.6, 9.4, 2.4, "STAGE 1\nagregación final (después del shuffle)", VIOLETA, tam=9)
    _flecha(ax, 9.65, 5.8, 10.35, 5.8)
    ax.text(10.0, 7.15, "shuffle", ha="center", fontsize=8, color=TEXTO_2)
    for i in range(4):
        _caja(ax, 0.4 + i * 2.3, 1.2, 2.0, 2.4, f"Task\n{i}", NARANJA, tam=8.5)
    for i in range(3):
        _caja(ax, 10.8 + i * 3.0, 1.2, 2.6, 2.4, f"Task\n{i}", NARANJA, tam=8.5)
    ax.text(4.9, 0.3, "1 tarea por partición de entrada", ha="center", fontsize=8.5, color=TEXTO_2)
    ax.text(15.1, 0.3, "1 tarea por partición de shuffle", ha="center", fontsize=8.5, color=TEXTO_2)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def narrow_wide(destino):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6), dpi=200)
    for ax, titulo in ((a1, "Narrow (estrecha): filter, select, withColumn"),
                       (a2, "Wide (amplia): groupBy, join, orderBy, distinct")):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
        ax.set_title(titulo, fontsize=9.5, fontweight="bold", color=TEXTO)
        for i in range(3):
            _caja(ax, 0.8, 7.2 - i * 3.2, 2.6, 2.2, f"P{i}", AZUL, tam=9)
            _caja(ax, 6.6, 7.2 - i * 3.2, 2.6, 2.2, f"P{i}'", AQUA if ax is a1 else VIOLETA, tam=9)
    for i in range(3):
        _flecha(a1, 3.5, 8.3 - i * 3.2, 6.5, 8.3 - i * 3.2)
        for j in range(3):
            _flecha(a2, 3.5, 8.3 - i * 3.2, 6.5, 8.3 - j * 3.2, color=NARANJA)
    a1.text(5, -0.3, "Cada partición de salida depende de UNA de entrada.\nSin movimiento de datos: mismo stage.",
            ha="center", fontsize=8, color=TEXTO_2)
    a2.text(5, -0.3, "Cada partición de salida depende de MUCHAS.\nHay shuffle por la red: nuevo stage.",
            ha="center", fontsize=8, color=TEXTO_2)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def shuffle(destino):
    fig, ax = _lienzo(9, 3.6, (0, 20), (0, 9))
    colores = {"CO": AZUL, "MX": NARANJA, "ES": AQUA}
    filas = [["CO", "MX", "ES", "CO"], ["MX", "MX", "CO", "ES"], ["ES", "CO", "MX", "ES"]]
    for i, fila in enumerate(filas):
        y = 6.6 - i * 2.9
        ax.text(0.2, y + 0.8, f"Map {i}", fontsize=8.5, color=TEXTO, fontweight="bold")
        for j, k in enumerate(fila):
            _caja(ax, 1.8 + j * 1.3, y, 1.1, 1.6, k, colores[k], tam=7.5)
    for i, k in enumerate(["CO", "MX", "ES"]):
        y = 6.6 - i * 2.9
        _caja(ax, 13.5, y, 4.8, 1.6, f"Reduce {i}: todas las {k}", colores[k], tam=8.5)
        for fy in range(3):
            _flecha(ax, 7.2, 7.4 - fy * 2.9, 13.4, y + 0.8, color=colores[k])
    ax.text(10.3, 8.6, "Shuffle: escribir en disco local + enviar por la red", ha="center", fontsize=9,
            color=TEXTO, fontweight="bold")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def modos_despliegue(destino):
    fig, axs = plt.subplots(1, 3, figsize=(9, 2.4), dpi=200)
    datos = [("Local", "Todo en una máquina:\ndriver y executor\nen el mismo proceso.\n\nmaster('local[*]')", GRIS, TEXTO),
             ("Client", "El driver corre donde\nse lanza la app (tu PC,\nun notebook). Executors\nen el cluster.", AZUL, "white"),
             ("Cluster", "El driver corre DENTRO\ndel cluster, en un nodo\nworker. Ideal para\njobs de producción.", AQUA, "white")]
    for ax, (t, d, c, tc) in zip(axs, datos):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
        _caja(ax, 0.3, 0.3, 9.4, 9.4, "", c, tc)
        ax.text(5, 8.2, f"Modo {t}", ha="center", fontsize=11, fontweight="bold", color=tc)
        ax.text(5, 4.4, d, ha="center", va="center", fontsize=8.5, color=tc)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def spark_ui(destino):
    fig, ax = _lienzo(9, 2.6, (0, 20), (0, 5))
    pestañas = [("Jobs", "Un job por acción;\nduración y estado"), ("Stages", "Tareas, shuffle\nread/write, skew"),
                ("Storage", "DataFrames\nen caché"), ("Environment", "Configuración\ndel Spark"),
                ("Executors", "Memoria, GC,\ntareas fallidas"), ("SQL", "Plan físico\nde cada consulta")]
    for i, (t, d) in enumerate(pestañas):
        _caja(ax, 0.2 + i * 3.3, 3.0, 3.1, 1.6, t, AZUL, tam=8.5)
        ax.text(0.2 + i * 3.3 + 1.55, 1.6, d, ha="center", va="center", fontsize=7.8, color=TEXTO)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for nombre, fn in [("arquitectura", arquitectura), ("jerarquia", jerarquia), ("narrow_wide", narrow_wide),
                       ("shuffle", shuffle), ("modos", modos_despliegue), ("spark_ui", spark_ui)]:
        rutas[nombre] = carpeta / f"{nombre}.png"
        fn(rutas[nombre])
    return rutas
