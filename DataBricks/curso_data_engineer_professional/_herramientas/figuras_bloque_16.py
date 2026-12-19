"""Diagramas del Bloque 16 (tablas del sistema)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def costo(destino):
    """usage × list_prices con la vigencia del precio."""
    fig, ax = lienzo(9.5, 3.0, (0, 40), (0, 10))
    caja(ax, 0.3, 5.6, 11.0, 2.8, "billing.usage\nsku · cloud · usage_end_time\nusage_quantity (DBU)", AZUL, tam=7.4)
    caja(ax, 0.3, 1.2, 11.0, 2.8, "billing.list_prices\nsku · cloud · price_start/end_time\npricing.effective_list",
         NARANJA, tam=7.4)
    caja(ax, 16.0, 3.2, 10.5, 3.4, "JOIN por sku + cloud\n+ vigencia del precio", GRIS, TEXTO, tam=7.8)
    flecha(ax, 11.4, 7.0, 15.9, 5.4)
    flecha(ax, 11.4, 2.6, 15.9, 4.4)
    caja(ax, 30.0, 3.2, 9.5, 3.4, "costo = DBU × precio\npor job, etiqueta,\nproducto, usuario", AQUA, tam=7.4)
    flecha(ax, 26.6, 4.9, 29.9, 4.9)
    guardar(fig, destino)


def timeline(destino):
    """Una ejecución larga ocupa varias filas de job_run_timeline."""
    fig, ax = lienzo(9.5, 2.4, (0, 40), (0, 8))
    for i, (t, c) in enumerate([("05:00-06:00\nresult_state NULL", GRIS), ("06:00-07:00\nresult_state NULL", GRIS),
                                ("07:00-07:40\nresult_state SUCCEEDED", AMARILLO)]):
        caja(ax, 0.3 + i * 13.0, 3.0, 12.0, 2.6, t, c, TEXTO, tam=7.6)
    ax.text(0.3, 1.2, "Una ejecución de 2 h 40 min = 3 filas · agrupa por run_id: MIN(period_start_time), "
            "MAX(period_end_time)", fontsize=7.4, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b16_{n}.png" for n in ("costo", "timeline")}
    costo(rutas["costo"])
    timeline(rutas["timeline"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig16"))
