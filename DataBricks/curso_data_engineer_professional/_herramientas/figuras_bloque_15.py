"""Diagramas del Bloque 15 (monitoreo y alertas)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def alerta(destino):
    """Ciclo de evaluación de una alerta SQL."""
    fig, ax = lienzo(9.5, 3.0, (0, 40), (0, 10))
    caja(ax, 0.3, 4.0, 7.0, 2.6, "Consulta\n(horario cron)", AZUL, tam=8)
    caja(ax, 9.5, 4.0, 8.0, 2.6, "Valor\nprimera fila o agregación", GRIS, TEXTO, tam=7.6)
    caja(ax, 19.7, 4.0, 6.6, 2.6, "op + umbral", GRIS, TEXTO, tam=8)
    flecha(ax, 7.4, 5.3, 9.4, 5.3)
    flecha(ax, 17.6, 5.3, 19.6, 5.3)
    for i, (t, c) in enumerate([("OK", AQUA), ("TRIGGERED", AMARILLO), ("ERROR", ROJO)]):
        y = 7.4 - i * 3.0
        caja(ax, 30.0, y, 9.0, 2.0, t, c, tam=8)
        flecha(ax, 26.4, 5.3, 29.9, y + 1.0)
    ax.text(0.3, 1.6, "Se notifica al cambiar de estado · opcional: renotificar,\navisar al volver a OK · "
            "resultado vacío configurable", fontsize=7.4, color=TEXTO_2)
    guardar(fig, destino)


def paginas(destino):
    """Paginación de runs/list."""
    fig, ax = lienzo(9.5, 2.4, (0, 40), (0, 8))
    for i, t in enumerate(["página 1\n25 runs", "página 2\n25 runs", "…", "última\nhas_more = false"]):
        caja(ax, 0.3 + i * 10.0, 3.0, 8.4, 2.6, t, AZUL if i != 2 else GRIS, "white" if i != 2 else TEXTO, tam=8)
        if i < 3:
            flecha(ax, 8.8 + i * 10.0, 4.3, 10.2 + i * 10.0, 4.3, "token")
    ax.text(0.3, 1.2, "runs/list?limit=25&page_token=<next_page_token>  (más recientes primero)", fontsize=7.6,
            color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b15_{n}.png" for n in ("alerta", "paginas")}
    alerta(rutas["alerta"])
    paginas(rutas["paginas"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig15"))
