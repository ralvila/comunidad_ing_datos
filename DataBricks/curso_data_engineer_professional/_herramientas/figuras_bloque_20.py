"""Diagramas del Bloque 20 (proyectos Python y dependencias)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def ciclo(destino):
    """Del código al job: construir, publicar en un volumen, instalar."""
    fig, ax = lienzo(9.5, 2.6, (0, 40), (0, 8))
    pasos = [("src/ +\npyproject.toml", GRIS, TEXTO), ("build →\nmi_paquete-0.1.1\n-py3-none-any.whl", AZUL, "white"),
             ("/Volumes/cat/esq/\nlibrerias/", NARANJA, "white"), ("%pip · entorno\nserverless · job", AQUA, "white")]
    for i, (t, c, tc) in enumerate(pasos):
        caja(ax, 0.3 + i * 10.0, 2.6, 8.6, 3.4, t, c, tc, tam=7.2)
        if i < 3:
            flecha(ax, 9.0 + i * 10.0, 4.3, 10.2 + i * 10.0, 4.3)
    ax.text(0.3, 0.6, "Cada cambio de código = versión nueva (los entornos se guardan en caché)", fontsize=7.4,
            color=TEXTO_2)
    guardar(fig, destino)


def precedencia(destino):
    """Orden en que Python encuentra una librería en Databricks."""
    fig, ax = lienzo(9.5, 3.0, (0, 40), (0, 10))
    niveles = [("1-2 · Carpeta actual y raíz del Git folder", AZUL), ("3 · Notebook (%pip install)", AQUA),
               ("4 · Librerías del cómputo", NARANJA), ("5 · Librerías del runtime", AMARILLO),
               ("6-7 · Carpeta actual fuera de Git folders · sys.path añadido", GRIS)]
    for i, (t, c) in enumerate(niveles):
        caja(ax, 0.3 + i * 1.5, 8.0 - i * 1.8, 30.0 - i * 1.5, 1.5, t, c,
             TEXTO if c in (AMARILLO, GRIS) else "white", tam=7.2)
    ax.text(33.0, 8.4, "gana", fontsize=8, color=ROJO, fontweight="bold")
    ax.text(33.0, 1.0, "pierde", fontsize=8, color=TEXTO_2)
    flecha(ax, 34.0, 7.8, 34.0, 1.8)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b20_{n}.png" for n in ("ciclo", "precedencia")}
    ciclo(rutas["ciclo"])
    precedencia(rutas["precedencia"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig20"))
