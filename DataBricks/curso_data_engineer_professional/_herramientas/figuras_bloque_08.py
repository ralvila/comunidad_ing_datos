"""Diagramas del Bloque 8 (UDF)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, PLATA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def viaje(destino):
    """El viaje de los datos en una UDF de Python."""
    fig, ax = lienzo(9.5, 3.0, (0, 32), (0, 9))
    caja(ax, 0.3, 3.0, 8.5, 3.2, "JVM (Spark / Photon)\nfilas en formato interno", AZUL, tam=7.8)
    caja(ax, 22.5, 3.0, 9.2, 3.2, "Proceso Python\ntu función", NARANJA, tam=7.8)
    flecha(ax, 9.0, 5.4, 22.3, 5.4, "serializar (pickle fila a fila · Arrow por lotes)", tam=7)
    flecha(ax, 22.3, 3.8, 9.0, 3.8, "deserializar resultados", tam=7)
    ax.text(0.3, 1.5, "El optimizador no ve dentro de la UDF: sin pushdown, sin codegen, sin Photon.", fontsize=7.8,
            color=ROJO, fontweight="bold")
    guardar(fig, destino)


def escalera(destino):
    """Orden de preferencia."""
    fig, ax = lienzo(9.5, 2.8, (0, 32), (0, 8.5))
    pasos = [("Funciones nativas", AQUA), ("UDF SQL\n(Unity Catalog)", AQUA), ("Pandas UDF /\nArrow", VIOLETA),
             ("UDF Python\nfila a fila", ROJO)]
    for i, (t, c) in enumerate(pasos):
        caja(ax, 0.3 + i * 8, 1.0 + i * 1.3, 7.2, 2.4, t, c, tam=7.8)
    ax.text(0.3, 7.6, "De más rápida (izquierda) a más lenta (derecha): baja un escalón solo si el anterior no sirve.",
            fontsize=7.6, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b08_{n}.png" for n in ("viaje", "escalera")}
    viaje(rutas["viaje"])
    escalera(rutas["escalera"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig08"))
