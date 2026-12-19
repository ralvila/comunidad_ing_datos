"""Diagramas del Bloque 7 (VARIANT y funciones de IA)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, PLATA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def capas(destino):
    """JSON crudo → bronce VARIANT → plata tipada + extras."""
    fig, ax = lienzo(9.5, 3.0, (0, 32), (0, 9))
    caja(ax, 0.3, 3.2, 6.5, 2.6, "JSON como texto\n(API, Kafka, archivos)", GRIS, TEXTO, tam=7.8)
    flecha(ax, 6.9, 4.5, 8.9, 4.5, "try_parse_json", tam=6.3, desplaz=0.6)
    caja(ax, 9.0, 3.2, 6.5, 2.6, "Bronce\ndatos VARIANT", NARANJA, tam=8)
    flecha(ax, 15.6, 4.5, 17.6, 4.5, "variant_get", tam=6.3, desplaz=0.6)
    caja(ax, 17.7, 5.0, 7.0, 2.4, "Plata: id, tipo, ts,\npais… (tipadas)", PLATA, tam=7.6)
    caja(ax, 17.7, 1.6, 7.0, 2.4, "extras VARIANT\n(campos raros)", VIOLETA, tam=7.6)
    caja(ax, 26.2, 3.2, 5.5, 2.6, "Funciones\nde IA", AQUA, tam=8)
    flecha(ax, 24.8, 6.2, 26.1, 5.0)
    ax.text(0.3, 8.1, "Campo inexistente → NULL · conversión imposible → error (variant_get) o NULL (try_variant_get)",
            fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def costo(destino):
    """Dónde se va el costo de la IA en lotes."""
    fig, ax = lienzo(9.5, 2.6, (0, 32), (0, 8))
    pasos = [("Filtrar\n(solo lo necesario)", AZUL), ("Solo filas nuevas\n(streaming / CDF)", AZUL),
             ("Función específica\n(ai_classify…)", AZUL), ("failOnError => false\n+ guardar resultado", AQUA)]
    for i, (t, c) in enumerate(pasos):
        caja(ax, 0.3 + i * 8, 2.6, 7.0, 3.0, t, c, tam=7.6)
        if i < 3:
            flecha(ax, 7.4 + i * 8, 4.1, 8.2 + i * 8, 4.1)
    ax.text(0.3, 7.0, "Cada fila que llega al modelo cuesta: reducir filas es la mayor palanca de ahorro.", fontsize=7.8,
            color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b07_{n}.png" for n in ("capas", "costo")}
    capas(rutas["capas"])
    costo(rutas["costo"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig07"))
