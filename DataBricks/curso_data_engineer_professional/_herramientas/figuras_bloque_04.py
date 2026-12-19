"""Diagramas del Bloque 4 (CDC y SCD)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, PLATA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def scd(destino):
    """SCD1 frente a SCD2 para el cliente 3."""
    fig, ax = lienzo(9.5, 3.4, (0, 32), (0, 10.5))
    ax.text(0.3, 9.6, "SCD tipo 1: solo el estado actual", fontsize=8.6, fontweight="bold", color=TEXTO)
    caja(ax, 0.3, 6.6, 9.0, 2.2, "id 3 · Bogotá · sec 32", AZUL, tam=8)
    ax.text(10.2, 7.6, "← cada cambio sobrescribe", fontsize=7.8, color=TEXTO_2)
    ax.text(0.3, 5.2, "SCD tipo 2: una fila por versión", fontsize=8.6, fontweight="bold", color=TEXTO)
    versiones = [("Lima\n09:03 → 09:21", GRIS), ("Quito\n09:21 → 09:23", GRIS), ("Cali\n09:23 → 09:32", GRIS),
                 ("Bogotá\n09:32 → NULL\nes_actual", AQUA)]
    for i, (t, c) in enumerate(versiones):
        caja(ax, 0.3 + i * 7.9, 1.0, 7.3, 3.4, t, c, "white" if c == AQUA else TEXTO, tam=7.8)
    guardar(fig, destino)


def truco(destino):
    """El truco de la clave de merge nula."""
    fig, ax = lienzo(9.5, 2.8, (0, 32), (0, 8.5))
    caja(ax, 0.3, 3.2, 6.5, 2.2, "cambio de id 3\n(Bogotá)", NARANJA, tam=8)
    caja(ax, 10.0, 5.4, 9.0, 2.0, "clave_merge = 3", VIOLETA, tam=8)
    caja(ax, 10.0, 1.2, 9.0, 2.0, "clave_merge = NULL", VIOLETA, tam=8)
    flecha(ax, 6.9, 4.6, 9.9, 6.4); flecha(ax, 6.9, 4.0, 9.9, 2.2)
    caja(ax, 22.0, 5.4, 9.6, 2.0, "MATCHED → UPDATE\ncierra la vigente", PLATA, tam=7.6)
    caja(ax, 22.0, 1.2, 9.6, 2.0, "NOT MATCHED → INSERT\nnueva versión", AQUA, tam=7.6)
    flecha(ax, 19.1, 6.4, 21.9, 6.4); flecha(ax, 19.1, 2.2, 21.9, 2.2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b04_{n}.png" for n in ("scd", "truco")}
    scd(rutas["scd"])
    truco(rutas["truco"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig04"))
