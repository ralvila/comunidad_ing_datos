"""Diagramas del Bloque 19 (pruebas)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def tipos(destino):
    """Pirámide de pruebas + expectativas en producción."""
    fig, ax = lienzo(9.5, 3.4, (0, 40), (0, 11))
    caja(ax, 1.0, 0.6, 20.0, 2.8, "Unitarias: funciones, datos inventados, segundos", AQUA, tam=7.6)
    caja(ax, 4.0, 3.8, 14.0, 2.8, "Integración: esquema de pruebas", AZUL, tam=7.6)
    caja(ax, 7.0, 7.0, 8.0, 2.8, "Extremo a extremo", NARANJA, tam=7.4)
    ax.text(1.0, 10.4, "Antes de desplegar (CI/CD): ¿el CÓDIGO hace lo que debe?", fontsize=7.8, color=TEXTO)
    caja(ax, 25.0, 3.8, 14.5, 4.6, "Expectativas del pipeline\nen producción:\n¿los DATOS son válidos?", AMARILLO,
         TEXTO, tam=7.6)
    flecha(ax, 21.2, 5.2, 24.9, 6.0, "despliegue")
    guardar(fig, destino)


def flujo(destino):
    """Del cambio al despliegue con pytest como puerta."""
    fig, ax = lienzo(9.5, 2.6, (0, 40), (0, 8))
    caja(ax, 0.3, 3.0, 7.0, 2.6, "cambio en\ntransformaciones.py", GRIS, TEXTO, tam=7.2)
    caja(ax, 9.5, 3.0, 8.0, 2.6, "pytest\n(fixture spark)", AZUL, tam=7.4)
    caja(ax, 21.0, 5.0, 8.0, 2.2, "código 0 → seguir", AQUA, tam=7.2)
    caja(ax, 21.0, 1.0, 8.0, 2.2, "código 1 → bloquear", ROJO, tam=7.2)
    caja(ax, 32.0, 5.0, 7.7, 2.2, "integración → desplegar", NARANJA, tam=6.8)
    flecha(ax, 7.4, 4.3, 9.4, 4.3)
    flecha(ax, 17.6, 4.8, 20.9, 6.0)
    flecha(ax, 17.6, 3.8, 20.9, 2.1)
    flecha(ax, 29.1, 6.1, 31.9, 6.1)
    ax.text(0.3, 0.2, "En el notebook: filtrar monto >= 0 por error → 1 prueba falla → no se despliega", fontsize=7.2,
            color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b19_{n}.png" for n in ("tipos", "flujo")}
    tipos(rutas["tipos"])
    flujo(rutas["flujo"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig19"))
