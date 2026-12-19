"""Diagramas del Bloque 22 (seguridad y ABAC)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def herencia(destino):
    """Privilegios que bajan por la jerarquía."""
    fig, ax = lienzo(9.5, 3.0, (0, 40), (0, 10))
    niveles = [("catálogo ventas · USE CATALOG", AZUL, 0.3), ("esquema ventas.crm · USE SCHEMA + SELECT", AQUA, 4.0),
               ("tablas actuales y futuras: heredan SELECT", NARANJA, 7.7)]
    for i, (t, c, x) in enumerate(niveles):
        caja(ax, x, 7.2 - i * 3.0, 22.0, 2.2, t, c, tam=7.6)
        if i < 2:
            flecha(ax, x + 2.0, 7.1 - i * 3.0, x + 4.5, 6.5 - i * 3.0)
    caja(ax, 32.0, 2.0, 7.7, 6.0, "Leer =\nUSE CATALOG\n+ USE SCHEMA\n+ SELECT", AMARILLO, TEXTO, tam=7.6)
    guardar(fig, destino)


def abac(destino):
    """Etiquetas + política = protección automática."""
    fig, ax = lienzo(9.5, 3.0, (0, 40), (0, 10))
    caja(ax, 0.3, 6.0, 11.0, 3.0, "governed tags\ncolumna email: pii=email\ntabla: sensibilidad=alta", GRIS, TEXTO, tam=7.0)
    caja(ax, 0.3, 1.0, 11.0, 3.6, "CREATE POLICY ... ON CATALOG\nCOLUMN MASK f TO grupo\nEXCEPT cumplimiento\nMATCH COLUMNS "
         "has_tag_value(...)", AZUL, tam=6.6)
    caja(ax, 15.5, 3.4, 9.5, 3.4, "consulta de\nana@empresa.com", NARANJA, tam=7.4)
    flecha(ax, 11.4, 7.5, 15.4, 5.6)
    flecha(ax, 11.4, 2.8, 15.4, 4.4)
    caja(ax, 29.0, 5.6, 10.7, 2.6, "email → ***@correo.com", AQUA, tam=7.2)
    caja(ax, 29.0, 1.6, 10.7, 2.6, "solo filas de su región", AQUA, tam=7.2)
    flecha(ax, 25.1, 5.6, 28.9, 6.9)
    flecha(ax, 25.1, 4.6, 28.9, 2.9)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b22_{n}.png" for n in ("herencia", "abac")}
    herencia(rutas["herencia"])
    abac(rutas["abac"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig22"))
