"""Diagramas del Bloque 3 (entorno de desarrollo)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def opciones(destino):
    fig, ax = _lienzo(9, 3.0, (0, 21), (1.4, 8.3))
    datos = [
        ("SPARK LOCAL", "Tu computador\nJava 17/21 + Python 3.11+\npip install pyspark", "Gratis · control total\nSpark UI completa", AZUL),
        ("DATABRICKS FREE EDITION", "Navegador web\nServerless + Unity Catalog\nNada que instalar", "Gratis · cuotas diarias\nsin sparkContext", AQUA),
        ("AZURE DATABRICKS", "Suscripción de Azure\nClusters clásicos o serverless\nSeguridad empresarial", "De pago · producción\nauto-termination", VIOLETA),
    ]
    for i, (t, d, n, c) in enumerate(datos):
        x = 0.3 + i * 7
        _caja(ax, x, 5.6, 6.4, 2.4, t, c, tam=9)
        ax.text(x + 3.2, 4.2, d, ha="center", va="center", fontsize=8, color=TEXTO)
        ax.text(x + 3.2, 2.4, n, ha="center", va="center", fontsize=8, color=TEXTO_2, style="italic")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def clasico_vs_connect(destino):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.8), dpi=200)
    for ax in (a1, a2):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    a1.set_title("Spark clásico (Py4J)", fontsize=10, color=TEXTO)
    _caja(a1, 0.5, 6.0, 9.0, 3.2, "", "#e9f1fb", TEXTO)
    a1.text(5, 8.8, "Máquina del driver", ha="center", fontsize=8, color=TEXTO)
    _caja(a1, 0.9, 6.4, 3.6, 1.9, "Python\n(tu código)", NARANJA, tam=8)
    _caja(a1, 5.5, 6.4, 3.6, 1.9, "JVM\nDriver", AZUL, tam=8)
    _flecha(a1, 4.55, 7.35, 5.45, 7.35, estilo="<->")
    a1.text(5.0, 6.5, "Py4J", ha="center", fontsize=7, color=TEXTO_2)
    for i in range(3):
        _caja(a1, 0.6 + i * 3.2, 0.8, 2.8, 2.0, "Executor", AQUA, tam=8)
        _flecha(a1, 7.3, 6.35, 2.0 + i * 3.2, 2.9, color=AZUL)
    a2.set_title("Spark Connect (cliente-servidor)", fontsize=10, color=TEXTO)
    _caja(a2, 0.5, 6.4, 3.6, 2.6, "Cliente\nPython ligero\n(pyspark-client)", NARANJA, tam=8)
    _caja(a2, 5.6, 6.0, 4.0, 3.2, "", "#e9f1fb", TEXTO)
    a2.text(7.6, 8.8, "Cluster", ha="center", fontsize=8, color=TEXTO)
    _caja(a2, 5.9, 6.3, 3.4, 2.0, "Servidor\nSpark Connect\n+ Driver", AZUL, tam=7.5)
    _flecha(a2, 4.15, 7.5, 5.85, 7.5)
    a2.text(5.0, 7.7, "gRPC\nplan lógico", ha="center", va="bottom", fontsize=7, color=TEXTO_2)
    _flecha(a2, 5.85, 6.7, 4.15, 6.7)
    a2.text(5.0, 5.9, "resultados\n(Arrow)", ha="center", va="top", fontsize=7, color=TEXTO_2)
    for i in range(3):
        _caja(a2, 0.6 + i * 3.2, 0.8, 2.8, 2.0, "Executor", AQUA, tam=8)
        _flecha(a2, 7.6, 6.25, 2.0 + i * 3.2, 2.9, color=AZUL)
    fig.tight_layout(); fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def prioridad_config(destino):
    fig, ax = _lienzo(9, 3.4, (0, 20), (0, 8))
    niveles = [("1. Código: builder.config() / spark.conf.set()", AZUL, 16),
               ("2. spark-submit --conf", AQUA, 13),
               ("3. conf/spark-defaults.conf", VIOLETA, 10),
               ("4. Valor por defecto de Spark", GRIS, 7)]
    for i, (t, c, w) in enumerate(niveles):
        y = 6.2 - i * 1.8
        _caja(ax, 10 - w / 2, y, w, 1.5, t, c, TEXTO if c == GRIS else "white", tam=8.5)
    ax.text(0.2, 7.0, "más\nprioridad", fontsize=8, color=TEXTO_2)
    ax.text(0.2, 0.9, "menos\nprioridad", fontsize=8, color=TEXTO_2)
    _flecha(ax, 1.2, 1.9, 1.2, 6.8)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for nombre, fn in [("opciones", opciones), ("connect", clasico_vs_connect), ("prioridad", prioridad_config)]:
        rutas[nombre] = carpeta / f"{nombre}.png"
        fn(rutas[nombre])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig03"))
