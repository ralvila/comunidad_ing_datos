"""Diagramas del Bloque 9 (pipelines declarativos)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, PLATA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def grafo(destino):
    """El grafo del pipeline del bloque."""
    fig, ax = lienzo(9.5, 3.4, (0, 34), (0, 10.5))
    for i, (t, c) in enumerate([("web (JSON)\nAuto Loader", AZUL), ("app (CSV)\nAuto Loader", AZUL),
                                ("histórico\nonce=True", GRIS)]):
        caja(ax, 0.3, 7.2 - i * 3.0, 6.4, 2.2, t, c, "white" if c != GRIS else TEXTO, tam=7.4)
        flecha(ax, 6.8, 8.3 - i * 3.0, 9.4, 5.4)
    caja(ax, 9.5, 4.2, 6.6, 2.4, "pedidos_bronce\n(streaming table)", NARANJA, tam=7.6)
    flecha(ax, 16.2, 5.4, 17.6, 5.4)
    caja(ax, 17.7, 4.2, 6.6, 2.4, "pedidos_plata\n(ST + expectations)", PLATA, tam=7.6)
    caja(ax, 17.7, 0.6, 6.6, 2.2, "tiendas_activas\n(vista temporal)", VIOLETA, tam=7.4)
    flecha(ax, 24.4, 5.4, 26.9, 5.0); flecha(ax, 24.4, 1.7, 26.9, 4.2)
    caja(ax, 27.0, 3.6, 6.7, 2.4, "ventas_ciudad\n(vista materializada)", AQUA, tam=7.6)
    ax.text(9.5, 9.6, "3 flujos (append_flow) → 1 streaming table", fontsize=7.8, color=TEXTO_2)
    guardar(fig, destino)


def semantica(destino):
    """Qué pasa al cambiar la regla de plata."""
    fig, ax = lienzo(9.5, 2.8, (0, 34), (0, 8.5))
    for i, (lote, regla, c) in enumerate([("lotes 0-2", "monto > 0", GRIS), ("lote 3", "monto > 50", AZUL)]):
        caja(ax, 0.3 + i * 8.0, 3.6, 7.4, 2.4, f"{lote}\nprocesados con\n{regla}", c, "white" if c != GRIS else TEXTO,
             tam=7.4)
    ax.text(0.3, 2.2, "Actualización normal: lo ya procesado NO cambia.", fontsize=7.8, color=NARANJA, fontweight="bold")
    caja(ax, 18.5, 3.6, 15.2, 2.4, "full_refresh_selection=['pedidos_plata']\ntodos los lotes con monto > 50", AQUA,
         tam=7.4)
    flecha(ax, 16.0, 4.8, 18.4, 4.8)
    ax.text(18.5, 2.2, "Full refresh: la tabla se recalcula desde bronce.", fontsize=7.8, color=AQUA, fontweight="bold")
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b09_{n}.png" for n in ("grafo", "semantica")}
    grafo(rutas["grafo"])
    semantica(rutas["semantica"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig09"))
