"""Diagramas del Bloque 17 (diseño y mantenimiento de tablas)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def delta_log(destino):
    """Carpeta de una tabla Delta: Parquet + _delta_log con commits y checkpoint."""
    fig, ax = lienzo(9.5, 3.2, (0, 40), (0, 10))
    for i, (t, c) in enumerate([("000.json\nCREATE\nadd A, add B", AZUL), ("001.json\nDELETE\nremove A, add C", AZUL),
                                ("002.json\nOPTIMIZE\nremove B, C · add D", AZUL),
                                ("…010.checkpoint\n.parquet\nestado completo", NARANJA)]):
        caja(ax, 0.3 + i * 10.0, 5.2, 9.2, 3.4, t, c, tam=7.4)
    for i in range(3):
        flecha(ax, 9.6 + i * 10.0, 6.9, 10.2 + i * 10.0, 6.9)
    ax.text(0.3, 3.4, "Versión actual = todos los add sin su remove  →  { D }", fontsize=8.2, color=TEXTO)
    ax.text(0.3, 1.8, "Time travel a la v1 = { B, C }  ·  A, B y C siguen en disco hasta el VACUUM", fontsize=8.2,
            color=TEXTO_2)
    guardar(fig, destino)


def disposicion(destino):
    """Misma tabla sin organizar, particionada y con liquid clustering."""
    fig, ax = lienzo(9.5, 3.6, (0, 40), (0, 12))
    titulos = [("Sin organizar", GRIS), ("PARTITIONED BY (fecha)", NARANJA), ("CLUSTER BY (cliente, fecha)", AQUA)]
    for k, (t, c) in enumerate(titulos):
        x0 = 0.3 + k * 13.3
        ax.text(x0, 10.8, t, fontsize=8.4, color=TEXTO, fontweight="bold")
        for f in range(3):
            for j in range(3):
                if k == 0:
                    texto, col = "cli 0-499\ndías 1-60", GRIS
                elif k == 1:
                    texto, col = f"día {f + 1}\ncli 0-499", NARANJA
                else:
                    texto, col = f"cli {(f * 3 + j) * 55}-{(f * 3 + j) * 55 + 54}", AQUA
                caja(ax, x0 + j * 4.1, 7.0 - f * 2.6, 3.8, 2.2, texto, col, TEXTO if k == 0 else "white", tam=5.6)
    ax.text(0.3, 0.4, "Filtro cliente = 7:  lee 9 de 9   ·   lee 9 de 9 (todas las carpetas)   ·   lee 1 de 9",
            fontsize=7.8, color=ROJO)
    guardar(fig, destino)


def dv(destino):
    """DELETE sin y con deletion vectors."""
    fig, ax = lienzo(9.5, 2.8, (0, 40), (0, 9))
    caja(ax, 0.3, 5.0, 8.0, 2.6, "archivo 1 GB\n1 fila a borrar", GRIS, TEXTO, tam=7.4)
    flecha(ax, 8.4, 6.3, 11.4, 6.3, "sin DV")
    caja(ax, 11.5, 5.0, 11.0, 2.6, "reescribe 1 GB entero\n(copy-on-write)", ROJO, tam=7.4)
    caja(ax, 0.3, 1.0, 8.0, 2.6, "archivo 1 GB\n1 fila a borrar", GRIS, TEXTO, tam=7.4)
    flecha(ax, 8.4, 2.3, 11.4, 2.3, "con DV")
    caja(ax, 11.5, 1.0, 11.0, 2.6, "escribe un vector de\nunos bytes (merge-on-read)", AQUA, tam=7.4)
    caja(ax, 26.0, 1.0, 13.5, 2.6, "OPTIMIZE / REORG PURGE /\noptimización predictiva limpian", AMARILLO, TEXTO, tam=7.2)
    flecha(ax, 22.6, 2.3, 25.9, 2.3)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b17_{n}.png" for n in ("delta_log", "disposicion", "dv")}
    delta_log(rutas["delta_log"])
    disposicion(rutas["disposicion"])
    dv(rutas["dv"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig17"))
