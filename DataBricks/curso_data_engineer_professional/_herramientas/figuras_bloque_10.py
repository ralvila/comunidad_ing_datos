"""Diagramas del Bloque 10 (AUTO CDC)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, PLATA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def desorden(destino):
    """Cómo intercala AUTO CDC un evento atrasado en la historia del cliente 2."""
    fig, ax = lienzo(9.5, 3.0, (0, 34), (0, 9))
    ax.text(0.3, 8.2, "Llegada: Medellín (2) → Lima (10) → Cali (8, atrasado) → Quito (31)", fontsize=7.8, color=TEXTO_2)
    for i, (t, c) in enumerate([("Medellín\n2 → 8", GRIS), ("Cali\n8 → 10", NARANJA), ("Lima\n10 → 31", GRIS),
                                ("Quito\n31 → NULL", AQUA)]):
        caja(ax, 0.3 + i * 8.4, 3.4, 7.6, 2.8, t, c, TEXTO if c == GRIS else "white", tam=8)
    ax.text(0.3, 1.8, "SCD 2 ordenada por SEQUENCE BY: el evento atrasado se intercala en su sitio.", fontsize=7.8,
            color=NARANJA, fontweight="bold")
    guardar(fig, destino)


def fotos(destino):
    """CDC a partir de fotos."""
    fig, ax = lienzo(9.5, 2.9, (0, 34), (0, 9))
    for i, (t, c) in enumerate([("Foto 1\n1, 2, 3", AZUL), ("Foto 2\n1*, 2, 4", AZUL), ("Foto 3\n1, 2*, 3, 4", AZUL)]):
        caja(ax, 0.3 + i * 11.4, 4.6, 8.0, 2.6, t, c, tam=8)
        if i < 2:
            flecha(ax, 8.4 + i * 11.4, 5.9, 11.6 + i * 11.4, 5.9)
    ax.text(0.3, 3.2, "Foto 2: cambia 1, desaparece 3 (borrado), aparece 4 (inserción)", fontsize=7.8, color=TEXTO)
    ax.text(0.3, 1.8, "Foto 3: cambia 2, reaparece 3 (versión nueva)", fontsize=7.8, color=TEXTO)
    ax.text(0.3, 0.5, "* = valores distintos a la foto anterior", fontsize=7.2, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b10_{n}.png" for n in ("desorden", "fotos")}
    desorden(rutas["desorden"])
    fotos(rutas["fotos"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig10"))
