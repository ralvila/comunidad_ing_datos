"""Diagramas del Bloque 21 (despliegue)."""
from pathlib import Path

from figuras_comun import AMARILLO, AQUA, AZUL, GRIS, NARANJA, ROJO, TEXTO, TEXTO_2, caja, flecha, guardar, lienzo


def bundle(destino):
    """Un databricks.yml, varios targets."""
    fig, ax = lienzo(9.5, 3.2, (0, 40), (0, 10))
    caja(ax, 0.3, 2.5, 10.0, 5.0, "databricks.yml\nvariables · artifacts\nresources (jobs,\npipelines…) · targets", AZUL,
         tam=7.4)
    destinos = [("dev · development\n[dev ana_gomez] · en pausa", AQUA), ("staging · production\nrama main · SP", NARANJA),
                ("prod · production\nrama main · run_as SP", ROJO)]
    for i, (t, c) in enumerate(destinos):
        caja(ax, 20.0, 7.0 - i * 3.0, 14.0, 2.4, t, c, tam=7.0)
        flecha(ax, 10.4, 5.0, 19.9, 8.2 - i * 3.0)
    ax.text(12.0, 0.3, "validate → plan → deploy → run  (destroy solo en temporales)", fontsize=7.4, color=TEXTO_2)
    guardar(fig, destino)


def cicd(destino):
    """Flujo de CI/CD con Git."""
    fig, ax = lienzo(9.5, 2.6, (0, 40), (0, 8))
    pasos = [("rama feature\nGit folder +\ndeploy -t dev", GRIS, TEXTO), ("pull request\npruebas +\nvalidate", AZUL, "white"),
             ("merge a main\ndeploy -t staging\n+ integración", NARANJA, "white"), ("deploy -t prod\nservice principal", AQUA, "white")]
    for i, (t, c, tc) in enumerate(pasos):
        caja(ax, 0.3 + i * 10.0, 2.4, 8.6, 3.8, t, c, tc, tam=7.0)
        if i < 3:
            flecha(ax, 9.0 + i * 10.0, 4.3, 10.2 + i * 10.0, 4.3)
    ax.text(0.3, 0.6, "Cada paso automático en el CI (GitHub Actions, Azure DevOps…); nadie despliega a prod desde su portátil",
            fontsize=7.0, color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {n: carpeta / f"b21_{n}.png" for n in ("bundle", "cicd")}
    bundle(rutas["bundle"])
    cicd(rutas["cicd"])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig21"))
