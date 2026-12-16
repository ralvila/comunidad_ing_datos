"""Diagramas del Bloque 16 (Lakeflow Jobs I)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, BRONCE, GRIS, NARANJA, ORO, PLATA, TEXTO, TEXTO_2, VIOLETA, caja,
                           flecha, guardar, lienzo)


def dag(destino):
    """DAG del job del bloque con su línea de tiempo simulada."""
    fig, ax = lienzo(9.5, 3.4, (0, 30), (0, 10.5))
    caja(ax, 0.3, 6.6, 5.6, 1.8, "bronce_pedidos\n4 min", BRONCE, tam=8)
    caja(ax, 0.3, 2.2, 5.6, 1.8, "clientes_plata\n2 min", PLATA, TEXTO, tam=8)
    caja(ax, 8.2, 6.6, 5.6, 1.8, "pedidos_plata\n6 min", PLATA, TEXTO, tam=8)
    caja(ax, 16.1, 4.4, 5.6, 1.8, "oro_ventas\n3 min", ORO, tam=8)
    caja(ax, 24.0, 4.4, 5.6, 1.8, "validar\n1 min", AQUA, tam=8)
    flecha(ax, 6.0, 7.5, 8.1, 7.5)
    flecha(ax, 13.9, 7.4, 16.0, 5.7)
    flecha(ax, 6.0, 3.1, 16.0, 4.9)
    flecha(ax, 21.8, 5.3, 23.9, 5.3)
    ax.text(15, 9.6, "camino crítico: bronce_pedidos → pedidos_plata → oro_ventas → validar = 14 min",
            ha="center", fontsize=8.3, color=NARANJA, fontweight="bold")
    ax.text(15, 0.6, "nivel 1 en paralelo: bronce_pedidos y clientes_plata", ha="center", fontsize=8, color=TEXTO_2)
    guardar(fig, destino)


def disparadores(destino):
    """Formas de iniciar un job."""
    fig, ax = lienzo(9.5, 2.6, (0, 30), (0, 8))
    datos = [("Programado\n(cron Quartz)", AZUL, "por tiempo"), ("Llegada de\narchivos", NARANJA, "por datos"),
             ("Actualización\nde tablas", VIOLETA, "por datos"), ("Continuo", AQUA, "siempre activo"),
             ("Manual / API", GRIS, "a demanda")]
    for i, (t, c, s) in enumerate(datos):
        x = 0.3 + i * 6.0
        caja(ax, x, 4.0, 5.4, 2.4, t, c, TEXTO if c == GRIS else "white", tam=8.2)
        flecha(ax, x + 2.7, 3.9, x + 2.7, 2.4)
        ax.text(x + 2.7, 1.5, s, ha="center", fontsize=8, color=TEXTO_2)
    ax.text(15, 0.3, "Job (un solo disparador por job)", ha="center", fontsize=8.6, color=TEXTO, fontweight="bold")
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"dag": carpeta / "b16_dag.png", "disparadores": carpeta / "b16_disparadores.png"}
    dag(rutas["dag"])
    disparadores(rutas["disparadores"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig16"))
