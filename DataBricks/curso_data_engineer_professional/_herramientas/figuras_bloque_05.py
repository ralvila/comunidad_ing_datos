"""Diagramas del Bloque 5 (Change Data Feed, borrados y purga)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, PLATA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def propagacion(destino):
    """Plata con CDF → foreachBatch + MERGE → oro."""
    fig, ax = lienzo(9.5, 3.0, (0, 32), (0, 9))
    caja(ax, 0.3, 3.0, 6.6, 3.0, "Plata\n(CDF activado)", PLATA, tam=8.2)
    caja(ax, 8.4, 5.2, 7.0, 2.4, "insert · update_postimage\ndelete", AZUL, tam=7.4)
    caja(ax, 8.4, 1.4, 7.0, 2.4, "update_preimage\n(se descarta)", GRIS, TEXTO, tam=7.4)
    flecha(ax, 7.0, 5.0, 8.3, 6.3); flecha(ax, 7.0, 4.0, 8.3, 2.6)
    caja(ax, 17.0, 3.0, 7.0, 3.0, "último cambio\npor clave\n(_commit_version)", VIOLETA, tam=7.6)
    flecha(ax, 15.5, 6.3, 16.9, 5.0)
    caja(ax, 25.4, 3.0, 6.3, 3.0, "MERGE\nen oro", AQUA, "white", tam=8.2)
    flecha(ax, 24.1, 4.5, 25.3, 4.5)
    ax.text(0.3, 8.2, "readStream.option('readChangeFeed', 'true') + foreachBatch", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def purga(destino):
    """DELETE → REORG PURGE → VACUUM."""
    fig, ax = lienzo(9.5, 2.9, (0, 32), (0, 8.5))
    pasos = [("DELETE", "nueva versión;\ndatos aún en\ntime travel", NARANJA),
             ("REORG ...\nAPPLY (PURGE)", "reescribe archivos\ncon deletion\nvectors", VIOLETA),
             ("VACUUM", "borra archivos\nfuera de la\nretención (7 d)", ROJO)]
    for i, (t, d, c) in enumerate(pasos):
        x = 0.3 + i * 11
        caja(ax, x, 4.4, 8.6, 2.6, t, c, "white", tam=8.2)
        ax.text(x + 4.3, 2.6, d, ha="center", va="center", fontsize=7.4, color=TEXTO)
        if i < 2:
            flecha(ax, x + 8.7, 5.7, x + 10.9, 5.7)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b05_{n}.png" for n in ("propagacion", "purga")}
    propagacion(rutas["propagacion"])
    purga(rutas["purga"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig05"))
