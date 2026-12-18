"""Utilidades comunes para los diagramas del curso (matplotlib → PNG)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

AZUL, NARANJA, AQUA, AMARILLO, VIOLETA = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"
ROJO = "#ec4647"
BRONCE, PLATA, ORO = "#b0703c", "#8f9bb0", "#d4a017"
TEXTO, TEXTO_2, GRIS, SUAVE = "#191919", "#666666", "#d5dbe3", "#f3f6fa"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXTO})


def caja(ax, x, y, w, h, texto, color, texto_color="white", tam=10, negrita=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec="white", lw=2))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", color=texto_color,
            fontsize=tam, fontweight="bold" if negrita else "normal")


def marco(ax, x, y, w, h, titulo, color=GRIS, tam=9):
    """Rectángulo de fondo (sin relleno fuerte) con título arriba a la izquierda."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=SUAVE, ec=color, lw=1.5))
    ax.text(x + 0.25, y + h - 0.25, titulo, ha="left", va="top", fontsize=tam, color=TEXTO_2,
            fontweight="bold")


def lienzo(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    return fig, ax


def flecha(ax, x1, y1, x2, y2, texto=None, color=TEXTO_2, estilo="->", desplaz=0.3, tam=8):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle=estilo, lw=1.6, color=color))
    if texto:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + desplaz, texto, ha="center", va="bottom", fontsize=tam,
                color=TEXTO_2)


def guardar(fig, destino):
    fig.savefig(destino, bbox_inches="tight")
    plt.close(fig)
