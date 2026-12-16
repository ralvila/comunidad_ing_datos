"""Construye la guía teórica en PDF del Bloque 4 (bases de datos, tablas y vistas + Spark SQL/PySpark esencial)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from comun import DBX
from figuras_bloque_04 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_04_tablas_vistas" / "B04_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 4<br/>Bases de datos, tablas y vistas", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B04_teoria_tablas_vistas</b>. Aquí aprendes dónde viven los datos en Unity "
            "Catalog, qué tipos de tablas y vistas existen y cómo escribir la misma lógica en SQL y en PySpark. El "
            "examen lo evalúa sobre todo en la sección 3 (transformación, 22 %): crear tablas y vistas, elegir entre "
            "SQL y DataFrames y escribir consultas seguras. Los permisos sobre estos objetos llegan en los Bloques "
            "22 a 24."))

el.append(P("1. El espacio de nombres de tres niveles", "h1"))
el.append(P("Unity Catalog organiza los objetos en <b>catalogo.esquema.objeto</b>" +
            L("Unity Catalog object model", DBX + "data-governance/unity-catalog/") + ". En Free Edition tienes el "
            "catálogo <b>workspace</b> (el tuyo), <b>samples</b> (datos de ejemplo, solo lectura) y <b>system</b> "
            "(tablas del sistema)."))
el.append(figura(fig["nombres"], "Figura 1. Metastore, catálogos, esquemas y objetos.", 16))
el += tabla(["Comando", "Para qué"], [
    ["USE CATALOG workspace / USE SCHEMA curso_de", "Fija el catálogo y el esquema por defecto de la sesión"],
    ["SELECT current_catalog(), current_schema()", "Muestra dónde estás"],
    ["CREATE SCHEMA IF NOT EXISTS s COMMENT '...'", "Crea un esquema (SCHEMA y DATABASE son sinónimos)"],
    ["DROP SCHEMA s CASCADE", "Borra el esquema y todo su contenido (sin CASCADE falla si no está vacío)"],
    ["CREATE SCHEMA s MANAGED LOCATION '...'", "Fija dónde se guardan las tablas gestionadas de ese esquema"],
], anchos=[2.8, 3.2])
el.append(caja("examen", "En código de producción usa nombres de <b>tres niveles</b>. Los nombres de uno o dos "
                         "niveles dependen del catálogo y el esquema actuales, que cambian entre entornos."))

el.append(SALTO())
el.append(P("2. Tablas gestionadas y externas", "h1"))
el.append(figura(fig["tipos"], "Figura 2. Qué borra DROP TABLE en cada tipo de tabla.", 16))
el += tabla(["", "Gestionada (managed)", "Externa (external)"], [
    ["Quién gestiona los archivos", "Unity Catalog", "Tú (ruta en una external location)"],
    ["Cómo se crea", "CREATE TABLE t ... (sin LOCATION)", "CREATE TABLE t ... LOCATION 's3://...'"],
    ["DROP TABLE", "Borra metadatos y datos (UNDROP 7 días)", "Borra solo metadatos"],
    ["Optimización predictiva", "Sí", "No"],
    ["Cuándo usarla", "Por defecto", "Otros sistemas leen los archivos por ruta"],
], anchos=[1.8, 2.1, 2.1])
el.append(P("Fuentes: Managed tables" + L("Managed tables", DBX + "tables/managed") + " y External tables" +
            L("External tables", DBX + "tables/external") + ". DESCRIBE EXTENDED muestra el tipo en la fila "
            "<b>Type</b> (MANAGED, EXTERNAL o VIEW). En Free Edition no hay external locations propias: las tablas "
            "externas se estudian en teoría y se retoman en el Bloque 22."))

el.append(SALTO())
el.append(P("3. Opciones al crear tablas", "h1"))
el.append(codigo('''
CREATE OR REPLACE TABLE pedidos_oro (
  id_pedido   BIGINT NOT NULL COMMENT 'Identificador del pedido',
  fecha_hora  TIMESTAMP,
  dia         DATE GENERATED ALWAYS AS (CAST(fecha_hora AS DATE)),
  canal       STRING DEFAULT 'tienda',
  id_fila     BIGINT GENERATED ALWAYS AS IDENTITY
)
COMMENT 'Pedidos para el negocio'
CLUSTER BY (dia)
TBLPROPERTIES ('capa' = 'oro');
'''))
el += tabla(["Opción", "Para qué"], [
    ["COMMENT", "Documenta la tabla y las columnas (Catalog Explorer, Genie, Assistant)"],
    ["GENERATED ALWAYS AS (expr)", "Columna calculada al escribir a partir de otras columnas"],
    ["GENERATED ALWAYS AS IDENTITY", "Claves sustitutas únicas y crecientes (no siempre consecutivas)"],
    ["DEFAULT", "Valor cuando la escritura no da la columna"],
    ["CLUSTER BY / PARTITIONED BY", "Distribución física (Bloque 3)"],
    ["TBLPROPERTIES", "Pares clave-valor (de Delta o propios)"],
], anchos=[2.4, 3.6])
el.append(P("Inserción: INSERT INTO t VALUES (...) o INSERT INTO t SELECT ... asignan columnas <b>por posición</b>; "
            "INSERT INTO t BY NAME SELECT ... lo hace <b>por nombre</b>" +
            L("INSERT", DBX + "sql/language-manual/sql-ref-syntax-dml-insert-into") + "."))

el.append(SALTO())
el.append(P("4. Vistas", "h1"))
el.append(P("Una <b>vista</b> es una consulta guardada con nombre: no almacena datos y cada lectura vuelve a "
            "ejecutar la consulta sobre los datos actuales" + L("Views", DBX + "views/") + "."))
el.append(figura(fig["vistas"], "Figura 3. Alcance de cada tipo de vista.", 15))
el += tabla(["Tipo", "Sintaxis", "Dura"], [
    ["Vista temporal", "CREATE TEMP VIEW v / df.createOrReplaceTempView(\"v\")", "La sesión"],
    ["Vista temporal global", "CREATE GLOBAL TEMP VIEW v; se lee global_temp.v", "El cluster (no en serverless)"],
    ["Vista", "CREATE VIEW esquema.v AS ...", "Hasta DROP VIEW"],
    ["Vista materializada", "CREATE MATERIALIZED VIEW esquema.mv AS ...", "Hasta DROP; se refresca"],
], anchos=[1.6, 3.0, 1.4])
el += lista([
    "Una vista persistente no puede depender de una vista temporal.",
    "Las vistas sirven para exponer subconjuntos de columnas o filas y para reutilizar lógica; con permisos sobre "
    "la vista (y no sobre la tabla) se limita lo que ve cada grupo (Bloque 24).",
    "La vista materializada guarda el resultado y la refresca un pipeline gestionado, incrementalmente cuando es "
    "posible" + L("Materialized views", DBX + "views/materialized") + " (Bloques 11 y 14).",
])

el.append(SALTO())
el.append(P("5. Spark SQL y PySpark: el mismo motor", "h1"))
el.append(figura(fig["sql_df"], "Figura 4. SQL y DataFrames generan el mismo plan.", 15))
el.append(codigo('''
# SQL
spark.sql("""SELECT canal, COUNT(*) AS pedidos FROM pedidos
             WHERE estado = 'completado' GROUP BY canal""")

# DataFrames
(spark.table("pedidos").filter("estado = 'completado'")
      .groupBy("canal").agg(F.count("*").alias("pedidos")))

# Pasar de uno a otro
df.createOrReplaceTempView("v")          # DataFrame → SQL
spark.table("v")                         # SQL → DataFrame
'''))
el += tabla(["Necesito...", "SQL", "PySpark"], [
    ["Filtrar", "WHERE", "filter / where"],
    ["Columnas nuevas", "SELECT expr AS c", "withColumn / select"],
    ["Agregar", "GROUP BY + COUNT, SUM...", "groupBy().agg()"],
    ["Unir", "JOIN ... ON", "join(otro, on, how)"],
    ["Desanidar un array", "explode(items) / LATERAL VIEW", "F.explode(\"items\")"],
    ["Escribir", "CREATE TABLE AS / INSERT", "write.saveAsTable / insertInto"],
], anchos=[1.6, 2.2, 2.2])
el.append(caja("tip", "Elige el lenguaje que haga el código más claro. SQL suele ganar en consultas y "
                          "transformaciones de tablas; PySpark, cuando hay lógica de programación (bucles, funciones, "
                          "parámetros)."))

el.append(SALTO())
el.append(P("6. Consultas parametrizadas e IDENTIFIER", "h1"))
el.append(codigo('''
spark.sql("""SELECT COUNT(*) FROM pedidos
             WHERE canal = :canal AND fecha_hora >= :desde""",
          args={"canal": "web", "desde": "2025-01-07"})

spark.sql("""CREATE OR REPLACE TABLE IDENTIFIER(:destino) AS
             SELECT * FROM pedidos WHERE canal = :canal""",
          args={"destino": "workspace.curso_de.pedidos_web", "canal": "web"})
'''))
el += lista([
    "Los marcadores (:nombre) envían <b>valores</b>, nunca texto SQL: evitan la inyección de SQL" +
    L("Parameter markers", DBX + "sql/language-manual/sql-ref-parameter-marker") + ".",
    "IDENTIFIER(:t) permite que el nombre de una tabla, columna o esquema sea un parámetro" +
    L("IDENTIFIER clause", DBX + "sql/language-manual/sql-ref-names-identifier-clause") + ".",
    "En el editor SQL y en los dashboards, los parámetros se escriben igual (:param) y aparecen como campos.",
])
el.append(caja("mal", "spark.sql(f\"... WHERE canal = '{entrada_usuario}'\"): con la entrada web' OR '1'='1 la "
                      "consulta devuelve todas las filas."))

el.append(SALTO())
el.append(P("7. Explorar metadatos", "h1"))
el += tabla(["Comando", "Qué muestra"], [
    ["SHOW CATALOGS / SHOW SCHEMAS / SHOW TABLES IN s / SHOW VIEWS", "Listas de objetos"],
    ["DESCRIBE TABLE t / DESCRIBE EXTENDED t", "Columnas; con EXTENDED, tipo, propietario y ubicación"],
    ["DESCRIBE DETAIL t", "Metadatos de Delta (archivos, tamaño, clustering)"],
    ["SHOW CREATE TABLE t", "La sentencia CREATE equivalente"],
    ["SHOW TBLPROPERTIES t", "Propiedades de la tabla"],
    ["catalogo.information_schema.tables, .columns, .views", "Metadatos con SQL estándar"],
], anchos=[3.2, 2.8])
el.append(P("También puedes explorar todo desde <b>Catalog Explorer</b>: columnas, datos de muestra, historial, "
            "linaje y permisos" + L("Catalog Explorer", DBX + "catalog-explorer/") + "."))

el.append(SALTO())
el.append(P("8. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Nombres de tres niveles · tablas gestionadas por defecto · comentarios en tablas y columnas · "
                       "vistas para exponer subconjuntos · consultas con parámetros."))
el.append(caja("mal", "DROP + CREATE para recrear tablas · vistas temporales globales en serverless · SQL armado "
                      "con f-strings a partir de entradas de usuarios."))
el += lista([
    "SCHEMA = DATABASE; DROP SCHEMA ... CASCADE borra su contenido.",
    "Gestionada: DROP borra datos (UNDROP 7 días). Externa: DROP deja los archivos.",
    "Vista: sin datos, siempre fresca. Materializada: datos guardados y refrescados.",
    "Temporal: sesión. Temporal global: global_temp, cluster clásico.",
    "SQL y DataFrames generan el mismo plan.",
])

el.append(PageBreak())
el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Catálogo", "Catalog", "Primer nivel del espacio de nombres"],
    ["Esquema / base de datos", "Schema / database", "Segundo nivel: agrupa tablas, vistas, volúmenes..."],
    ["Tabla gestionada", "Managed table", "Unity Catalog administra sus archivos"],
    ["Tabla externa", "External table", "Datos en una ruta que gestionas tú"],
    ["Vista", "View", "Consulta guardada con nombre"],
    ["Vista materializada", "Materialized view", "Resultado guardado y refrescado"],
    ["Columna generada", "Generated column", "Calculada a partir de otras columnas"],
    ["Columna identidad", "Identity column", "Valores únicos crecientes"],
    ["Marcador de parámetro", "Parameter marker", ":nombre en una consulta"],
    ["Esquema de información", "Information schema", "Vistas SQL estándar sobre metadatos"],
], anchos=[2.0, 1.8, 2.2])
el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>What is Unity Catalog?</i> " + LK("docs.databricks.com", DBX + "data-governance/unity-catalog/"),
    "Databricks. <i>Managed tables</i> y <i>External tables</i>. " + LK("docs.databricks.com", DBX + "tables/managed"),
    "Databricks. <i>What is a view?</i> " + LK("docs.databricks.com", DBX + "views/"),
    "Databricks. <i>Parameter markers</i>. " + LK("docs.databricks.com",
                                                    DBX + "sql/language-manual/sql-ref-parameter-marker"),
    "Apache Spark. <i>Spark SQL, DataFrames and Datasets Guide</i>. " +
    LK("spark.apache.org", "https://spark.apache.org/docs/latest/sql-programming-guide.html"),
])

construir(DESTINO, el, "Bloque 4 - Bases de datos, tablas y vistas", "Bloque 4 · Bases de datos, tablas y vistas")
