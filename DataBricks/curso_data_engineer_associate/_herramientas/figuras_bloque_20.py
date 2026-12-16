"""Diagramas del Bloque 20 (monitoreo y diagnóstico)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo


def skew(destino):
    """Duración de las tareas de un stage con y sin sesgo."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9.5))
    for lado, (x0, titulo, tam) in enumerate([(0.5, "Sin sesgo: tareas parecidas", [3, 3.4, 3.1, 2.9, 3.3, 3.0, 3.2, 3.1]),
                                              (15.5, "Con sesgo: una tarea gigante", [1.2, 1.4, 1.1, 1.3, 7.2, 1.2, 1.0, 1.3])]):
        ax.text(x0 + 7, 8.6, titulo, ha="center", fontsize=8.6, color=TEXTO, fontweight="bold")
        for i, h in enumerate(tam):
            c = ROJO if h > 5 else (AQUA if lado == 0 else AZUL)
            ax.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
                (x0 + i * 1.7, 0.8), 1.3, h, color=c))
        ax.plot([x0 - 0.2, x0 + 13.6], [0.8, 0.8], color=GRIS, lw=1)
    ax.text(22.5, 8.0 - 0.2, "", fontsize=7)
    ax.text(25.5, 7.4, "max ≫ mediana\n→ spill, OOM", fontsize=7.8, color=ROJO, ha="left")
    ax.text(7.5, 0.1, "filas (o tiempo) por tarea", ha="center", fontsize=7.4, color=TEXTO_2)
    ax.text(22.5, 0.1, "filas (o tiempo) por tarea", ha="center", fontsize=7.4, color=TEXTO_2)
    guardar(fig, destino)


def diagnostico(destino):
    """Árbol de decisión simple para un job que falla."""
    fig, ax = lienzo(9.5, 3.4, (0, 30), (0, 10.5))
    caja(ax, 10.5, 8.0, 9.0, 2.0, "El job falló: ¿qué dice el error?", VIOLETA, "white", tam=8.2)
    ramas = [("OutOfMemoryError\nDRIVER_OUT_OF_MEMORY", "OOM: collect/toPandas,\nbroadcast grande, sesgo", ROJO),
             ("ModuleNotFoundError\nconflicto de versiones", "Librerías: fijar\nversiones, entorno", NARANJA),
             ("CLUSTER_ERROR\nLAUNCH_FAILURE", "Arranque: cuotas,\ninstancia, init script", AMARILLO),
             ("UNRESOLVED_COLUMN\nPERMISSION_DENIED", "Datos o permisos:\nesquema, run_as, GRANT", AZUL)]
    for i, (sintoma, causa, c) in enumerate(ramas):
        x = 0.3 + i * 7.5
        caja(ax, x, 4.2, 6.9, 2.3, sintoma, GRIS, TEXTO, tam=7.2)
        caja(ax, x, 0.6, 6.9, 2.6, causa, c, TEXTO if c == AMARILLO else "white", tam=7.4)
        flecha(ax, 15, 7.9, x + 3.45, 6.6)
        flecha(ax, x + 3.45, 4.1, x + 3.45, 3.3)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b20_{n}.png" for n in ("skew", "diagnostico")}
    skew(rutas["skew"])
    diagnostico(rutas["diagnostico"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig20"))
