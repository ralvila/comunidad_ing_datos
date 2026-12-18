"""Diagramas del Bloque 19 (Declarative Automation Bundles)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def targets(destino):
    """Un bundle, varios targets."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    caja(ax, 0.5, 3.5, 8.0, 4.0, "Bundle (Git)\ndatabricks.yml\nresources/*.yml\nsrc/", AZUL, "white", tam=8.4)
    destinos = [("dev · mode: development", "[dev ana] ventas_diario\nprogramación PAUSED\n/Users/ana/.bundle/...", AQUA),
                ("staging", "ventas_diario\nesquema ventas_stg\n/Shared/.bundle/.../staging", AMARILLO),
                ("prod · mode: production", "ventas_diario\nrun_as service principal\n/Shared/.bundle/.../prod", VIOLETA)]
    for i, (titulo, texto, color) in enumerate(destinos):
        y = 7.6 - i * 3.5
        caja(ax, 15.5, y, 14.0, 2.9, texto, color, TEXTO if color == AMARILLO else "white", tam=7.6)
        ax.text(22.5, y + 3.0, titulo, ha="center", fontsize=7.8, color=TEXTO_2, fontweight="bold")
        flecha(ax, 8.6, 5.5, 15.4, y + 1.45)
    ax.text(7.0, 9.6, "bundle deploy -t <target>", ha="center", fontsize=8.2, color=NARANJA, fontweight="bold")
    guardar(fig, destino)


def precedencia(destino):
    """Precedencia de las variables."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9))
    niveles = [("1 · --var\nen la CLI", ROJO), ("2 · variable\nde entorno\nBUNDLE_VAR_x", NARANJA),
               ("3 · variable-\noverrides.json", AMARILLO), ("4 · variables\ndel target", AQUA),
               ("5 · default", AZUL)]
    for i, (t, c) in enumerate(niveles):
        x = 0.3 + i * 5.95
        caja(ax, x, 3.6, 5.5, 2.6, t, c, TEXTO if c == AMARILLO else "white", tam=7.4)
    flecha(ax, 29.5, 2.4, 0.5, 2.4)
    ax.text(15, 1.0, "gana el de la izquierda: si existe, los demás se ignoran", ha="center", fontsize=8.2,
            color=TEXTO_2)
    ax.text(15, 7.4, "¿de dónde sale ${var.esquema}?", ha="center", fontsize=9, color=TEXTO, fontweight="bold")
    guardar(fig, destino)


def ciclo(destino):
    """Ciclo de vida con la CLI."""
    fig, ax = lienzo(9.5, 2.4, (0, 30), (0, 7))
    pasos = [("init", GRIS), ("editar YAML\ny código", AZUL), ("validate", AMARILLO), ("deploy", AQUA),
             ("run", VIOLETA), ("destroy", ROJO)]
    for i, (t, c) in enumerate(pasos):
        x = 0.3 + i * 5.0
        caja(ax, x, 2.8, 4.2, 2.4, t, c, TEXTO if c in (AMARILLO, GRIS) else "white", tam=8.2)
        if i:
            flecha(ax, x - 0.75, 4.0, x - 0.05, 4.0)
    ax.text(12.4, 1.4, "no crea nada", ha="center", fontsize=7.6, color=TEXTO_2)
    ax.text(17.4, 1.4, "crea / actualiza", ha="center", fontsize=7.6, color=TEXTO_2)
    ax.text(22.4, 1.4, "ejecuta por clave", ha="center", fontsize=7.6, color=TEXTO_2)
    ax.text(27.4, 1.4, "borra lo desplegado", ha="center", fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b19_{n}.png" for n in ("targets", "precedencia", "ciclo")}
    targets(rutas["targets"])
    precedencia(rutas["precedencia"])
    ciclo(rutas["ciclo"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig19"))
