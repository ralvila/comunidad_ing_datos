"""Diagramas del Bloque 24 (modelado dimensional, vistas materializadas y metric views)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def estrella(destino):
    """Esquema en estrella del notebook."""
    fig, ax = lienzo(9.5, 4.2, (0, 40), (0, 18))
    caja(ax, 13.5, 6.0, 13.0, 6.0, "fact_ventas\ngrano: línea de pedido\nsk_fecha · sk_cliente · sk_producto\n"
         "cantidad · importe · costo", NARANJA, tam=7.2)
    dims = [(0.5, 12.0, "dim_cliente\nsk_cliente (IDENTITY)\nid_cliente · ciudad · segmento\n-1 = Desconocido"),
            (27.5, 12.0, "dim_producto\nsk_producto (IDENTITY)\nid_producto · categoría"),
            (0.5, 0.5, "dim_fecha\nsk_fecha = aaaammdd\naño · mes · fin de semana"),
            (27.5, 0.5, "fact_pedidos\ngrano: pedido\nenvío")]
    for x, y, t in dims:
        caja(ax, x, y, 12.0, 5.0, t, AZUL if "dim" in t else AMARILLO, tam=6.8)
    flecha(ax, 12.6, 14.0, 13.5, 11.5)
    flecha(ax, 27.4, 14.0, 26.5, 11.5)
    flecha(ax, 12.6, 3.5, 13.5, 6.5)
    ax.text(14.0, 1.5, "FK informativas → PK (RELY)", fontsize=7, color=TEXTO_2)
    guardar(fig, destino)


def consumo(destino):
    """Vista, vista materializada y metric view sobre la estrella."""
    fig, ax = lienzo(9.5, 2.9, (0, 40), (0, 10))
    caja(ax, 0.3, 3.0, 9.0, 4.0, "estrella\n(oro)", NARANJA, tam=7.6)
    filas = [("vista: calcula en cada consulta", GRIS, TEXTO, 7.4),
             ("vista materializada: precalculada · REFRESH / SCHEDULE / TRIGGER ON UPDATE", AQUA, None, 4.0),
             ("metric view: dimensiones + medidas en YAML · MEASURE() reagrega", AZUL, None, 0.6)]
    for t, c, tc, y in filas:
        flecha(ax, 9.4, 5.0, 12.4, y + 1.2)
        if tc:
            caja(ax, 12.5, y, 27.2, 2.4, t, c, tc, tam=7.0)
        else:
            caja(ax, 12.5, y, 27.2, 2.4, t, c, tam=7.0)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b24_{n}.png" for n in ("estrella", "consumo")}
    estrella(rutas["estrella"])
    consumo(rutas["consumo"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig24"))
