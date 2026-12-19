"""Diagramas del Bloque 1 (ingesta en bronce)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, BRONCE, GRIS, NARANJA, PLATA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def multiplex(destino):
    """Bus de mensajes → bronce multiplex → un stream por tema hacia plata."""
    fig, ax = lienzo(9.5, 3.8, (0, 30), (0, 11.8))
    caja(ax, 0.3, 3.5, 6.0, 4.0, "Bus de mensajes\n(Kafka)\npedidos · clientes\n· productos", AZUL, tam=8)
    caja(ax, 10.0, 3.5, 6.5, 4.0, "Bronce multiplex\ntopic · key · value\noffset · timestamp\n+ metadatos", BRONCE, tam=8)
    flecha(ax, 6.4, 5.5, 9.9, 5.5, "1 stream\nAuto Loader / kafka", tam=7)
    for i, (t, y) in enumerate([("plata_pedidos", 8.2), ("plata_clientes", 4.6), ("plata_productos", 1.0)]):
        caja(ax, 21.5, y, 8.0, 2.2, t, PLATA, tam=8)
        flecha(ax, 16.6, 5.5, 21.4, y + 1.1, None)
    ax.text(19.0, 11.0, "1 stream por tema: filter(topic) + from_json(value)", ha="center", fontsize=7.8, color=TEXTO_2)
    guardar(fig, destino)


def evolucion(destino):
    """Modos de evolución del esquema de Auto Loader."""
    fig, ax = lienzo(9.5, 3.0, (0, 32), (0, 9))
    modos = [("addNewColumns", "falla 1 vez,\nactualiza el esquema\ny continúa al reiniciar", AQUA),
             ("rescue", "esquema fijo;\nlo nuevo va a\n_rescued_data", AZUL),
             ("failOnNewColumns", "falla y no sigue\nhasta cambiar\nel esquema", ROJO),
             ("none", "ignora la columna\nnueva", GRIS)]
    for i, (m, d, c) in enumerate(modos):
        x = 0.4 + i * 8
        caja(ax, x, 5.6, 7.4, 2.0, m, c, TEXTO if c == GRIS else "white", tam=8.5)
        ax.text(x + 3.7, 3.3, d, ha="center", va="center", fontsize=7.6, color=TEXTO_2)
    ax.text(16, 0.5, "tipo incorrecto en una columna existente → _rescued_data (no falla)", ha="center",
            fontsize=8, color=NARANJA, fontweight="bold")
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b01_{n}.png" for n in ("multiplex", "evolucion")}
    multiplex(rutas["multiplex"])
    evolucion(rutas["evolucion"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig01"))
