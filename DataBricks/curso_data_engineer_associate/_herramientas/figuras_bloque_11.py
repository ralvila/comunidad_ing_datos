"""Diagramas del Bloque 11 (capa oro)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, GRIS, NARANJA, ORO, PLATA, TEXTO, TEXTO_2, VIOLETA, caja, flecha,
                           guardar, lienzo, marco)


def ventana(destino):
    """Particiones, orden y marco de una función de ventana."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    marco(ax, 0.2, 0.8, 14.0, 9.6, "PARTITION BY canal = 'web'")
    marco(ax, 15.6, 0.8, 14.2, 9.6, "PARTITION BY canal = 'app'")
    for p, x0 in ((0, 0.7), (1, 16.1)):
        for i in range(6):
            y = 8.0 - i * 1.15
            actual = (i == 3)
            en_marco = (1 <= i <= 3)
            color = NARANJA if actual else (AZUL if en_marco else GRIS)
            caja(ax, x0, y, 7.0, 0.9, f"día {i + 1}", color, "white" if (actual or en_marco) else TEXTO, tam=7.5)
        if p == 0:
            ax.text(8.2, 6.0, "marco:\nROWS BETWEEN\n2 PRECEDING AND\nCURRENT ROW", fontsize=7.3, color=TEXTO_2,
                    va="center")
            ax.text(8.2, 2.0, "naranja = fila actual\nazul = filas del marco", fontsize=7.3, color=TEXTO_2)
    ax.text(23.6, 2.0, "cada partición se\ncalcula aparte", fontsize=7.3, color=TEXTO_2,
            ha="left")
    guardar(fig, destino)


def objetos(destino):
    """Vista, vista materializada y streaming table."""
    fig, ax = lienzo(9.5, 3.2, (0, 30), (0, 10))
    caja(ax, 0.3, 4.0, 5.5, 2.2, "Tablas plata", PLATA, TEXTO, tam=9)
    filas = [("Vista", "sin datos: se calcula\nen cada consulta", GRIS, TEXTO, 7.4),
             ("Vista materializada", "resultado guardado +\nREFRESH (incremental)", ORO, "white", 4.2),
             ("Streaming table", "solo añade lo nuevo\n(fuente append-only)", AQUA, "white", 1.0)]
    for t, d, c, tc, y in filas:
        flecha(ax, 5.9, 5.1, 9.4, y + 0.9)
        caja(ax, 9.5, y, 8.5, 1.8, t, c, tc, tam=9)
        ax.text(18.6, y + 0.9, d, fontsize=8, color=TEXTO_2, va="center")
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"ventana": carpeta / "b11_ventana.png", "objetos": carpeta / "b11_objetos.png"}
    ventana(rutas["ventana"])
    objetos(rutas["objetos"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig11"))
