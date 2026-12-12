"""Construye la guía teórica en PDF del Bloque 11 (Spark SQL)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_11 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_11_spark_sql" / "B11_guia_teorica.pdf"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."
DOCS = "https://spark.apache.org/docs/latest/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 11<br/>Spark SQL", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B11_teoria_spark_sql</b>. Spark SQL permite consultar DataFrames, archivos y "
            "tablas con SQL estándar. spark.sql() devuelve un DataFrame" + L("SparkSession.sql", API + "SparkSession.sql.html") +
            " y comparte el optimizador Catalyst con la API: mismo plan, mismo rendimiento."))

el.append(P("1. Vistas temporales y globales", "h1"))
el.append(figura(fig["alcance"], "Figura 1. Alcance de vistas temporales, globales y objetos del catálogo.", 15))
el += tabla(["Método", "Si existe", "Alcance"], [
    ["createTempView", "Error", "Sesión"],
    ["createOrReplaceTempView", "Reemplaza", "Sesión"],
    ["createGlobalTempView", "Error", "Aplicación (global_temp)"],
    ["createOrReplaceGlobalTempView", "Reemplaza", "Aplicación (global_temp)"],
], anchos=[2.6, 1.4, 2.0])
el.append(caja("examen", "Una vista temporal guarda la consulta, no los datos: se recalcula en cada uso. Las vistas "
                         "globales se consultan con el prefijo global_temp" +
               L("Global temporary view", DOCS + "sql-getting-started.html#global-temporary-view") + "."))
el.append(caja("alerta", "Databricks serverless y los clústeres con Unity Catalog en modo compartido no admiten vistas "
                         "temporales globales."))

el.append(SALTO())
el.append(P("2. SQL sobre archivos, CTE y conjuntos", "h1"))
el.append(codigo('''
SELECT canal, COUNT(*) FROM parquet.`/Volumes/.../ventas.parquet` GROUP BY canal

WITH gasto AS (SELECT id_cliente, SUM(monto) AS total FROM ventas GROUP BY id_cliente)
SELECT * FROM gasto WHERE total > (SELECT AVG(total) FROM gasto)

SELECT pais FROM clientes UNION     SELECT pais FROM tiendas   -- sin duplicados
SELECT pais FROM clientes UNION ALL SELECT pais FROM tiendas   -- con duplicados
'''))
el.append(P("Con csv.`ruta` no se pueden pasar opciones (sin cabecera, columnas _c0...)" +
            L("Run SQL on files", DOCS + "sql-data-sources-load-save-functions.html#run-sql-on-files-directly") +
            ". Las CTE organizan consultas largas" + L("CTE", DOCS + "sql-ref-syntax-qry-select-cte.html") + "."))
el.append(caja("examen", "En SQL, UNION elimina duplicados. En la API de DataFrames, union() los conserva (UNION ALL)."))

el.append(SALTO())
el.append(P("3. Consultas parametrizadas", "h1"))
el.append(codigo('''
spark.sql("SELECT * FROM clientes WHERE pais = :pais AND edad >= :edad",
          args={"pais": "Chile", "edad": 40})
spark.sql("SELECT * FROM ventas WHERE cantidad > ?", args=[3])
spark.sql("SELECT COUNT(*) FROM IDENTIFIER(:t)", args={"t": "tiendas"})
'''))
el.append(caja("mal", "f\"... WHERE canal = '{canal}'\" con datos del usuario: inyección SQL."))

el.append(SALTO())
el.append(P("4. Tablas administradas y externas", "h1"))
el.append(figura(fig["tablas"], "Figura 2. Qué borra DROP TABLE en cada tipo de tabla.", 14))
el.append(codigo('''
CREATE TABLE esquema.resumen AS SELECT canal, COUNT(*) AS n FROM ventas GROUP BY canal
INSERT INTO esquema.resumen VALUES ('telefono', 0)
CREATE TABLE esquema.ext USING parquet LOCATION 's3://bucket/ruta'
CREATE OR REPLACE VIEW esquema.v AS SELECT * FROM esquema.resumen WHERE n > 1000
DESCRIBE EXTENDED esquema.resumen
'''))
el.append(P("Una vista permanente no puede depender de vistas temporales" +
            L("CREATE TABLE", DOCS + "sql-ref-syntax-ddl-create-table.html") +
            ". En Databricks, las tablas administradas son Delta en Unity Catalog; las externas requieren una "
            "external location."))

el.append(SALTO())
el.append(P("5. El catálogo", "h1"))
el += tabla(["spark.catalog", "SQL equivalente"], [
    ["currentCatalog() / currentDatabase()", "SELECT current_catalog(), current_database()"],
    ["listDatabases()", "SHOW DATABASES"],
    ["listTables(\"esquema\")", "SHOW TABLES IN esquema"],
    ["listColumns(\"tabla\")", "SHOW COLUMNS IN tabla / DESCRIBE tabla"],
    ["tableExists(\"tabla\")", "SHOW TABLES LIKE ..."],
    ["dropTempView(\"v\")", "DROP VIEW v"],
], anchos=[2.8, 3.2])
el.append(P("Ver Catalog" + L("Catalog", API + "Catalog.html") +
            ". EXPLAIN, EXPLAIN EXTENDED y EXPLAIN FORMATTED muestran el plan de una consulta SQL."))

el.append(SALTO())
el.append(P("6. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "createOrReplaceTempView en notebooks; consultas parametrizadas; CTE para SQL largo."))
el.append(caja("bien", "Nombres completos catalogo.esquema.tabla en jobs; limpiar objetos de prueba."))
el.append(caja("mal", "Creer que una vista temporal guarda los datos."))
el.append(caja("mal", "Confundir UNION de SQL con union() de la API."))
el.append(P("Resumen", "h2"))
el += lista([
    "spark.sql() → DataFrame; SQL y API tienen el mismo plan.",
    "Temp view: sesión. Global temp view: aplicación, prefijo global_temp.",
    "SQL sobre archivos: parquet.`ruta`; CSV sin opciones.",
    "Parámetros con :nombre y args; IDENTIFIER para nombres de tabla.",
    "DROP de tabla administrada borra datos; de externa, solo metadatos.",
])

el.append(PageBreak())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Vista temporal", "Temporary view", "Nombre para un DataFrame en la sesión"],
    ["Vista global", "Global temporary view", "Vista compartida por la aplicación"],
    ["Tabla administrada", "Managed table", "El catálogo gestiona metadatos y datos"],
    ["Tabla externa", "External table", "Los datos viven en una ubicación propia"],
    ["Expresión de tabla común", "CTE", "Subconsulta con nombre (WITH)"],
    ["Consulta parametrizada", "Parameterized query", "Valores pasados aparte del texto SQL"],
    ["Catálogo", "Catalog / metastore", "Registro de esquemas, tablas y vistas"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Spark SQL Guide</i>. <link href='" + DOCS + "sql-programming-guide.html' color='#257de0'>spark.apache.org/docs/latest/sql-programming-guide.html</link>",
    "Apache Spark. <i>SQL Reference</i>. <link href='" + DOCS + "sql-ref.html' color='#257de0'>spark.apache.org/docs/latest/sql-ref.html</link>",
    "Databricks. <i>Parameter markers</i>. <link href='https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-parameter-marker' color='#257de0'>docs.databricks.com</link>",
    "Databricks. <i>Managed and external tables</i>. <link href='https://docs.databricks.com/aws/en/tables/' color='#257de0'>docs.databricks.com/aws/en/tables</link>",
    "Chambers, B. y Zaharia, M. (2018). <i>Spark: The Definitive Guide</i>. O'Reilly. Capítulo 10.",
])

construir(DESTINO, el, "Bloque 11 - Spark SQL", "Bloque 11 · Spark SQL")
