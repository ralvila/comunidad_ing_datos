"""Diagramas del Bloque 8 (Lakeflow Connect, JDBC y APIs REST)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar,
                           lienzo, marco)


def conectores(destino):
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    caja(ax, 0.3, 7.6, 6.5, 2.0, "SaaS\n(Salesforce, Workday...)", NARANJA, tam=7.5)
    caja(ax, 0.3, 2.6, 6.5, 2.0, "Base de datos\n(SQL Server, MySQL...)", NARANJA, tam=7.5)
    caja(ax, 8.8, 2.6, 6.0, 2.0, "Gateway de\ningesta (CDC)", AMARILLO, TEXTO, tam=8)
    caja(ax, 8.8, 0.0, 6.0, 1.6, "Volumen de staging", GRIS, TEXTO, tam=7.5)
    caja(ax, 16.6, 5.0, 6.4, 2.6, "Pipeline de ingesta\n(serverless)", AZUL, tam=8.5)
    caja(ax, 24.6, 5.0, 5.2, 2.6, "Streaming\ntables\n(SCD 1 o 2)", VIOLETA, tam=8)
    flecha(ax, 6.9, 8.6, 16.5, 6.9, "API")
    flecha(ax, 6.9, 3.6, 8.7, 3.6)
    flecha(ax, 11.8, 2.5, 11.8, 1.7)
    flecha(ax, 14.9, 1.0, 17.5, 4.9)
    flecha(ax, 23.1, 6.3, 24.5, 6.3)
    caja(ax, 17.5, 9.0, 9.5, 1.6, "Conexión (Unity Catalog)", AQUA, tam=8)
    ax.text(15, 10.6, "", fontsize=1)
    guardar(fig, destino)


def decision(destino):
    fig, ax = lienzo(9.5, 3.8, (0, 30), (0, 12))
    caja(ax, 0.2, 5.0, 6.2, 2.0, "¿Qué fuente?", GRIS, TEXTO, tam=9)
    opciones = [("Archivos en la nube", "Auto Loader / COPY INTO", AZUL),
                ("SaaS o base de datos con conector", "Lakeflow Connect", AQUA),
                ("BD o API sin conector", "JDBC / REST en notebook + Job", NARANJA),
                ("Mensajería (Kafka...)", "Structured Streaming", VIOLETA),
                ("Consultar sin copiar", "Lakehouse Federation", AMARILLO)]
    for i, (f, m, c) in enumerate(opciones):
        y = 10.0 - i * 2.4
        ax.text(8.4, y + 0.75, f, fontsize=8.2, va="center", color=TEXTO)
        caja(ax, 19.0, y, 10.6, 1.6, m, c, "white" if c != AMARILLO else TEXTO, tam=8.2)
        flecha(ax, 6.5, 6.0, 8.2, y + 0.75)
        flecha(ax, 17.6, y + 0.75, 18.9, y + 0.75)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("conectores", conectores), ("decision", decision)]:
        rutas[k] = carpeta / f"b08_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig08"))
