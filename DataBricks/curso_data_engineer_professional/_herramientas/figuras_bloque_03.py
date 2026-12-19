"""Diagramas del Bloque 3 (calidad y deduplicación en plata)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, BRONCE, GRIS, NARANJA, PLATA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def flujo(destino):
    """Bronce → normalizar → deduplicar → reglas → plata / cuarentena."""
    fig, ax = lienzo(9.5, 2.8, (0, 34), (0, 8))
    pasos = [("bronce\n(crudo)", BRONCE), ("normalizar\ntry_cast · trim", AZUL), ("deduplicar\nel lote", VIOLETA),
             ("evaluar\nreglas", NARANJA)]
    for i, (t, c) in enumerate(pasos):
        caja(ax, 0.3 + i * 6.6, 3.0, 5.4, 2.4, t, c, tam=8)
        if i:
            flecha(ax, 0.3 + i * 6.6 - 1.1, 4.2, 0.3 + i * 6.6 - 0.1, 4.2)
    caja(ax, 28.0, 5.2, 5.8, 2.0, "plata\n(MERGE insert-only)", PLATA, tam=7.6)
    caja(ax, 28.0, 1.0, 5.8, 2.0, "cuarentena\n+ motivos", ROJO, tam=7.6)
    flecha(ax, 26.2, 4.6, 27.9, 6.1, "válidas", tam=7)
    flecha(ax, 26.2, 3.8, 27.9, 2.1, "inválidas", tam=7)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"flujo": carpeta / "b03_flujo.png"}
    flujo(rutas["flujo"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig03"))
