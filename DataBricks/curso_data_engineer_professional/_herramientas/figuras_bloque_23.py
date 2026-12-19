"""Diagramas del Bloque 23 (privacidad y PII)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def tecnicas(destino):
    """Qué técnica según el tipo de columna."""
    fig, ax = lienzo(9.5, 3.0, (0, 40), (0, 10))
    filas = [("Identificadores directos\nnombre · email · cédula", "hash con sal · token · supresión", AZUL),
             ("Cuasi-identificadores\nedad · código postal · ciudad", "generalización · k-anonimato", NARANJA),
             ("Atributos sensibles\nsalud · ingresos", "permisos · máscaras · agregación", ROJO)]
    for i, (a, b, c) in enumerate(filas):
        caja(ax, 0.3, 7.0 - i * 3.2, 15.0, 2.6, a, c, tam=7.2)
        flecha(ax, 15.4, 8.3 - i * 3.2, 18.4, 8.3 - i * 3.2)
        caja(ax, 18.5, 7.0 - i * 3.2, 21.0, 2.6, b, GRIS, TEXTO, tam=7.4)
    guardar(fig, destino)


def ingesta(destino):
    """Detectar y enmascarar en la ingesta (lotes o streaming)."""
    fig, ax = lienzo(9.5, 2.6, (0, 40), (0, 8))
    caja(ax, 0.3, 2.6, 8.0, 3.4, "bronce\n(acceso\nrestringido)", ROJO, tam=7.2)
    caja(ax, 11.0, 2.6, 13.0, 3.4, "reglas (regex) · ai_mask\n→ [EMAIL] [TELEFONO] [NAME]", AZUL, tam=7.0)
    caja(ax, 27.0, 2.6, 12.7, 3.4, "plata / oro\nsin PII en claro", AQUA, tam=7.4)
    flecha(ax, 8.4, 4.3, 10.9, 4.3)
    flecha(ax, 24.1, 4.3, 26.9, 4.3)
    ax.text(0.3, 0.6, "Clasificación de datos: escanea el catálogo y etiqueta class.* → políticas ABAC", fontsize=7.2,
            color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b23_{n}.png" for n in ("tecnicas", "ingesta")}
    tecnicas(rutas["tecnicas"])
    ingesta(rutas["ingesta"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig23"))
