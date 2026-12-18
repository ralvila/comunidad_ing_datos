"""Diagramas del Bloque 1 (plataforma y workspace)."""
from pathlib import Path

from figuras_comun import (AMARILLO, AQUA, AZUL, BRONCE, GRIS, NARANJA, ORO, PLATA, TEXTO, TEXTO_2, VIOLETA,
                           caja, flecha, guardar, lienzo, marco)


def evolucion(destino):
    """Data warehouse, data lake y lakehouse."""
    fig, ax = lienzo(9.5, 3.6, (0, 30), (0, 11))
    titulos = [("Data warehouse", 0.5), ("Data lake", 10.5), ("Lakehouse", 20.5)]
    for t, x in titulos:
        ax.text(x + 4.5, 10.4, t, ha="center", fontsize=11, fontweight="bold", color=TEXTO)
    # warehouse
    caja(ax, 0.5, 6.6, 9, 2.6, "BI y reportes (SQL)", AZUL, tam=9)
    caja(ax, 0.5, 3.4, 9, 2.6, "Almacenamiento propietario\n(solo datos estructurados)", GRIS, TEXTO, tam=8.5)
    ax.text(5, 1.8, "✔ ACID, rendimiento\n✘ caro, cerrado, sin ML", ha="center", fontsize=8.5, color=TEXTO_2)
    # lake
    caja(ax, 10.5, 6.6, 4.3, 2.6, "Ciencia\nde datos", VIOLETA, tam=8.5)
    caja(ax, 15.2, 6.6, 4.3, 2.6, "ML", VIOLETA, tam=8.5)
    caja(ax, 10.5, 3.4, 9, 2.6, "Archivos abiertos en la nube\n(CSV, JSON, Parquet, imágenes)", GRIS, TEXTO,
         tam=8.5)
    ax.text(15, 1.8, "✔ barato, flexible\n✘ sin ACID ni gobierno: \"pantano\"", ha="center", fontsize=8.5,
            color=TEXTO_2)
    # lakehouse
    caja(ax, 20.5, 8.0, 2.85, 1.6, "BI", AZUL, tam=8)
    caja(ax, 23.57, 8.0, 2.85, 1.6, "Streaming", NARANJA, tam=8)
    caja(ax, 26.65, 8.0, 2.85, 1.6, "ML / IA", VIOLETA, tam=8)
    caja(ax, 20.5, 6.1, 9, 1.6, "Gobierno: Unity Catalog", AQUA, tam=8.5)
    caja(ax, 20.5, 4.2, 9, 1.6, "Delta Lake (ACID)", AMARILLO, TEXTO, tam=8.5)
    caja(ax, 20.5, 2.3, 9, 1.6, "Archivos abiertos en la nube", GRIS, TEXTO, tam=8.5)
    ax.text(25, 0.9, "✔ una sola copia, abierta, con ACID", ha="center", fontsize=8.5, color=TEXTO_2)
    guardar(fig, destino)


def plataforma(destino):
    """Componentes de la Data Intelligence Platform."""
    fig, ax = lienzo(9.5, 5.0, (0, 30), (0, 16))
    caja(ax, 0.5, 13.3, 29, 2.0, "Databricks Assistant · Genie · búsqueda inteligente (IA que entiende tus datos)",
         VIOLETA, tam=9)
    casos = [("Lakeflow\nConnect\n(ingesta)", AZUL), ("Lakeflow Spark\nDeclarative\nPipelines", AZUL),
             ("Lakeflow\nJobs\n(orquestación)", AZUL), ("Databricks SQL\n+ AI/BI", NARANJA),
             ("Mosaic AI /\nAgent Bricks", VIOLETA)]
    for i, (t, c) in enumerate(casos):
        caja(ax, 0.5 + i * 5.85, 8.6, 5.55, 4.2, t, c, tam=8.5)
    caja(ax, 0.5, 6.0, 29, 2.0, "Motores de cómputo: Apache Spark + Photon (serverless o clásico)", TEXTO, tam=9)
    caja(ax, 0.5, 3.4, 29, 2.0, "Unity Catalog: permisos, linaje, auditoría, descubrimiento", AQUA, tam=9)
    caja(ax, 0.5, 0.8, 29, 2.0, "Delta Lake (y Apache Iceberg) sobre almacenamiento de objetos en la nube",
         AMARILLO, TEXTO, tam=9)
    guardar(fig, destino)


def arquitectura(destino):
    """Control plane y compute plane."""
    fig, ax = lienzo(9.5, 4.6, (0, 30), (0, 15))
    marco(ax, 0.3, 8.2, 13.2, 6.4, "CUENTA DE DATABRICKS · Control plane")
    for i, t in enumerate(["Aplicación web", "API REST", "Programador\nde Jobs", "Código de\nnotebooks"]):
        caja(ax, 0.8 + (i % 2) * 6.3, 11.4 - (i // 2) * 2.6, 5.9, 2.0, t, AZUL, tam=8.5)
    marco(ax, 15, 8.2, 14.6, 6.4, "CUENTA DE DATABRICKS · Compute plane serverless")
    for i, t in enumerate(["Notebooks", "Jobs", "Pipelines", "SQL warehouses"]):
        caja(ax, 15.5 + (i % 2) * 7.1, 11.4 - (i // 2) * 2.6, 6.6, 2.0, t, AQUA, tam=8.5)
    marco(ax, 0.3, 0.3, 13.2, 6.6, "TU CUENTA DE LA NUBE · Compute plane clásico")
    caja(ax, 0.8, 3.3, 5.9, 2.2, "Driver", NARANJA, tam=8.5)
    caja(ax, 7.1, 3.3, 5.9, 2.2, "Workers", NARANJA, tam=8.5)
    ax.text(6.9, 1.6, "Clusters all-purpose y jobs compute\nSQL warehouses pro / classic", ha="center",
            fontsize=8, color=TEXTO_2)
    marco(ax, 15, 0.3, 14.6, 6.6, "ALMACENAMIENTO DE OBJETOS (S3 · ADLS · GCS)")
    caja(ax, 15.5, 3.3, 6.6, 2.2, "Tablas Delta\n(Parquet + _delta_log)", AMARILLO, TEXTO, tam=8)
    caja(ax, 22.6, 3.3, 6.6, 2.2, "Volúmenes\n(archivos)", AMARILLO, TEXTO, tam=8)
    ax.text(22.3, 1.4, "Los datos viven aquí, no en el cómputo", ha="center", fontsize=8, color=TEXTO_2)
    flecha(ax, 13.6, 11.4, 14.9, 11.4, "gestiona")
    flecha(ax, 7, 8.1, 7, 7.0, "gestiona")
    flecha(ax, 22.3, 8.1, 22.3, 7.0, "lee/escribe")
    flecha(ax, 13.6, 4.4, 14.9, 4.4, "lee/\nescribe", desplaz=0.4)
    guardar(fig, destino)


def medallion(destino):
    """Arquitectura medallion."""
    fig, ax = lienzo(9.5, 3.0, (0, 30), (0, 9))
    caja(ax, 0.3, 3.0, 5.2, 3.6, "Landing\n(archivos\ncrudos)", GRIS, TEXTO, tam=9)
    caja(ax, 7.0, 3.0, 6.6, 3.6, "BRONCE\ndatos crudos\n+ auditoría", BRONCE, tam=9)
    caja(ax, 15.1, 3.0, 6.6, 3.6, "PLATA\nlimpios y\nconformados", PLATA, tam=9)
    caja(ax, 23.2, 3.0, 6.5, 3.6, "ORO\nagregados para\nel negocio", ORO, TEXTO, tam=9)
    flecha(ax, 5.6, 4.8, 6.9, 4.8, "ingesta")
    flecha(ax, 13.7, 4.8, 15.0, 4.8, "limpieza")
    flecha(ax, 21.8, 4.8, 23.1, 4.8, "agregación")
    ax.text(15, 1.4, "Calidad, estructura y valor de negocio crecientes  →", ha="center", fontsize=9,
            color=TEXTO_2)
    ax.text(15, 7.8, "Cada capa = tablas Delta gobernadas por Unity Catalog", ha="center", fontsize=9,
            color=TEXTO_2)
    guardar(fig, destino)


def generar_todas(carpeta):
    carpeta = Path(carpeta); carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {}
    for k, fn in [("evolucion", evolucion), ("plataforma", plataforma), ("arquitectura", arquitectura),
                  ("medallion", medallion)]:
        rutas[k] = carpeta / f"b01_{k}.png"; fn(rutas[k])
    return rutas


if __name__ == "__main__":
    print(generar_todas("/tmp/fig01"))
