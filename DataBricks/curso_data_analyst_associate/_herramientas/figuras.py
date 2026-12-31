"""Diagramas genéricos del curso: flujo, columnas y árbol de decisión."""
import textwrap

from figuras_comun import (AMARILLO, AQUA, AZUL, BRONCE, GRIS, NARANJA, ORO, PLATA, ROJO, SUAVE, TEXTO, TEXTO_2, VIOLETA,
                           caja, flecha, guardar, lienzo, marco, plt)

PALETA = [AZUL, NARANJA, AQUA, VIOLETA, AMARILLO, ROJO]


def _partir(t, n):
    return "\n".join("\n".join(textwrap.wrap(p, n, break_long_words=False)) or "" for p in t.split("\n"))


def flujo(destino, pasos, colores=None, detalle=None):
    """Cajas de izquierda a derecha con flechas. `detalle`: texto pequeño bajo cada caja."""
    n = len(pasos)
    ancho = 40 / n
    fig, ax = lienzo(9.5, 1.95 if detalle else 1.6, (0, 40), (2.2 if detalle else 4, 10))
    letras = int(ancho * 1.75)
    for i, p in enumerate(pasos):
        largo = max(map(len, p.split()))
        c = (colores or PALETA)[i % len(colores or PALETA)]
        caja(ax, i * ancho + 0.2, 5, ancho - 1.6, 4, _partir(p, letras), c,
             tam=8.5 if largo <= letras else 8.5 * letras / largo)
        if i < n - 1:
            flecha(ax, (i + 1) * ancho - 1.3, 7, (i + 1) * ancho + 0.15, 7)
        if detalle:
            ax.text(i * ancho + 0.2 + (ancho - 1.6) / 2, 4.4, _partir(detalle[i], int(ancho * 2.5)), ha="center", va="top",
                    fontsize=7.2, color=TEXTO_2)
    guardar(fig, destino)


def columnas(destino, cols, alto=3.4):
    """Tarjetas en columnas: [(título, [puntos])]."""
    n = len(cols)
    ancho = 40 / n
    fig, ax = lienzo(9.5, alto, (0, 40), (0, 10))
    for i, (t, puntos) in enumerate(cols):
        x = i * ancho + 0.2
        marco(ax, x, 0.1, ancho - 0.6, 9.6, "")
        caja(ax, x, 8.0, ancho - 0.6, 1.7, t, PALETA[i % 6], tam=9)
        letras = int(ancho * 2.45)
        texto = "\n".join("• " + "\n  ".join(textwrap.wrap(p, letras)) for p in puntos)
        ax.text(x + 0.3, 7.5, texto, ha="left", va="top", fontsize=7.6, color=TEXTO, linespacing=1.45)
    guardar(fig, destino)


def arbol(destino, reglas, titulo="Si necesitas...", alto=None):
    """Regla de decisión: [(necesidad, respuesta)]."""
    n = len(reglas)
    fig, ax = lienzo(9.5, alto or 0.5 * n + 0.4, (0, 40), (0, n * 2 + 0.6))
    ax.text(0.3, n * 2 + 0.2, titulo, fontsize=9, color=TEXTO_2, fontweight="bold")
    ax.text(26.2, n * 2 + 0.2, "Usa", fontsize=9, color=TEXTO_2, fontweight="bold")
    for i, (a, b) in enumerate(reglas):
        y = (n - 1 - i) * 2 + 0.2
        caja(ax, 0.2, y, 23.5, 1.5, _partir(a, 62), SUAVE, TEXTO, tam=7.8, negrita=False)
        flecha(ax, 23.9, y + 0.75, 25.9, y + 0.75)
        caja(ax, 26.1, y, 13.6, 1.5, _partir(b, 36), PALETA[i % 6], tam=7.8)
    guardar(fig, destino)
