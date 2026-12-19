"""Diagramas del Bloque 13 (OpenSharing y Clean Rooms)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def sharing(destino):
    """Proveedor, share y receptores."""
    fig, ax = lienzo(9.5, 3.4, (0, 36), (0, 11))
    caja(ax, 0.3, 4.0, 7.0, 3.0, "Tabla ventas\n(proveedor)", GRIS, TEXTO, tam=8)
    caja(ax, 11.0, 4.0, 8.0, 3.0, "Share\nPARTITION (region =\nCURRENT_RECIPIENT()\n.region)", AZUL, tam=7.0)
    flecha(ax, 7.4, 5.5, 10.9, 5.5)
    for i, (t, c) in enumerate([("distribuidor_norte\nD2D · Norte", AQUA), ("distribuidor_sur\nD2D · Sur", AQUA),
                                ("consultora_externa\nD2O (OIDC/token) · Centro", NARANJA)]):
        y = 8.0 - i * 3.4
        caja(ax, 24.0, y, 11.5, 2.6, t, c, tam=7.4)
        flecha(ax, 19.1, 5.5, 23.9, y + 1.3)
    ax.text(0.3, 1.2, "Zero-copy: el receptor lee los archivos del proveedor con credenciales temporales",
            fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def clean_room(destino):
    """Clean room entre dos colaboradores."""
    fig, ax = lienzo(9.5, 3.0, (0, 34), (0, 10))
    caja(ax, 0.3, 6.0, 7.0, 2.6, "Tienda\nclientes", GRIS, TEXTO, tam=8)
    caja(ax, 0.3, 1.4, 7.0, 2.6, "Banco\nclientes", GRIS, TEXTO, tam=8)
    caja(ax, 11.0, 2.6, 11.0, 4.8, "Clean room (serverless)\nnotebook aprobado\npor todos", VIOLETA, tam=8)
    flecha(ax, 7.4, 7.3, 10.9, 5.6)
    flecha(ax, 7.4, 2.7, 10.9, 4.4)
    caja(ax, 25.5, 3.6, 8.0, 2.8, "Salida agregada\n(30 días)", AQUA, tam=8)
    flecha(ax, 22.1, 5.0, 25.4, 5.0)
    ax.text(11.0, 0.8, "Nadie ve los datos crudos del otro", fontsize=7.8, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b13_{n}.png" for n in ("sharing", "clean_room")}
    sharing(rutas["sharing"])
    clean_room(rutas["clean_room"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig13"))
