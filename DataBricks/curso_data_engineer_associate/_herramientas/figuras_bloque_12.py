"""Diagramas del Bloque 12 (Databricks SQL)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, VIOLETA, caja, flecha, guardar, lienzo, marco


def escalado(destino):
    """Tamaño (velocidad) frente a número de clústeres (concurrencia)."""
    fig, ax = lienzo(9.5, 3.4, (0, 30), (0, 10))
    marco(ax, 0.2, 0.6, 13.8, 8.8, "Tamaño: velocidad de cada consulta")
    for i, (t, w) in enumerate([("2X-Small", 3.2), ("Small", 4.2), ("Large", 5.8), ("2X-Large", 7.6)]):
        caja(ax, 0.8, 6.7 - i * 1.6, w, 1.1, t, AZUL, tam=7.5)
    ax.text(10.6, 2.0, "más grande =\nmás rápida", fontsize=7.8, color=TEXTO_2, ha="center")
    marco(ax, 15.6, 0.6, 14.2, 8.8, "Clústeres: concurrencia")
    for i in range(3):
        caja(ax, 16.3 + i * 4.4, 5.8, 3.8, 1.6, f"clúster {i + 1}", AQUA, tam=7.8)
        for j in range(2):
            caja(ax, 16.6 + i * 4.4, 3.6 - j * 1.3, 3.2, 0.9, "consulta", GRIS, TEXTO, tam=6.8)
    ax.text(22.7, 0.9, "mín./máx. de clústeres según la cola", fontsize=7.8, color=TEXTO_2, ha="center")
    guardar(fig, destino)


def alerta(destino):
    """Ciclo de una alerta."""
    fig, ax = lienzo(9.5, 2.4, (0, 30), (0, 7))
    pasos = [("Horario\n(cada día 8:00)", VIOLETA), ("Consulta SQL\nen el warehouse", AZUL),
             ("Condición\nminimo < 10000", NARANJA), ("Destino\nemail · Slack", ROJO)]
    for i, (t, c) in enumerate(pasos):
        caja(ax, 0.3 + i * 7.6, 2.4, 6.2, 2.4, t, c, tam=8.5)
        if i:
            flecha(ax, 0.3 + i * 7.6 - 1.3, 3.6, 0.3 + i * 7.6 - 0.1, 3.6)
    ax.text(15, 0.6, "estados: OK · TRIGGERED (se cumple la condición) · UNKNOWN (sin datos o error)",
            ha="center", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"escalado": carpeta / "b12_escalado.png", "alerta": carpeta / "b12_alerta.png"}
    escalado(rutas["escalado"])
    alerta(rutas["alerta"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig12"))
