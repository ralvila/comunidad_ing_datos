"""Construye la guía teórica en PDF del Bloque 20 (desarrollo en Databricks)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_20 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_20_desarrollo_databricks" / "B20_guia_teorica.pdf"
DBX = "https://docs.databricks.com/aws/en/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 20<br/>Desarrollo en Databricks", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B20_teoria_desarrollo_databricks</b>. Resume las herramientas de Databricks que "
            "usarás a diario: notebooks, cómputo, bibliotecas, widgets, Git folders, Jobs, Unity Catalog y Delta Lake" +
            L("Databricks documentation", DBX + "introduction/") + "."))

el.append(P("1. Notebooks", "h1"))
el += tabla(["Comando", "Qué hace"], [
    ["%python / %sql / %scala / %r", "Idioma de la celda"],
    ["%md", "Texto en Markdown"],
    ["%pip install paquete==versión", "Biblioteca con alcance de notebook"],
    ["%run ./notebook", "Ejecuta otro notebook en el mismo contexto"],
    ["%sh / %fs", "Shell en el driver / atajo de dbutils.fs"],
], anchos=[2.6, 3.4])
el += tabla(["dbutils", "Para qué"], [
    ["dbutils.fs", "Listar, copiar, mover archivos (Volumes)"],
    ["dbutils.widgets", "Parámetros del notebook y de los Jobs"],
    ["dbutils.notebook.run / exit", "Ejecutar otro notebook en un contexto aparte; devolver un valor"],
    ["dbutils.secrets.get", "Leer credenciales sin escribirlas en el código"],
], anchos=[2.4, 3.6])
el.append(caja("examen", "%run comparte variables con el notebook que lo llama; dbutils.notebook.run no, pero acepta "
                         "parámetros y devuelve lo que pase dbutils.notebook.exit" +
               L("Orchestrate notebooks", DBX + "notebooks/notebook-workflows") + "."))

el.append(SALTO())
el.append(P("2. Cómputo y bibliotecas", "h1"))
el += tabla(["Tipo", "Uso"], [
    ["Serverless", "Sin administrar máquinas; notebooks y Jobs (Free Edition)"],
    ["All-purpose cluster", "Trabajo interactivo compartido"],
    ["Job compute", "Se crea para un Job y se apaga al terminar; más barato"],
    ["SQL warehouse", "SQL, dashboards y BI (Photon)"],
], anchos=[1.8, 4.2])
el += lista([
    "Databricks Runtime = versión de Spark + bibliotecas preinstaladas.",
    "Modo de acceso standard (compartido, Unity Catalog) o dedicated (un usuario).",
    "Autoescalado (mínimo/máximo de workers) y auto-terminación por inactividad" + L("Compute", DBX + "compute/") + ".",
    "Bibliotecas: %pip en el notebook, panel Environment en serverless, bibliotecas de clúster, wheels en Volumes" +
    L("Libraries", DBX + "libraries/") + ".",
])

el.append(SALTO())
el.append(P("3. Widgets, Git folders y Jobs", "h1"))
el.append(codigo('''
dbutils.widgets.text("fecha", "2024-01-01", "Fecha")
dbutils.widgets.dropdown("canal", "web", ["web", "app", "tienda"])
canal = dbutils.widgets.get("canal")      # siempre str
'''))
el += lista([
    "Los parámetros de una tarea de Job sustituyen los valores por defecto de los widgets" +
    L("Widgets", DBX + "notebooks/widgets") + ".",
    "Git folders: clonar, ramas, commit, push y pull desde el workspace; base de CI/CD" + L("Git folders", DBX + "repos/") + ".",
    "Jobs: tareas con dependencias, disparadores (cron, llegada de archivos, continuo), parámetros, reintentos y avisos" +
    L("Lakeflow Jobs", DBX + "jobs/") + ".",
    "Declarative Automation Bundles (antes Databricks Asset Bundles): Jobs y pipelines definidos en YAML.",
])
el.append(caja("mal", "Tokens o contraseñas en un notebook versionado. Usa dbutils.secrets."))

el.append(SALTO())
el.append(P("4. Unity Catalog", "h1"))
el.append(figura(fig["uc"], "Figura 1. Jerarquía de Unity Catalog: catálogo, esquema y objetos.", 15))
el += tabla(["Concepto", "Detalle"], [
    ["Nombre de tres niveles", "catalogo.esquema.tabla; USE CATALOG / USE SCHEMA"],
    ["Tabla gestionada", "UC decide la ubicación; DROP borra los datos"],
    ["Tabla externa", "Datos en tu ruta; DROP borra solo la definición"],
    ["Volumen", "/Volumes/catalogo/esquema/volumen/archivo"],
    ["Permisos", "GRANT SELECT ON TABLE ... TO `grupo`"],
], anchos=[2.0, 4.0])
el.append(P("Unity Catalog añade gobierno centralizado, linaje y auditoría" +
            L("What is Unity Catalog?", DBX + "data-governance/unity-catalog/") + "."))

el.append(SALTO())
el.append(P("5. Delta Lake", "h1"))
el.append(figura(fig["delta"], "Figura 2. Una tabla Delta: archivos Parquet y un registro de transacciones con versiones.", 15))
el.append(codigo('''
UPDATE t SET descuento = 0 WHERE metodo_pago = 'efectivo';
DELETE FROM t WHERE cantidad >= 4;
MERGE INTO t USING cambios c ON t.id = c.id
  WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *;
DESCRIBE HISTORY t;
SELECT * FROM t VERSION AS OF 0;
RESTORE TABLE t TO VERSION AS OF 2;
'''))
el += tabla(["Característica", "Detalle"], [
    ["ACID", "Escrituras atómicas y aisladas"],
    ["Esquema obligatorio", "Rechaza columnas o tipos que no encajan"],
    ["Evolución", "option(\"mergeSchema\", \"true\")"],
    ["replaceWhere", "Sobrescribe solo las filas que cumplen una condición (cargas idempotentes)"],
    ["Mantenimiento", "OPTIMIZE, liquid clustering, VACUUM"],
], anchos=[1.8, 4.2])
el.append(caja("bien", "Delta es el formato por defecto en Databricks: usa tablas gestionadas en Unity Catalog" +
               L("What is Delta Lake?", DBX + "delta/") + "."))

el.append(PageBreak())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Espacio de trabajo", "Workspace", "Entorno con notebooks, datos y cómputo"],
    ["Cómputo sin servidor", "Serverless compute", "Cómputo gestionado por Databricks"],
    ["Trabajo", "Job", "Ejecución programada de tareas"],
    ["Carpeta Git", "Git folder", "Carpeta conectada a un repositorio"],
    ["Registro de transacciones", "Transaction log", "_delta_log: versiones de una tabla Delta"],
    ["Viaje en el tiempo", "Time travel", "Consultar versiones anteriores"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Databricks notebooks</i>. <link href='" + DBX + "notebooks/' color='#257de0'>docs.databricks.com</link>",
    "Databricks. <i>Lakeflow Jobs</i>. <link href='" + DBX + "jobs/' color='#257de0'>docs.databricks.com</link>",
    "Databricks. <i>What is Unity Catalog?</i> <link href='" + DBX + "data-governance/unity-catalog/' color='#257de0'>docs.databricks.com</link>",
    "Databricks. <i>What is Delta Lake?</i> <link href='" + DBX + "delta/' color='#257de0'>docs.databricks.com</link>",
    "Delta Lake. <i>Documentation</i>. <link href='https://docs.delta.io/' color='#257de0'>docs.delta.io</link>",
])

construir(DESTINO, el, "Bloque 20 - Desarrollo en Databricks", "Bloque 20 · Desarrollo en Databricks")
