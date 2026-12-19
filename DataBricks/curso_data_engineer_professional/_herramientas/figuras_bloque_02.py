"""Diagramas del Bloque 2 (streaming con estado)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def watermark(destino):
    """Ventanas de 10 minutos, watermark y evento tardío."""
    fig, ax = lienzo(9.5, 3.4, (0, 32), (0, 10))
    for i, h in enumerate(["10:00", "10:10", "10:20", "10:30"]):
        x = 1 + i * 7.2
        color = AQUA if i < 2 else GRIS
        caja(ax, x, 5.0, 7.0, 2.0, f"ventana {h}", color, "white" if i < 2 else TEXTO, tam=8)
    ax.plot([16.0, 16.0], [3.6, 8.6], color=ROJO, lw=2)
    ax.text(16.2, 8.7, "watermark = máx. visto − 10 min", fontsize=7.6, color=ROJO)
    ax.text(8.0, 8.2, "cerradas: se emiten (append)\ny su estado se borra", ha="center", fontsize=7.6, color=TEXTO_2)
    ax.text(25.0, 8.2, "abiertas: pueden cambiar", ha="center", fontsize=7.6, color=TEXTO_2)
    caja(ax, 0.2, 1.0, 6.8, 1.6, "evento de 09:50", NARANJA, tam=7.6)
    ax.text(7.4, 1.6, "← más viejo que el watermark: se descarta", fontsize=7.6, color=NARANJA)
    guardar(fig, destino)


def joins(destino):
    """Stream-static frente a stream-stream."""
    fig, ax = lienzo(9.5, 3.2, (0, 32), (0, 10))
    caja(ax, 0.5, 6.0, 6.0, 2.0, "stream pedidos", AZUL, tam=8)
    caja(ax, 0.5, 2.0, 6.0, 2.0, "tabla Delta clientes", GRIS, TEXTO, tam=8)
    caja(ax, 9.5, 4.0, 5.5, 2.0, "join por lote", VIOLETA, tam=8)
    flecha(ax, 6.6, 7.0, 9.4, 5.4); flecha(ax, 6.6, 3.0, 9.4, 4.6, "última versión", tam=7)
    caja(ax, 17.5, 6.0, 5.5, 2.0, "stream visitas", AZUL, tam=8)
    caja(ax, 17.5, 2.0, 5.5, 2.0, "stream pedidos", AZUL, tam=8)
    caja(ax, 25.5, 4.0, 6.0, 2.0, "estado de ambos\nlados", VIOLETA, tam=8)
    flecha(ax, 23.1, 7.0, 25.4, 5.4); flecha(ax, 23.1, 3.0, 25.4, 4.6)
    ax.text(8, 0.4, "stream-static: sin estado", ha="center", fontsize=8, color=TEXTO_2)
    ax.text(24.5, 0.4, "stream-stream: watermark + condición de tiempo", ha="center", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b02_{n}.png" for n in ("watermark", "joins")}
    watermark(rutas["watermark"])
    joins(rutas["joins"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig02"))
