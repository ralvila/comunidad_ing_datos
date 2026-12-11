"""Diagramas del Bloque 1 (matplotlib → PNG)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

AZUL, NARANJA, AQUA, AMARILLO, VIOLETA = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"
TEXTO, TEXTO_2, GRIS, SUAVE = "#191919", "#666666", "#d5dbe3", "#f3f6fa"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXTO})


def _caja(ax, x, y, w, h, texto, color, texto_color="white", tam=10, negrita=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec="white", lw=2))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", color=texto_color,
            fontsize=tam, fontweight="bold" if negrita else "normal", wrap=True)


def _lienzo(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    return fig, ax


def escalado(destino):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6), dpi=200)
    for ax in (a1, a2):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    a1.set_title("Escalar verticalmente (scale up)", fontweight="bold", color=TEXTO)
    _caja(a1, 1.5, 0.8, 2.2, 3.0, "Máquina\nnormal", GRIS, TEXTO)
    _caja(a1, 5.6, 0.8, 3.4, 8.2, "Máquina\nENORME\n\nmás RAM\nmás CPU\n$$$", NARANJA)
    a1.annotate("", xy=(5.4, 3.0), xytext=(3.9, 2.3), arrowprops=dict(arrowstyle="->", lw=2, color=TEXTO_2))
    a1.text(5, -0.4, "Límite físico y costo creciente", ha="center", color=TEXTO_2)
    a2.set_title("Escalar horizontalmente (scale out)", fontweight="bold", color=TEXTO)
    for i in range(3):
        for j in range(3):
            _caja(a2, 0.6 + j * 3.1, 0.8 + i * 2.9, 2.6, 2.4, "Nodo", AZUL, tam=9)
    a2.text(5, -0.4, "Se agregan máquinas normales: filosofía de Spark", ha="center", color=TEXTO_2)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def particiones(destino):
    fig, ax = _lienzo(9, 4.2, (0, 20), (0, 10))
    _caja(ax, 0.2, 3.5, 3.2, 3, "Datos\n(1 archivo\ngrande)", GRIS, TEXTO)
    colores = [AZUL, AQUA, VIOLETA, NARANJA]
    for i, c in enumerate(colores):
        y = 8.2 - i * 2.2
        _caja(ax, 5, y, 3, 1.6, f"Partición {i}", c, tam=9)
        ax.annotate("", xy=(4.9, y + 0.8), xytext=(3.5, 5), arrowprops=dict(arrowstyle="->", color=TEXTO_2))
        _caja(ax, 9.6, y, 3.4, 1.6, f"Tarea {i}\n(1 core)", c, tam=9)
        ax.annotate("", xy=(9.5, y + 0.8), xytext=(8.1, y + 0.8), arrowprops=dict(arrowstyle="->", color=TEXTO_2))
        ax.annotate("", xy=(15.3, 5), xytext=(13.1, y + 0.8), arrowprops=dict(arrowstyle="->", color=TEXTO_2))
    _caja(ax, 15.4, 3.5, 4.3, 3, "Driver combina\nlos resultados\nparciales", TEXTO)
    ax.text(6.5, 0.0, "1. Dividir", ha="center", color=TEXTO_2, fontweight="bold")
    ax.text(11.3, 0.0, "2. Procesar en paralelo", ha="center", color=TEXTO_2, fontweight="bold")
    ax.text(17.5, 0.0, "3. Combinar", ha="center", color=TEXTO_2, fontweight="bold")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def ecosistema(destino):
    fig, ax = _lienzo(9, 4.6, (0, 20), (0, 10.5))
    modulos = [("Spark SQL\n+ DataFrames", AZUL), ("Structured\nStreaming", AQUA), ("MLlib", VIOLETA),
               ("Pandas API\non Spark", NARANJA), ("GraphX", AMARILLO)]
    for i, (t, c) in enumerate(modulos):
        _caja(ax, 0.2 + i * 3.96, 6.2, 3.76, 2.6, t, c, tam=9.5)
    _caja(ax, 0.2, 3.4, 19.6, 2.4, "Spark Core: scheduler, gestión de memoria, tolerancia a fallos, RDDs", TEXTO, tam=10.5)
    _caja(ax, 0.2, 0.6, 19.6, 2.4, "Cluster manager: Standalone · YARN · Kubernetes · Databricks", GRIS, TEXTO, tam=10)
    ax.text(10, 9.6, "Spark Connect: cliente ligero (Python, Scala...) ⇄ servidor Spark remoto (gRPC)",
            ha="center", color=TEXTO_2, fontsize=9.5, style="italic")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def arquitecturas(destino):
    fig, ax = _lienzo(9, 3.4, (0, 21), (0, 8))
    datos = [("Data Warehouse", "Tablas con esquema\nSQL rápido\nCaro, poco flexible", GRIS, TEXTO),
             ("Data Lake", "Archivos baratos\nCualquier formato\nSin ACID ni calidad", AZUL, "white"),
             ("Lakehouse", "Lago + tablas ACID\n(Delta Lake)\nBI + ML en un lugar", AQUA, "white")]
    for i, (tit, desc, c, tc) in enumerate(datos):
        x = 0.3 + i * 7
        _caja(ax, x, 0.5, 6.2, 6.8, "", c, tc)
        ax.text(x + 3.1, 6.1, tit, ha="center", va="center", color=tc, fontsize=12, fontweight="bold")
        ax.text(x + 3.1, 3.2, desc, ha="center", va="center", color=tc, fontsize=10)
        if i < 2:
            ax.annotate("", xy=(x + 6.95, 3.9), xytext=(x + 6.35, 3.9),
                        arrowprops=dict(arrowstyle="->", lw=2, color=TEXTO_2))
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def linea_tiempo(destino):
    hitos = [(2004, "Paper\nMapReduce"), (2006, "Apache\nHadoop"), (2009, "Spark nace\nen Berkeley"),
             (2013, "Apache +\nDatabricks"), (2016, "Spark 2.0\nDataFrames"), (2020, "Spark 3.0\nAQE"),
             (2025, "Spark 4.0\nSpark Connect")]
    fig, ax = plt.subplots(figsize=(9, 2.4), dpi=200)
    ax.axhline(0, color=GRIS, lw=3, zorder=1)
    for i, (anio, txt) in enumerate(hitos):
        c = AZUL if anio >= 2009 else TEXTO_2
        ax.scatter([anio], [0], s=90, color=c, zorder=3, edgecolor="white", linewidth=2)
        dy = 0.55 if i % 2 == 0 else -0.55
        ax.text(anio, dy, txt, ha="center", va="center", fontsize=8.5, color=TEXTO)
        ax.text(anio, -dy * 0.35, str(anio), ha="center", va="center", fontsize=8, color=TEXTO_2,
                fontweight="bold")
    ax.set_xlim(2002.5, 2026.5); ax.set_ylim(-1, 1); ax.axis("off")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def pesos_examen(destino):
    secciones = [("Desarrollo con la API de DataFrames", 30), ("Arquitectura y componentes", 20),
                 ("Uso de Spark SQL", 20), ("Troubleshooting y tuning", 10),
                 ("Structured Streaming", 10), ("Spark Connect", 5), ("Pandas API on Spark", 5)]
    nombres = [s for s, _ in secciones][::-1]
    valores = [v for _, v in secciones][::-1]
    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=200)
    barras = ax.barh(nombres, valores, color=AZUL, height=0.6)
    for b, v in zip(barras, valores):
        ax.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2, f"{v} %", va="center",
                color=TEXTO, fontsize=9)
    ax.set_xlim(0, 35)
    for lado in ("top", "right", "bottom"):
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color(GRIS)
    ax.tick_params(axis="x", bottom=False, labelbottom=False)
    ax.tick_params(axis="y", colors=TEXTO, length=0)
    ax.set_title("Peso de cada sección en el examen (guía oficial, agosto 2026)", fontsize=10,
                 color=TEXTO, loc="left")
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for nombre, fn in [("escalado", escalado), ("particiones", particiones), ("ecosistema", ecosistema),
                       ("arquitecturas", arquitecturas), ("linea_tiempo", linea_tiempo),
                       ("pesos_examen", pesos_examen)]:
        rutas[nombre] = carpeta / f"{nombre}.png"
        fn(rutas[nombre])
    return rutas
