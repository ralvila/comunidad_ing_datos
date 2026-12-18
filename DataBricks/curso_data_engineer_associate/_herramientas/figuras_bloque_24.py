"""Diagramas del Bloque 24 (seguridad fina, ABAC, Delta Sharing)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, VIOLETA, caja, flecha, guardar, lienzo


def filtro_mascara(destino):
    """La misma consulta devuelve resultados distintos según el usuario."""
    fig, ax = lienzo(9.5, 3.2, (0, 30), (0, 10))
    caja(ax, 0.4, 3.8, 7.0, 2.6, "SELECT * FROM\ncrm.clientes", AZUL, "white", tam=8.4)
    caja(ax, 9.6, 5.6, 8.6, 2.2, "Filtro de filas\nsolo_colombia(pais)", VIOLETA, "white", tam=8)
    caja(ax, 9.6, 2.4, 8.6, 2.2, "Máscara de columna\nenmascarar_email(email)", NARANJA, "white", tam=8)
    flecha(ax, 7.5, 5.1, 9.5, 6.7)
    flecha(ax, 7.5, 5.1, 9.5, 3.5)
    salidas = [("admins: 7 filas,\ncorreo ***@dominio", AQUA, 7.2), ("analistas_co: 3 filas,\ncorreo ***@dominio",
               AMARILLO, 4.2), ("soporte: 3 filas,\ncorreo completo", GRIS, 1.2)]
    for t, c, y in salidas:
        caja(ax, 21.0, y, 8.6, 2.2, t, c, "white" if c == AQUA else TEXTO, tam=7.6)
        flecha(ax, 18.3, 5.1, 20.9, y + 1.1)
    ax.text(15, 0.4, "Se aplica a TODA consulta a la tabla: notebooks, SQL, tableros, jobs", ha="center",
            fontsize=8, color=ROJO)
    guardar(fig, destino)


def abac(destino):
    """Etiquetas + política = protección automática."""
    fig, ax = lienzo(9.5, 3.2, (0, 30), (0, 10))
    caja(ax, 0.4, 6.4, 9.0, 2.6, "1. Clasificar\netiquetas gobernadas\npii, geo, sensibilidad", AZUL, "white", tam=7.8)
    caja(ax, 0.4, 1.4, 9.0, 2.6, "2. Proteger\nCREATE POLICY ... ON SCHEMA\nTO / EXCEPT / WHEN / MATCH", VIOLETA,
         "white", tam=7.6)
    for i, (t, c) in enumerate([("crm.clientes\nemail: pii", AQUA), ("crm.ventas\npais: geo", AQUA),
                                ("crm.reclamos (nueva)\npais: geo", GRIS)]):
        y = 7.4 - i * 3.0
        caja(ax, 19.0, y, 10.0, 2.2, t, c, "white" if c == AQUA else TEXTO, tam=7.8)
        flecha(ax, 9.5, 2.7, 18.9, y + 1.1)
    ax.text(19.5, 0.3, "Una política → todas las tablas etiquetadas, también las futuras", ha="center", fontsize=8,
            color=TEXTO)
    guardar(fig, destino)


def sharing(destino):
    """Proveedor → share → destinatario."""
    fig, ax = lienzo(9.5, 2.8, (0, 30), (0, 9))
    caja(ax, 0.4, 3.2, 8.0, 3.0, "Proveedor\nventas.oro.ventas_diarias", AZUL, "white", tam=8)
    caja(ax, 11.0, 3.2, 8.0, 3.0, "SHARE ventas_socios\n(solo lectura,\nsin copiar datos)", VIOLETA, "white", tam=7.8)
    caja(ax, 21.6, 4.9, 8.0, 2.8, "Destinatario D2D\nCREATE CATALOG\n... USING SHARE", AQUA, "white", tam=7.4)
    caja(ax, 21.6, 1.4, 8.0, 2.4, "Open sharing\npandas, Power BI, Spark", AMARILLO, TEXTO, tam=7.6)
    flecha(ax, 8.5, 4.7, 10.9, 4.7)
    flecha(ax, 19.1, 4.7, 21.5, 6.2)
    flecha(ax, 19.1, 4.7, 21.5, 2.6)
    ax.text(15, 0.4, "GRANT SELECT ON SHARE ventas_socios TO RECIPIENT socio_x", ha="center", fontsize=8,
            color=TEXTO, family="monospace")
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {k: carpeta / f"b24_{k}.png" for k in ("filtro_mascara", "abac", "sharing")}
    filtro_mascara(rutas["filtro_mascara"])
    abac(rutas["abac"])
    sharing(rutas["sharing"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig24"))
