"""Diagramas del Bloque 2 (cómputo)."""
from pathlib import Path

from figuras_comun import AQUA, AZUL, GRIS, NARANJA, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo, marco


def familias(destino):
    """Mapa de tipos de cómputo."""
    fig, ax = lienzo(9.5, 4.2, (0, 30), (0, 13))
    marco(ax, 0.3, 6.8, 14.2, 5.9, "SERVERLESS (cuenta de Databricks)")
    for i, t in enumerate(["Notebooks", "Jobs", "Pipelines", "SQL warehouse\nserverless"]):
        caja(ax, 0.8 + (i % 2) * 6.8, 9.6 - (i // 2) * 2.5, 6.3, 2.0, t, AQUA, tam=8.5)
    marco(ax, 15.5, 6.8, 14.2, 5.9, "CLÁSICO (tu cuenta de la nube)")
    for i, t in enumerate(["All-purpose\n(interactivo)", "Jobs compute\n(producción)", "SQL warehouse\npro / classic",
                           "Instance pools\n(arranque rápido)"]):
        caja(ax, 16.0 + (i % 2) * 6.8, 9.6 - (i // 2) * 2.5, 6.3, 2.0, t, NARANJA, tam=8.5)
    filas = [("Arranque", "segundos", "minutos (o menos con pools)"),
             ("Administración", "ninguna", "runtime, nodos, workers, políticas"),
             ("Pago", "solo DBU, solo mientras se usa", "DBU + máquinas de la nube"),
             ("Límites", "Spark Connect, sin RDD ni init scripts", "control total")]
    for i, (a, b, c) in enumerate(filas):
        y = 5.4 - i * 1.4
        ax.text(0.5, y, a, fontsize=8.5, fontweight="bold", color=TEXTO)
        ax.text(7.4, y, b, fontsize=8.5, color=TEXTO_2, ha="center")
        ax.text(22.6, y, c, fontsize=8.5, color=TEXTO_2, ha="center")
    guardar(fig, destino)


def cluster(destino):
    """Anatomía de un cluster clásico con autoescalado."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    caja(ax, 0.5, 4.0, 6.0, 3.2, "Driver\n(coordina, plan,\nresultados)", AZUL, tam=8.5)
    for i in range(6):
        color = NARANJA if i < 3 else GRIS
        txt = "Worker" if i < 3 else "Worker\n(autoescalado)"
        caja(ax, 9.5 + (i % 3) * 6.7, 6.3 - (i // 3) * 3.7, 6.2, 2.9, txt, color, "white" if i < 3 else TEXTO,
             tam=8)
    flecha(ax, 6.6, 5.6, 9.4, 7.6, "tareas")
    flecha(ax, 6.6, 5.6, 9.4, 3.8)
    ax.text(19.6, 10.0, "min_workers = 3   ·   max_workers = 6", ha="center", fontsize=9, color=TEXTO)
    ax.text(15, 0.6, "Auto-terminación: se apaga tras N minutos sin actividad  ·  Photon: motor vectorizado",
            ha="center", fontsize=8.5, color=TEXTO_2)
    guardar(fig, destino)


def warehouse(destino):
    """Tamaño frente a número de clusters de un SQL warehouse."""
    fig, (a1, a2) = __import__("matplotlib.pyplot").pyplot.subplots(1, 2, figsize=(9.5, 3.2), dpi=200)
    for ax in (a1, a2):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    a1.set_title("Subir el TAMAÑO\n→ cada consulta más rápida", fontsize=10, fontweight="bold")
    caja(a1, 0.5, 2.0, 2.5, 2.5, "Small", AZUL, tam=8)
    caja(a1, 4.2, 1.0, 5.3, 6.0, "Large", AZUL, tam=10)
    a2.set_title("Subir el Nº DE CLUSTERS\n→ más consultas a la vez", fontsize=10, fontweight="bold")
    for i in range(3):
        caja(a2, 0.6 + i * 3.1, 2.0, 2.6, 2.6, f"Small\n#{i + 1}", VIOLETA, tam=8)
    a2.text(5, 0.6, "min 1 · max 3 clusters", ha="center", fontsize=8.5, color=TEXTO_2)
    guardar(fig, destino)


def decision(destino):
    """Árbol de decisión para elegir el cómputo."""
    fig, ax = lienzo(9.5, 4.4, (0, 30), (0, 14))
    caja(ax, 10, 11.6, 10, 2.0, "¿Necesitas RDD, R, Scala,\nGPU o init scripts?", TEXTO, tam=8.5)
    caja(ax, 22.5, 11.6, 7.2, 2.0, "Cluster clásico\ndedicated", NARANJA, tam=8.5)
    flecha(ax, 20.1, 12.6, 22.4, 12.6, "sí")
    caja(ax, 10, 7.6, 10, 2.0, "¿Qué carga es?", TEXTO, tam=9)
    flecha(ax, 15, 11.5, 15, 9.7, "no", desplaz=0)
    opciones = [("Interactiva", "Serverless\nnotebooks", 0.3), ("Job", "Serverless jobs\n(Standard si\npuede esperar)", 6.3),
                ("Pipeline", "Serverless\npipelines", 12.3), ("BI / SQL", "SQL warehouse\nserverless", 18.3),
                ("Streaming\ncontinuo", "Clásico o\npipeline continuo", 24.3)]
    for etiqueta, destino_txt, x in opciones:
        caja(ax, x, 0.4, 5.4, 3.4, destino_txt, AQUA, tam=7.8)
        flecha(ax, 15, 7.5, x + 2.7, 3.9)
        ax.text(x + 2.7, 4.6, etiqueta, ha="center", fontsize=7.8, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("familias", familias), ("cluster", cluster), ("warehouse", warehouse), ("decision", decision)]:
        rutas[k] = carpeta / f"b02_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig02"))
