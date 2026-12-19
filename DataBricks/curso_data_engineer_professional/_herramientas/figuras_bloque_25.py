"""Diagramas del Bloque 25 (simulacros)."""
from pathlib import Path

import matplotlib.pyplot as plt

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo
from simulacros import DISTRIBUCION


def ciclo(destino):
    """Ciclo de estudio con los simulacros."""
    fig, ax = lienzo(9, 3.0, (0, 20), (0, 7))
    pasos = [("1. Presentar\n120 min, sin ayuda", AZUL), ("2. Corregir\ncon el\nsolucionario", VIOLETA),
             ("3. Verificar\nen Databricks\n(notebook)", AQUA), ("4. Repasar\nel bloque de\ncada fallo", NARANJA)]
    for i, (t, c) in enumerate(pasos):
        caja(ax, 0.3 + i * 5.0, 3.0, 4.2, 2.2, t, c, tam=8)
        if i:
            flecha(ax, 0.3 + i * 5.0 - 0.75, 4.1, 0.3 + i * 5.0 - 0.05, 4.1)
    ax.annotate("", xy=(2.4, 2.9), xytext=(17.4, 2.9),
                arrowprops=dict(arrowstyle="->", lw=1.6, color=TEXTO_2, connectionstyle="arc3,rad=-0.25"))
    ax.text(10, 0.5, "Siguiente simulacro una semana después: A → B → C (examen final). Meta: 80 % o más.",
            ha="center", fontsize=8, color=TEXTO)
    ax.text(10, 6.4, "Un simulacro solo sirve si se analiza cada error", ha="center", fontsize=9,
            color=TEXTO_2, fontweight="bold")
    guardar(fig, destino)


def distribucion(destino):
    """Preguntas por sección en cada simulacro (60)."""
    pesos = {"1.": 23, "2.": 12, "3.": 12, "4.": 10, "5.": 15, "6.": 8, "7.": 5, "8.": 10, "9.": 5}
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=200)
    nombres = list(DISTRIBUCION)[::-1]
    valores = [DISTRIBUCION[n] for n in nombres]
    barras = ax.barh(nombres, valores, color=AZUL, height=0.6)
    for b, v, n in zip(barras, valores, nombres):
        ax.text(b.get_width() + 0.2, b.get_y() + b.get_height() / 2, f"{v} preguntas · peso oficial {pesos[n[:2]]} %",
                va="center", fontsize=8, color=TEXTO)
    ax.set_xlim(0, 22)
    ax.set_xlabel("Preguntas por simulacro (de 60)", fontsize=8, color=TEXTO_2)
    ax.tick_params(labelsize=8, colors=TEXTO)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(GRIS)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("ciclo", ciclo), ("distribucion", distribucion)]:
        rutas[k] = carpeta / f"b25_{k}.png"
        fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig25"))
