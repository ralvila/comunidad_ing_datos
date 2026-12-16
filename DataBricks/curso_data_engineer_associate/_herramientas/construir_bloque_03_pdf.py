"""Construye la guía teórica en PDF del Bloque 3 (Delta Lake)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from comun import DBX
from figuras_bloque_03 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_03_delta_lake" / "B03_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 3<br/>Delta Lake a fondo", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B03_teoria_delta_lake</b>. Delta Lake aparece en casi todas las secciones del "
            "examen: es el formato de todas las tablas bronce, plata y oro, y la base de la ingesta incremental, de "
            "los pipelines declarativos y de la optimización (objetivo 6.4: liquid clustering y optimización "
            "predictiva)."))

el.append(P("1. El registro de transacciones", "h1"))
el.append(P("Una tabla Delta es una carpeta con archivos <b>Parquet</b> y un subdirectorio <b>_delta_log</b> con un "
            "JSON por cada <i>commit</i> y checkpoints periódicos en Parquet" + L("What is Delta Lake?", DBX + "delta/") +
            ". Cada <i>commit</i> enumera los archivos que se añaden (<i>add</i>) y los que se retiran "
            "(<i>remove</i>); la versión actual es la suma de todos los <i>commits</i>" +
            L("Delta transaction log protocol", "https://github.com/delta-io/delta/blob/master/PROTOCOL.md") + "."))
el.append(figura(fig["log"], "Figura 1. Versiones, acciones del log y archivos Parquet inmutables.", 16))
el += tabla(["Propiedad", "Cómo se logra"], [
    ["Atomicidad", "El commit se escribe entero o no se escribe; nunca se leen escrituras a medias"],
    ["Aislamiento", "Concurrencia optimista: si dos escritores chocan, uno reintenta o falla"],
    ["Time travel", "Las versiones anteriores siguen descritas en el log"],
    ["Data skipping", "Estadísticas mín./máx. por archivo (primeras 32 columnas)"],
], anchos=[1.5, 4.5])
el.append(caja("examen", "Los archivos Parquet son <b>inmutables</b>: UPDATE y DELETE escriben archivos nuevos y "
                         "marcan los viejos como <i>remove</i>. El espacio no se libera hasta ejecutar VACUUM."))

el.append(SALTO())
el.append(P("2. Crear y consultar tablas", "h1"))
el += tabla(["Forma", "Ejemplo"], [
    ["CTAS", "CREATE OR REPLACE TABLE t AS SELECT * FROM origen"],
    ["Definición explícita", "CREATE TABLE t (id BIGINT NOT NULL, nombre STRING) COMMENT '...'"],
    ["PySpark", "df.write.mode(\"append\").saveAsTable(\"t\")"],
    ["Por ruta", "df.write.format(\"delta\").save(\"/Volumes/.../t\"); SELECT * FROM delta.`/Volumes/.../t`"],
], anchos=[1.6, 4.4])
el += lista([
    "Delta es el formato por defecto en Databricks: no hace falta escribir USING DELTA.",
    "CREATE OR REPLACE TABLE conserva el historial y los permisos; DROP + CREATE los pierde" +
    L("CREATE TABLE", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-table-using") + ".",
    "DESCRIBE DETAIL: formato, ubicación, numFiles, sizeInBytes, columnas de partición y de clustering.",
    "DESCRIBE EXTENDED: esquema, tipo (MANAGED o EXTERNAL), propietario y propiedades.",
])

el.append(SALTO())
el.append(P("3. Modificar datos y MERGE", "h1"))
el += tabla(["Sentencia", "Efecto"], [
    ["INSERT INTO / mode(\"append\")", "Añade filas"],
    ["INSERT OVERWRITE / mode(\"overwrite\")", "Reemplaza todo; con replaceWhere solo las filas de una condición"],
    ["UPDATE ... SET ... WHERE", "Modifica filas"],
    ["DELETE FROM ... WHERE", "Borra filas"],
    ["MERGE INTO ... USING ... ON", "Actualiza, inserta y borra en una transacción (upsert)"],
], anchos=[2.4, 3.6])
el.append(figura(fig["merge"], "Figura 2. Cláusulas de MERGE.", 15))
el.append(codigo('''
MERGE INTO pedidos AS t
USING cambios AS s
ON t.id_pedido = s.id_pedido
WHEN MATCHED AND s.estado = 'eliminado' THEN DELETE
WHEN MATCHED THEN UPDATE SET t.estado = s.estado
WHEN NOT MATCHED THEN INSERT *
WHEN NOT MATCHED BY SOURCE THEN DELETE;      -- opcional
'''))
el.append(P("Las cláusulas se evalúan en orden. Si varias filas del origen coinciden con la misma fila del destino, "
            "MERGE falla: deduplica antes el origen (por ejemplo, con row_number() por clave)" +
            L("Upsert with merge", DBX + "delta/merge") + "."))

el.append(SALTO())
el.append(P("4. Historial, time travel y RESTORE", "h1"))
el.append(codigo('''
DESCRIBE HISTORY pedidos;                                   -- versión, operación, usuario, métricas
SELECT * FROM pedidos VERSION AS OF 3;
SELECT * FROM pedidos TIMESTAMP AS OF '2026-12-01 10:00:00';
SELECT * FROM pedidos@v3;
spark.read.option("versionAsOf", 3).table("pedidos")        # PySpark
RESTORE TABLE pedidos TO VERSION AS OF 3;                   -- crea una versión NUEVA
'''))
el.append(caja("alerta", "En serverless pueden aparecer versiones de OPTIMIZE automático u optimización predictiva. "
                         "No supongas números de versión fijos: búscalos en DESCRIBE HISTORY" +
               L("Table history", DBX + "delta/history") + "."))

el.append(SALTO())
el.append(P("5. Esquema y restricciones", "h1"))
el += tabla(["Mecanismo", "Comportamiento"], [
    ["Schema enforcement", "Rechaza escrituras con columnas nuevas o tipos incompatibles"],
    ["mergeSchema = true", "Añade las columnas nuevas; las filas antiguas quedan en NULL"],
    ["overwriteSchema = true", "Con overwrite, reemplaza el esquema (cambiar tipos, quitar columnas)"],
    ["ALTER TABLE ADD COLUMNS", "Añade columnas explícitamente"],
    ["MERGE WITH SCHEMA EVOLUTION", "Evolución del esquema dentro de un MERGE"],
    ["NOT NULL / CHECK", "Toda escritura que los viole falla entera; al añadirlos se validan los datos existentes"],
    ["PRIMARY KEY / FOREIGN KEY", "Informativas en Unity Catalog: no se hacen cumplir"],
], anchos=[2.0, 4.0])
el.append(P("Fuentes: Schema enforcement" + L("Schema enforcement", DBX + "tables/schema-enforcement") +
            ", Update table schema" + L("Update schema", DBX + "delta/update-schema") + " y Constraints" +
            L("Constraints", DBX + "tables/constraints") + "."))

el.append(SALTO())
el.append(P("6. Distribución de archivos", "h1"))
el.append(figura(fig["clustering"], "Figura 3. OPTIMIZE compacta y el clustering agrupa los datos.", 16))
el += tabla(["Técnica", "Sintaxis", "Comentario"], [
    ["OPTIMIZE", "OPTIMIZE t", "Compacta archivos pequeños (objetivo ~1 GB); idempotente"],
    ["Z-order", "OPTIMIZE t ZORDER BY (col)", "Técnica anterior; no incremental"],
    ["Liquid clustering", "CREATE TABLE t CLUSTER BY (col) / ALTER TABLE t CLUSTER BY (col)",
     "Recomendado; incremental; columnas modificables sin reescribir"],
    ["Liquid automático", "CLUSTER BY AUTO", "Databricks elige las columnas según las consultas"],
    ["Particionado", "PARTITIONED BY (col)", "Solo tablas muy grandes y baja cardinalidad; no se combina con liquid"],
], anchos=[1.4, 2.6, 2.6])
el.append(P("Fuentes: Optimize" + L("Optimize", DBX + "delta/optimize") + " y Liquid clustering" +
            L("Liquid clustering", DBX + "delta/clustering") + "."))
el.append(caja("mal", "Particionar por una columna de alta cardinalidad (id_cliente) crea miles de carpetas con "
                      "archivos minúsculos. Usa liquid clustering."))

el.append(SALTO())
el.append(P("7. VACUUM, deletion vectors y optimización predictiva", "h1"))
el += lista([
    "<b>VACUUM t</b> borra archivos que ya no pertenecen a ninguna versión dentro de la retención (7 días por "
    "defecto). Después no hay time travel a esas versiones. VACUUM t DRY RUN lista sin borrar" +
    L("Vacuum", DBX + "delta/vacuum") + ".",
    "RETAIN 0 HOURS está bloqueado por la comprobación spark.databricks.delta.retentionDurationCheck.enabled.",
    "El log se limpia aparte (delta.logRetentionDuration, 30 días por defecto).",
    "<b>Deletion vectors</b>: DELETE, UPDATE y MERGE marcan filas borradas sin reescribir archivos completos.",
    "<b>Optimización predictiva</b>: en tablas gestionadas de Unity Catalog, Databricks decide cuándo ejecutar "
    "OPTIMIZE, VACUUM y ANALYZE" + L("Predictive optimization", DBX + "optimizations/predictive-optimization") + ".",
])

el.append(P("8. CLONE", "h1"))
el.append(figura(fig["clones"], "Figura 4. DEEP CLONE copia los archivos; SHALLOW CLONE apunta a los del original.",
                 15))
el += tabla(["", "DEEP CLONE", "SHALLOW CLONE"], [
    ["Copia datos", "Sí", "No (solo metadatos)"],
    ["Costo", "Alto", "Muy bajo"],
    ["Independencia", "Total", "Depende de los archivos del original"],
    ["Uso", "Backups, migraciones", "Pruebas y experimentos"],
], anchos=[1.6, 2.2, 2.2])
el.append(P("Ambos son incrementales y copian esquema y propiedades; los cambios en el clon no afectan al original" +
            L("Clone", DBX + "delta/clone") + "."))

el.append(SALTO())
el.append(P("9. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Tablas gestionadas con optimización predictiva · liquid clustering en tablas nuevas · MERGE "
                       "con origen deduplicado · restricciones CHECK en plata y oro · CREATE OR REPLACE TABLE."))
el.append(caja("mal", "Particionar por alta cardinalidad · VACUUM RETAIN 0 HOURS · versiones fijas en el código · "
                      "overwriteSchema para tapar errores."))
el += lista([
    "Delta = Parquet + _delta_log (JSON + checkpoints).",
    "DESCRIBE HISTORY, DETAIL y EXTENDED: versiones, archivos y tipo de tabla.",
    "RESTORE crea una versión nueva; VACUUM (7 días) limita el time travel.",
    "mergeSchema añade columnas; overwriteSchema reemplaza; enforcement rechaza.",
    "OPTIMIZE compacta; ZORDER (antiguo); liquid clustering (CLUSTER BY, AUTO).",
])

el.append(PageBreak())
el.append(P("10. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Registro de transacciones", "Transaction log", "_delta_log: commits JSON y checkpoints"],
    ["Viaje en el tiempo", "Time travel", "Leer versiones anteriores"],
    ["Fusión / inserción-actualización", "Merge / upsert", "Actualizar o insertar según una clave"],
    ["Esquema obligatorio", "Schema enforcement", "Rechazo de escrituras que no encajan"],
    ["Evolución del esquema", "Schema evolution", "Cambios controlados del esquema"],
    ["Restricción", "Constraint", "Regla que toda fila debe cumplir"],
    ["Omisión de datos", "Data skipping", "Saltar archivos gracias a estadísticas"],
    ["Agrupación líquida", "Liquid clustering", "Agrupación incremental por columnas"],
    ["Vectores de borrado", "Deletion vectors", "Marcar filas borradas sin reescribir"],
    ["Clon profundo / superficial", "Deep / shallow clone", "Copia con o sin datos"],
], anchos=[2.0, 1.8, 2.2])
el.append(P("11. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>What is Delta Lake?</i> " + LK("docs.databricks.com", DBX + "delta/"),
    "Databricks. <i>Upsert into a Delta Lake table using merge</i>. " + LK("docs.databricks.com", DBX + "delta/merge"),
    "Databricks. <i>Use liquid clustering for tables</i>. " + LK("docs.databricks.com", DBX + "delta/clustering"),
    "Databricks. <i>Predictive optimization</i>. " + LK("docs.databricks.com",
                                                        DBX + "optimizations/predictive-optimization"),
    "Delta Lake. <i>Documentation</i>. " + LK("docs.delta.io", "https://docs.delta.io/"),
    "Armbrust, M. et al. (2020). <i>Delta Lake: High-Performance ACID Table Storage over Cloud Object Stores</i>. "
    "VLDB. " + LK("vldb.org", "https://www.vldb.org/pvldb/vol13/p3411-armbrust.pdf"),
])

construir(DESTINO, el, "Bloque 3 - Delta Lake a fondo", "Bloque 3 · Delta Lake a fondo")
