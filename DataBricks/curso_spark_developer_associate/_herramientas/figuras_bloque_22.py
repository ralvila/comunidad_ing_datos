"""Diagramas del Bloque 22 (simulacros adicionales)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figuras_bloque_01 import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, _caja, _lienzo
from figuras_bloque_02 import _flecha


def ciclo(destino):
    """Ciclo de estudio con los simulacros."""
    fig, ax = _lienzo(9, 3.0, (0, 20), (0, 7))
    pasos = [("1. Presentar\n90 min, sin ayuda", AZUL), ("2. Corregir\ncon el\nsolucionario", VIOLETA),
             ("3. Verificar\nen Spark\n(notebook)", AQUA), ("4. Repasar\nel bloque de\ncada fallo", NARANJA)]
    for i, (t, c) in enumerate(pasos):
        _caja(ax, 0.3 + i * 5.0, 3.0, 4.2, 2.2, t, c, tam=8)
        if i:
            _flecha(ax, 0.3 + i * 5.0 - 0.75, 4.1, 0.3 + i * 5.0 - 0.05, 4.1)
    ax.annotate("", xy=(2.4, 2.9), xytext=(17.4, 2.9),
                arrowprops=dict(arrowstyle="->", lw=1.6, color=TEXTO_2, connectionstyle="arc3,rad=-0.25"))
    ax.text(10, 0.5, "Siguiente simulacro una semana después: A → B → examen final del curso. Meta: 80 % o más.",
            ha="center", fontsize=8, color=TEXTO)
    ax.text(10, 6.4, "Un simulacro solo sirve si se analiza cada error", ha="center", fontsize=9,
            color=TEXTO_2, fontweight="bold")
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def distribucion(destino):
    """Peso de cada sección en el examen (45 preguntas)."""
    secciones = [("Developing DataFrame/Dataset API Applications", 14), ("Apache Spark Architecture and Components", 9),
                 ("Using Spark SQL", 9), ("Structured Streaming", 5), ("Troubleshooting and Tuning", 4),
                 ("Using Spark Connect to Deploy Applications", 2), ("Using Pandas API on Spark", 2)]
    fig, ax = plt.subplots(figsize=(8, 3.0), dpi=200)
    nombres = [s for s, _ in secciones][::-1]
    valores = [n for _, n in secciones][::-1]
    barras = ax.barh(nombres, valores, color=AZUL, height=0.6)
    for b, v in zip(barras, valores):
        ax.text(b.get_width() + 0.2, b.get_y() + b.get_height() / 2, f"{v} ({v / 45:.0%})", va="center",
                fontsize=8, color=TEXTO)
    ax.set_xlim(0, 17)
    ax.set_xlabel("Preguntas (de 45)", fontsize=8, color=TEXTO_2)
    ax.tick_params(labelsize=8, colors=TEXTO)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(GRIS)
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("ciclo", ciclo), ("distribucion", distribucion)]:
        rutas[k] = carpeta / f"b22_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig22"))
