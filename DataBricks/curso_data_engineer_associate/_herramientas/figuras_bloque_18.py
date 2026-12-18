"""Diagramas del Bloque 18 (Git folders)."""
from pathlib import Path

import matplotlib.patches as mp

from figuras_comun import (AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar,
                           lienzo)


def ramas(destino):
    """main y una rama de funcionalidad con su merge."""
    fig, ax = lienzo(9.5, 2.6, (0, 30), (0, 8))
    ax.plot([1, 29], [5.5, 5.5], color=AZUL, lw=3, zorder=1)
    ax.plot([8, 11, 20, 23], [5.5, 2.5, 2.5, 5.5], color=NARANJA, lw=3, zorder=1)
    for x, y, c in [(2, 5.5, AZUL), (8, 5.5, AZUL), (13, 2.5, NARANJA), (17, 2.5, NARANJA), (23, 5.5, VIOLETA),
                    (27, 5.5, AZUL)]:
        ax.add_patch(mp.Circle((x, y), 0.55, color=c, zorder=2))
    ax.text(1, 6.6, "main", fontsize=9, color=AZUL, fontweight="bold")
    ax.text(12, 0.9, "feature/canal: commits", fontsize=8.4, color=NARANJA, fontweight="bold")
    ax.text(23, 6.8, "merge\n(pull request)", fontsize=8, color=VIOLETA, ha="center")
    ax.text(8, 6.6, "crear rama", fontsize=8, color=TEXTO_2, ha="center")
    ax.text(27, 4.0, "pull", fontsize=8, color=TEXTO_2, ha="center")
    guardar(fig, destino)


def cicd(destino):
    """Flujo de CI/CD con Git folders y bundles."""
    fig, ax = lienzo(9.5, 2.8, (0, 30), (0, 8.5))
    pasos = [("Git folder\npersonal (rama)", AZUL), ("Commit &\npush", AZUL), ("Pull request\n+ revisión", VIOLETA),
             ("CI: pruebas\ny validate", AMARILLO), ("Merge\na main", VIOLETA), ("CD: deploy\nstaging → prod", AQUA)]
    for i, (t, c) in enumerate(pasos):
        x = 0.2 + i * 5.0
        caja(ax, x, 4.2, 4.3, 2.4, t, c, TEXTO if c == AMARILLO else "white", tam=7.8)
        if i:
            flecha(ax, x - 0.65, 5.4, x - 0.05, 5.4)
    ax.text(2.35, 2.9, "en Databricks", ha="center", fontsize=7.8, color=TEXTO_2)
    ax.text(12.35, 2.9, "en el proveedor Git", ha="center", fontsize=7.8, color=TEXTO_2)
    ax.text(17.35, 2.9, "GitHub Actions, Azure\nPipelines...", ha="center", fontsize=7.8, color=TEXTO_2)
    ax.text(27.35, 2.9, "bundle deploy -t prod\no repos update", ha="center", fontsize=7.8, color=TEXTO_2)
    ax.text(15, 0.6, "producción nunca se edita a mano", ha="center", fontsize=8.4, color=ROJO, fontweight="bold")
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"ramas": carpeta / "b18_ramas.png", "cicd": carpeta / "b18_cicd.png"}
    ramas(rutas["ramas"])
    cicd(rutas["cicd"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig18"))
