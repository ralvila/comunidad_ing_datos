"""Catálogo de bloques del curso: carpeta, archivos, temas y secciones del examen. Lo usan los constructores y
construir_readmes.py (README general y README de cada bloque)."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

# Secciones de la guía oficial (9 de octubre de 2026)
SECCIONES = {
    1: ("Developing Code for Data Processing using Python and SQL", 23),
    2: ("Data Ingestion & Acquisition", 12),
    3: ("Data Manipulation", 12),
    4: ("Monitoring and Alerting", 10),
    5: ("Cost & Performance Optimization", 15),
    6: ("Ensuring Data Security and Compliance", 8),
    7: ("Data Governance", 5),
    8: ("Debugging and Deploying", 10),
    9: ("Data Modeling", 5),
}


def seccion(n):
    nombre, peso = SECCIONES[n]
    return f"*{nombre}* ({peso} %)"


# n: (carpeta, sufijo del notebook de teoría, título, descripción corta, objetivo, temas, objetivos del examen)
BLOQUES = {
    1: ("bloque_01_ingesta_bronce", "ingesta_bronce", "Ingesta en bronce: multiplex, Auto Loader y formatos",
        "singleplex y multiplex, buses de mensajes, Auto Loader fiable, formatos",
        "diseñar la capa bronce de un lakehouse de producción: decidir entre singleplex y multiplex, leer de buses "
        "de mensajes, configurar Auto Loader para que la ingesta sea fiable y elegir cómo leer cada formato.",
        ["Patrones de ingesta en bronce: singleplex y multiplex.",
         "Buses de mensajes: Kafka, Kinesis, Event Hubs y Pub/Sub; esquema de la fuente Kafka.",
         "Auto Loader para producción: `schemaLocation`, *schema hints*, modos de evolución, `_rescued_data`, "
         "eventos de archivos, límites por lote.",
         "Formatos: Delta, Parquet, JSON, CSV, `binaryFile` e Iceberg.",
         "De bronce multiplex a plata: filtrar por tema y aplicar `from_json` en streaming."],
        {1: "1.4", 2: "2.1"}),
    2: ("bloque_02_streaming_estado", "streaming_estado", "Structured Streaming con estado",
        "watermarks, modos de salida, foreachBatch, joins de streams, transformWithState",
        "dominar la semántica de Structured Streaming con estado: checkpoints, watermarks, modos de salida, "
        "agregaciones por ventana, `foreachBatch`, joins stream-stream y stream-static, y estado personalizado.",
        ["Checkpoints y garantías *exactly-once*; triggers (`availableNow`, `processingTime`, `realTime`).",
         "Watermarks y ventanas (*tumbling*, *sliding*, *session*); modos `append`, `update` y `complete`.",
         "`foreachBatch` para escribir con `MERGE` o en varios destinos (idempotencia con `txnVersion`).",
         "Joins stream-static y stream-stream (con watermark y condición de tiempo).",
         "Estado personalizado con `transformWithState`."],
        {1: "1.12"}),
    3: ("bloque_03_calidad_plata", "calidad_plata", "Calidad y deduplicación en plata",
        "restricciones, cuarentena, dropDuplicatesWithinWatermark, MERGE de inserción",
        "llevar datos de bronce a plata con calidad garantizada: restricciones de Delta, cuarentena, "
        "deduplicación en streaming e inserciones idempotentes.",
        ["Restricciones `NOT NULL` y `CHECK`, y qué pasa cuando fallan en streaming.",
         "Separar registros válidos e inválidos (cuarentena) en un solo `foreachBatch`.",
         "Deduplicación: `dropDuplicates`, `dropDuplicatesWithinWatermark` e *insert-only merge*.",
         "Tipos, fechas y normalización al pasar a plata."],
        {3: "3.1, 3.4"}),
    4: ("bloque_04_cdc_scd", "cdc_scd", "CDC y dimensiones lentamente cambiantes con MERGE",
        "feed CDC, último registro por clave, SCD tipo 1 y tipo 2",
        "procesar un feed de captura de cambios (CDC) con `MERGE`: quedarse con el último cambio por clave, aplicar "
        "inserciones, actualizaciones y borrados, y mantener historia con SCD tipo 2.",
        ["Qué es CDC y cómo llega un feed (operación, secuencia, antes y después).",
         "Último registro por clave con `row_number()` o `max_by`.",
         "`MERGE` con `WHEN MATCHED ... DELETE`, `UPDATE` e `INSERT` en `foreachBatch`.",
         "SCD tipo 1 y tipo 2 a mano: el truco de la clave de *merge* nula.",
         "Por qué existen las APIs AUTO CDC (Bloque 10)."],
        {1: "1.7", 2: "2.2", 3: "3.1"}),
    5: ("bloque_05_cdf_borrados", "cdf_borrados", "Change Data Feed, propagación de borrados y purga",
        "CDF, table_changes, borrados en cascada, VACUUM, REORG",
        "usar el Change Data Feed de Delta para propagar cambios de fila (incluidos borrados) entre capas, y "
        "diseñar la purga de datos para cumplir reglas de retención y derecho al olvido.",
        ["Activar CDF y leerlo: `table_changes`, `readChangeFeed`, `_change_type`, `_commit_version`.",
         "Propagar actualizaciones y borrados de plata a oro.",
         "Solicitudes de borrado (derecho al olvido) en cascada.",
         "Purga física: *deletion vectors*, `REORG TABLE ... APPLY (PURGE)`, `VACUUM` y retención del log."],
        {5: "5.4", 6: "6.5"}),
    6: ("bloque_06_ventanas_joins", "ventanas_joins", "Ventanas, joins y agregaciones avanzadas",
        "funciones de ventana, marcos, tipos de join, agregaciones avanzadas",
        "resolver problemas de manipulación de datos de nivel profesional con funciones de ventana, todos los "
        "tipos de join y agregaciones avanzadas, en Spark SQL y en PySpark.",
        ["Funciones de ventana: ranking, `lag`/`lead`, acumulados; marcos `ROWS` y `RANGE`.",
         "Joins: inner, outer, semi, anti, cross, *as-of* con ventanas; null-safe `<=>`.",
         "Agregaciones: `GROUPING SETS`, `ROLLUP`, `CUBE`, `PIVOT`, `max_by`, `percentile`, `QUALIFY`."],
        {3: "3.1"}),
    7: ("bloque_07_variant_ia", "variant_ia", "VARIANT y funciones de IA",
        "parse_json, variant_get, sintaxis :, ai_query y funciones de IA",
        "modelar y consultar datos semiestructurados con el tipo VARIANT y enriquecer pipelines con funciones "
        "de IA como `ai_query`.",
        ["El tipo `VARIANT`: `parse_json`, `try_parse_json`, `variant_get`, `try_variant_get`, sintaxis `:`.",
         "VARIANT frente a STRING JSON y a STRUCT: rendimiento, evolución, *shredding*.",
         "`schema_of_variant`, `variant_explode` y conversión a columnas.",
         "Funciones de IA: `ai_query`, `ai_classify`, `ai_extract`, `ai_mask` en lotes y pipelines."],
        {3: "3.2, 3.3"}),
    8: ("bloque_08_udf", "udf", "UDF: Python, Pandas y Unity Catalog",
        "UDF de Python, Pandas UDF, applyInPandas, funciones de Unity Catalog",
        "escribir UDF solo cuando hacen falta y en su forma más eficiente: UDF de Python, Pandas UDF (vectorizadas), "
        "`applyInPandas` por grupos y funciones SQL y Python registradas en Unity Catalog.",
        ["Por qué las UDF de Python son lentas y cuándo evitarlas.",
         "UDF de Python con Arrow, Pandas UDF (Series → Series, iterador, agregación).",
         "`applyInPandas` y `mapInPandas`.",
         "Funciones en Unity Catalog: `CREATE FUNCTION ... RETURN` (SQL) y `LANGUAGE PYTHON`, permisos `EXECUTE`."],
        {1: "1.3"}),
    9: ("bloque_09_pipelines_declarativos", "pipelines_declarativos",
        "Lakeflow Spark Declarative Pipelines para producción",
        "streaming tables o vistas materializadas, Auto Loader, flujos, refresco incremental",
        "diseñar pipelines declarativos de producción: elegir entre streaming tables y vistas materializadas, "
        "combinar Auto Loader, flujos y vistas, y decidir cuándo usar pipelines o Structured Streaming.",
        ["Streaming tables, vistas materializadas y vistas temporales: latencia, costo y refresco.",
         "Refresco incremental de vistas materializadas (Enzyme) y *full refresh*.",
         "Auto Loader dentro de un pipeline; `append_flow` y varios orígenes hacia una tabla.",
         "Pipelines declarativos frente a Structured Streaming; modos *triggered* y *continuous*.",
         "Parámetros, entornos de desarrollo y producción, `pyspark.pipelines`."],
        {1: "1.4, 1.6, 1.8"}),
    10: ("bloque_10_auto_cdc", "auto_cdc", "AUTO CDC: SCD tipo 1 y 2 declarativo",
         "create_auto_cdc_flow, AUTO CDC INTO, snapshots, secuencias desordenadas",
         "implementar CDC con las APIs AUTO CDC de los pipelines declarativos: SCD tipo 1 y 2, borrados, "
         "eventos desordenados y CDC a partir de *snapshots*.",
         ["`AUTO CDC INTO` (SQL) y `dp.create_auto_cdc_flow` (Python).",
          "`KEYS`, `SEQUENCE BY`, `APPLY AS DELETE WHEN`, `COLUMNS * EXCEPT`, `STORED AS SCD TYPE 2`.",
          "`TRACK HISTORY ON`, columnas `__START_AT` y `__END_AT`.",
          "`create_auto_cdc_from_snapshot_flow` y destinos Delta o Iceberg."],
         {1: "1.7", 2: "2.2"}),
    11: ("bloque_11_expectations_event_log", "expectations_event_log", "Expectations, cuarentena y event log",
         "expect, expect_or_drop, expect_or_fail, cuarentena, event log",
         "garantizar la calidad dentro de los pipelines declarativos con *expectations* y medirla con el "
         "*event log* del pipeline.",
         ["`EXPECT`, `ON VIOLATION DROP ROW`, `ON VIOLATION FAIL UPDATE`; `expect_all*` en Python.",
          "Patrón de cuarentena con reglas reutilizables.",
          "El *event log*: `event_log()`, `flow_progress`, `data_quality`, linaje y errores.",
          "Seguimiento de la salud del pipeline y de la calidad de datos."],
         {3: "3.4", 4: "4.3"}),
    12: ("bloque_12_connect_federation", "connect_federation", "Lakeflow Connect y Lakehouse Federation",
         "CDC de SQL Server, MySQL y PostgreSQL; conexiones y catálogos foráneos",
         "traer datos de bases relacionales con los conectores CDC de Lakeflow Connect y consultarlos sin "
         "copiarlos con Lakehouse Federation, con los permisos correctos de Unity Catalog.",
         ["Conectores gestionados: *ingestion gateway*, *ingestion pipeline*, *staging*, requisitos de CDC.",
          "SQL Server (change tracking/CDC), MySQL (binlog), PostgreSQL (replicación lógica).",
          "Lakehouse Federation: `CREATE CONNECTION`, `CREATE FOREIGN CATALOG`, *pushdown*.",
          "Permisos: `CREATE CONNECTION`, `USE CONNECTION`, credenciales en secretos."],
         {2: "2.3, 2.5"}),
    13: ("bloque_13_sharing_clean_rooms", "sharing_clean_rooms", "OpenSharing (Delta Sharing) y Clean Rooms",
         "Databricks-to-Databricks, Databricks-to-Open, shares, recipients, clean rooms",
         "compartir datos de forma segura entre organizaciones con OpenSharing (antes Delta Sharing) y "
         "colaborar sin exponer datos crudos con Clean Rooms.",
         ["Proveedor, *share*, *recipient*; D2D frente a Databricks-to-Open.",
          "`CREATE SHARE`, `ALTER SHARE ADD TABLE`, historial y CDF compartidos, particiones.",
          "Lado del receptor: catálogo desde un *share*, cliente abierto, tokens y OIDC.",
          "Clean Rooms: colaboradores, notebooks aprobados, salidas."],
         {2: "2.4"}),
    14: ("bloque_14_jobs_avanzado", "jobs_avanzado", "Lakeflow Jobs para producción",
         "UI, API y CLI; If/Else, For Each; cómputo, reintentos; reparación",
         "automatizar ETL con Lakeflow Jobs desde la UI, la API REST y la CLI, con control de flujo, el cómputo "
         "adecuado, reintentos, notificaciones y reparación de ejecuciones fallidas.",
         ["Definir jobs por UI, JSON de la API 2.2 y CLI.",
          "Tareas condicionales If/Else, For Each, `Run if`, valores de tareas.",
          "Cómputo: serverless (estándar o rendimiento), clusters de jobs, tareas de alta memoria, entornos.",
          "Reintentos, *timeouts*, notificaciones, *repair run* y *parameter overrides*."],
         {1: "1.5, 1.9, 1.10", 8: "8.2"}),
    15: ("bloque_15_monitoreo_alertas", "monitoreo_alertas", "Monitoreo de jobs y pipelines y alertas",
         "Jobs UI y API, REST, CLI y SDK, alertas SQL, notificaciones",
         "vigilar jobs y pipelines con la interfaz, la API REST, la CLI y el SDK de Python, y avisar a tiempo con "
         "alertas de Databricks SQL y notificaciones.",
         ["Jobs UI: ejecuciones, matriz, duración, *streaming backlog*.",
          "Jobs API (`runs/list`, `runs/get`, `runs/get-output`) y Pipelines API; CLI y SDK.",
          "Alertas de Databricks SQL: métricas, calidad, costo, salud del warehouse, seguridad.",
          "Notificaciones de jobs y *health rules*."],
         {4: "4.2, 4.4, 4.5"}),
    16: ("bloque_16_tablas_sistema", "tablas_sistema", "Tablas del sistema para costo, auditoría y carga",
         "system.billing, system.access, system.compute, system.lakeflow",
         "responder preguntas de costo, auditoría y carga de trabajo con las tablas del sistema.",
         ["Esquemas: `billing`, `access`, `compute`, `lakeflow`, `query`, `storage`.",
          "Costo por job, por usuario y por etiqueta (`usage` × `list_prices`).",
          "Auditoría con `system.access.audit` y linaje.",
          "Permisos para leer tablas del sistema."],
         {4: "4.1", 8: "8.1"}),
    17: ("bloque_17_optimizacion_tablas", "optimizacion_tablas", "Optimización I: diseño y mantenimiento de tablas",
         "tablas gestionadas, optimización predictiva, liquid clustering, deletion vectors, log de Delta",
         "reducir el mantenimiento y el costo con tablas gestionadas, optimización predictiva y liquid clustering, "
         "y elegir la distribución física adecuada para cada patrón de acceso.",
         ["El registro de transacciones: commits, checkpoints, estadísticas.",
          "Particiones, ZORDER y liquid clustering (`CLUSTER BY`, `AUTO`, `FULL`).",
          "Deletion vectors, *auto optimize*, compactación, tamaño de archivo.",
          "Tablas gestionadas y optimización predictiva; Delta e Iceberg."],
         {5: "5.1, 5.2, 5.6", 9: "9.1"}),
    18: ("bloque_18_optimizacion_consultas", "optimizacion_consultas",
         "Optimización II: Query Profile, Spark UI y caché",
         "data skipping, joins, shuffle, spill, skew, caché de disco, diagnóstico",
         "encontrar y resolver cuellos de botella con Query Profile, Spark UI, logs y tablas del sistema, y "
         "aprovechar la caché de disco.",
         ["Leer un plan: `EXPLAIN`, Query Profile, métricas de *pruning*.",
          "Joins (broadcast, sort-merge, shuffle hash), AQE, *skew* y *spill*.",
          "Caché de disco (Delta cache) frente a la caché de Spark.",
          "Diagnóstico: Spark UI, logs del cluster, tablas del sistema."],
         {5: "5.3, 5.5", 8: "8.1"}),
    19: ("bloque_19_pruebas", "pruebas", "Pruebas de pipelines de datos",
         "assertDataFrameEqual, assertSchemaEqual, transform, pruebas unitarias e integración",
         "probar el código de datos: organizar las transformaciones para que sean testeables y escribir pruebas "
         "unitarias y de integración.",
         ["Transformaciones como funciones puras y `DataFrame.transform`.",
          "`assertDataFrameEqual` y `assertSchemaEqual` (`pyspark.testing`).",
          "pytest en Databricks, pruebas de integración y depuración en notebooks."],
         {1: "1.11"}),
    20: ("bloque_20_proyectos_python", "proyectos_python", "Proyectos Python y dependencias",
         "estructura de proyectos, imports relativos, wheels en volúmenes, conflictos de librerías",
         "estructurar proyectos Python escalables para bundles y resolver conflictos de dependencias.",
         ["Estructura `src/`, paquetes, `pyproject.toml`, imports relativos en Git folders.",
          "Wheels en volúmenes de Unity Catalog, `%pip`, entornos serverless y *requirements*.",
          "Conflictos de versiones y fallos de instalación: diagnóstico y solución."],
         {1: "1.1, 1.2"}),
    21: ("bloque_21_despliegue", "despliegue", "Despliegue: bundles, CLI, REST API y CI/CD",
         "Declarative Automation Bundles, targets, CLI, REST API, Git folders",
         "desplegar recursos con Declarative Automation Bundles y montar CI/CD con Git folders.",
         ["`databricks.yml`: recursos, *targets*, variables, `run_as`, modos `development` y `production`.",
          "Comandos: `bundle init`, `validate`, `deploy`, `run`, `destroy`, `deployment bind`.",
          "REST API y CLI para jobs, pipelines y Git folders.",
          "CI/CD: ramas, *pull requests*, *service principals*, GitHub Actions."],
         {8: "8.3, 8.4"}),
    22: ("bloque_22_seguridad_abac", "seguridad_abac", "Seguridad: mínimo privilegio, ABAC y herencia",
         "privilegios de Unity Catalog, governed tags, políticas ABAC, filtros de filas y máscaras",
         "aplicar el mínimo privilegio en Unity Catalog y en el workspace, y proteger datos con políticas ABAC, "
         "filtros de filas y máscaras de columnas.",
         ["Modelo de privilegios y herencia: catálogo → esquema → objeto; propiedad; `BROWSE`.",
          "ACL del workspace: jobs, clusters, warehouses, notebooks.",
          "Filtros de filas y máscaras de columnas; vistas dinámicas.",
          "*Governed tags* y políticas ABAC (`CREATE POLICY ... ROW FILTER / COLUMN MASK`)."],
         {6: "6.1, 6.2", 7: "7.2"}),
    23: ("bloque_23_privacidad_pii", "privacidad_pii", "Privacidad, PII y gobierno de metadatos",
         "hash, tokenización, supresión, generalización, detección de PII, tags y comentarios",
         "anonimizar y seudonimizar datos personales, detectarlos y enmascararlos en lotes y en streaming, y "
         "documentar los datos con etiquetas y comentarios.",
         ["Anonimización frente a seudonimización: hash con sal, tokenización, supresión, generalización.",
          "Detección de PII (reglas, `ai_mask`, clasificación de datos) en lotes y streaming.",
          "Tags y comentarios de Unity Catalog para descubrir y gobernar datos."],
         {6: "6.3, 6.4", 7: "7.1"}),
    24: ("bloque_24_modelado", "modelado", "Modelado: dimensional, vistas materializadas y metric views",
         "esquema en estrella, claves sustitutas, vistas materializadas, metric views",
         "diseñar modelos dimensionales y capas de consumo con vistas materializadas y *metric views* de Unity "
         "Catalog.",
         ["Esquema en estrella: hechos, dimensiones, granularidad, claves sustitutas (`IDENTITY`).",
          "Restricciones informativas `PRIMARY KEY` y `FOREIGN KEY`.",
          "Vistas materializadas para la capa oro.",
          "Metric views: dimensiones, medidas, `MEASURE()`."],
         {9: "9.1, 9.2"}),
    25: ("bloque_25_simulacros", None, "Simulacros y examen final", "3 simulacros de 60 preguntas", "", [], {}),
}


def carpeta(n):
    return RAIZ / BLOQUES[n][0]


def notebook_teoria(n):
    return carpeta(n) / f"B{n:02d}_teoria_{BLOQUES[n][1]}.ipynb"


def titulo(n):
    return BLOQUES[n][2]


def secciones_md(n):
    """Lista Markdown con las secciones del examen que cubre el bloque."""
    return "\n".join(f"* Sección **{s} · {SECCIONES[s][0]} ({SECCIONES[s][1]} %)**: objetivos {objs}."
                     for s, objs in BLOQUES[n][6].items())
