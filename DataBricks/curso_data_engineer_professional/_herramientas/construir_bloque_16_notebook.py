"""Construye el notebook de teoría del Bloque 16 · Tablas del sistema para costo, auditoría y carga."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B16
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 16
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Conocer los esquemas del catálogo `system` y qué pregunta responde cada uno.",
    "Calcular **costos** uniendo `billing.usage` con `billing.list_prices` correctamente.",
    "Analizar ejecuciones de jobs con `lakeflow.job_run_timeline` y `lakeflow.jobs`.",
    "Auditar accesos y cambios de permisos con `access.audit`; analizar impacto con el **linaje**.",
    "Encontrar consultas costosas con `query.history` y dar los **permisos** justos sobre las tablas del sistema.",
], [
    "Preparación del entorno",
    "El catálogo system",
    "Costo: usage × list_prices",
    "Costo por job, por producto y por etiqueta",
    "Ejecuciones de jobs",
    "Auditoría",
    "Linaje: análisis de impacto",
    "Historial de consultas",
    "Permisos sobre las tablas del sistema",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b16", PREP_B16, """
Las tablas del sistema solo existen en Databricks y muchas cuentas no dan acceso a ellas a todos los usuarios, así
que la preparación crea **copias con las mismas columnas** y un mes de datos del curso: `billing.usage`,
`billing.list_prices` (con un cambio de precio el día 16), `lakeflow.jobs` (un job renombrado y otro borrado),
`lakeflow.job_run_timeline` (con ejecuciones de más de una hora), `access.audit`, `access.table_lineage` y
`query.history`.

El diccionario `SIS` traduce cada nombre (`SIS['billing.usage']`) a su tabla. En Databricks, con permisos,
`USAR_SISTEMA_REAL = True` hace que las mismas consultas lean tu catálogo `system` real.
""")

# 2
nb.md(f"""
## 2. El catálogo system

Las tablas del sistema son tablas de **solo lectura** que Databricks llena con la actividad de **toda la cuenta**{sup(1)}:

| Esquema | Tablas principales | Responde a… |
|---|---|---|
| `billing` | `usage`, `list_prices` | ¿Cuánto gastamos, en qué y quién? |
| `lakeflow` | `jobs`, `job_tasks`, `job_run_timeline`, `job_task_run_timeline`, `pipelines`, `pipeline_update_timeline` | ¿Qué jobs y pipelines fallan o tardan? |
| `access` | `audit`, `table_lineage`, `column_lineage` | ¿Quién hizo qué? ¿De dónde viene esta tabla? |
| `compute` | `clusters`, `node_types`, `warehouses`, `warehouse_events`, `node_timeline` | ¿Qué cómputo existe y cómo se usa? |
| `query` | `history` | ¿Qué consultas son lentas o leen mucho? |
| `storage` | `predictive_optimization_operations_history` | ¿Qué mantenimiento hizo la optimización predictiva? |
| `data_quality_monitoring` | `table_results` | Resultados de anomaly detection (Bloque 15) |

* **Regionales** (la mayoría) o **globales** (`billing`). Retención: `usage` y `list_prices` indefinida; la mayoría,
  395 días.
* **No son tiempo real**: llegan con un retraso de horas.
* Se consultan como cualquier tabla (SQL warehouse o notebook) y alimentan tableros y alertas.
* `lakeflow.jobs` y `pipelines` guardan **una fila por cambio** de la definición (`change_time`, `delete_time`).
""" + refs([(1, "Monitor account activity with system tables", DBX + "admin/system-tables/")]))

# 3
nb.md(f"""
## 3. Costo: usage × list_prices

`billing.usage` trae **cantidades** (DBU) por SKU; `billing.list_prices` trae el **precio de lista** de cada SKU con su
**vigencia**. El costo es `usage_quantity × pricing.effective_list.default`, uniendo por SKU, nube y la vigencia del
precio{sup(2)}:

```sql
SELECT u.usage_date, u.billing_origin_product,
       SUM(u.usage_quantity * CAST(p.pricing.effective_list.default AS DOUBLE)) AS costo_usd
FROM system.billing.usage u
JOIN system.billing.list_prices p
  ON u.sku_name = p.sku_name AND u.cloud = p.cloud
 AND u.usage_end_time >= p.price_start_time
 AND (p.price_end_time IS NULL OR u.usage_end_time < p.price_end_time)
GROUP BY ALL;
```
""" + refs([(2, "Billable usage system table reference", DBX + "admin/system-tables/billing")]))
nb.code('''
COSTO_SQL = f"""
SELECT u.*, u.usage_quantity * CAST(p.pricing.effective_list.default AS DOUBLE) AS costo_usd
FROM {SIS['billing.usage']} u
JOIN {SIS['billing.list_prices']} p
  ON u.sku_name = p.sku_name AND u.cloud = p.cloud
 AND u.usage_end_time >= p.price_start_time
 AND (p.price_end_time IS NULL OR u.usage_end_time < p.price_end_time)
"""
costo = spark.sql(COSTO_SQL)
costo.createOrReplaceTempView("costo_b16")
print("Filas de uso:", spark.table(SIS["billing.usage"]).count(), "| filas con costo:", costo.count())
spark.sql("SELECT billing_origin_product, ROUND(SUM(usage_quantity), 1) AS dbu, ROUND(SUM(costo_usd), 2) AS usd "
          "FROM costo_b16 GROUP BY ALL ORDER BY usd DESC").show()
''')
nb.md("La trampa típica: unir **solo por SKU**. Como el precio de los jobs serverless cambió a mitad de mes, cada fila se duplica:")
nb.code('''
mal = spark.sql(f"""SELECT u.* FROM {SIS['billing.usage']} u JOIN {SIS['billing.list_prices']} p
                    ON u.sku_name = p.sku_name""")
print("Filas con el join incompleto:", mal.count(), "frente a", costo.count())
''')
casos(nb, N, "costo")

# 4
nb.md("""
## 4. Costo por job, por producto y por etiqueta

* `usage_metadata.job_id` / `job_run_id` / `warehouse_id` / `cluster_id` / `dlt_pipeline_id` dicen **qué** consumió.
* `identity_metadata.run_as` dice **quién** (en serverless).
* `custom_tags` reparte por **equipo o proyecto**; lo que no tiene etiqueta queda sin asignar.
* `billing_origin_product` (`JOBS`, `SQL`, `ALL_PURPOSE`, `DLT`, `DATA_QUALITY_MONITORING`…) y `product_features`
  (`is_serverless`…) dan el **tipo** de consumo.

Para el **nombre actual** del job, toma la última fila de `lakeflow.jobs` (en Databricks:
`QUALIFY ROW_NUMBER() OVER (PARTITION BY workspace_id, job_id ORDER BY change_time DESC) = 1`).
""")
nb.code('''
jobs_actuales = spark.sql(f"""
    SELECT * FROM (
      SELECT *, ROW_NUMBER() OVER (PARTITION BY workspace_id, job_id ORDER BY change_time DESC) AS rn
      FROM {SIS['lakeflow.jobs']}) WHERE rn = 1""").drop("rn")
jobs_actuales.createOrReplaceTempView("jobs_b16")
spark.sql("""
    SELECT j.job_id, j.name, j.delete_time IS NOT NULL AS borrado, ROUND(SUM(c.costo_usd), 2) AS usd,
           COUNT(DISTINCT c.usage_metadata.job_run_id) AS ejecuciones
    FROM costo_b16 c JOIN jobs_b16 j ON c.usage_metadata.job_id = CAST(j.job_id AS STRING)
    GROUP BY ALL ORDER BY usd DESC""").show()
''')
nb.code('''
spark.sql("""
    SELECT coalesce(custom_tags['equipo'], '(sin etiqueta)') AS equipo, ROUND(SUM(costo_usd), 2) AS usd
    FROM costo_b16 GROUP BY ALL ORDER BY usd DESC""").show()
''')

# 5
nb.md(f"""
## 5. Ejecuciones de jobs

`lakeflow.job_run_timeline` tiene **una fila por cada hora** (o fracción) que dura una ejecución: una ejecución de 2 h 40
min ocupa 3 filas, y `result_state` solo aparece en la **última**{sup(3)}. Para analizar ejecuciones, agrupa por
`run_id`.
""" + refs([(3, "Jobs system table reference", DBX + "admin/system-tables/jobs")]))
nb.code('''
ejec = spark.sql(f"""
    SELECT workspace_id, job_id, run_id, MIN(period_start_time) AS inicio, MAX(period_end_time) AS fin,
           MAX(result_state) AS resultado, COUNT(*) AS filas
    FROM {SIS['lakeflow.job_run_timeline']} GROUP BY ALL""")
ejec.createOrReplaceTempView("ejec_b16")
print("Filas de la tabla:", spark.table(SIS["lakeflow.job_run_timeline"]).count(), "| ejecuciones:", ejec.count())
spark.sql("""
    SELECT j.name, COUNT(*) AS ejecuciones, SUM(CAST(e.resultado = 'FAILED' AS INT)) AS fallidas,
           ROUND(AVG(unix_timestamp(e.fin) - unix_timestamp(e.inicio)) / 60, 1) AS min_promedio
    FROM ejec_b16 e JOIN jobs_b16 j USING (workspace_id, job_id) GROUP BY ALL ORDER BY j.name""").show()
''')

# 6
nb.md("""
## 6. Auditoría

`access.audit` registra cada acción de la cuenta: `event_time`, `user_identity.email`, `service_name`
(`unityCatalog`, `jobs`, `clusters`, `accounts`…), `action_name`, `request_params`, `response.status_code` y
`source_ip_address`. Registra **acciones**, nunca los datos leídos.
""")
nb.code('''
spark.sql(f"""
    SELECT user_identity.email AS usuario, request_params['full_name_arg'] AS tabla, source_ip_address AS ip,
           COUNT(*) AS intentos, MIN(event_time) AS primero
    FROM {SIS['access.audit']}
    WHERE service_name = 'unityCatalog' AND response.status_code = 403
    GROUP BY ALL""").show(truncate=False)
spark.sql(f"""
    SELECT event_time, user_identity.email AS quien, request_params['securable_full_name'] AS objeto,
           request_params['changes'] AS cambio
    FROM {SIS['access.audit']} WHERE action_name = 'updatePermissions'""").show(truncate=False)
''')
nb.md("""
Un becario intentó leer `rrhh.salarios` desde una IP externa los días 11 y 12, y el día 13 alguien le dio permiso.
Esta consulta, programada como **alerta SQL** (Bloque 15), avisaría al equipo de seguridad.
""")
casos(nb, N, "auditoria")

# 7
nb.md("""
## 7. Linaje: análisis de impacto

`access.table_lineage` (y `column_lineage`) guarda qué tabla (o columna) se leyó para escribir cuál, y desde qué
entidad (`JOB`, `NOTEBOOK`, `PIPELINE`, consulta…). Para saber **qué se rompe** si cambia una tabla, se recorren los
destinos aguas abajo:
""")
nb.code('''
lin = spark.table(SIS["access.table_lineage"]).select("source_table_full_name", "target_table_full_name").distinct()
pendientes, afectadas = {"main.plata.clientes"}, set()
while pendientes:
    siguientes = {r.target_table_full_name for r in
                  lin.filter(F.col("source_table_full_name").isin(list(pendientes))).collect()} - afectadas
    afectadas |= siguientes
    pendientes = siguientes
print("Si cambia main.plata.clientes se ven afectadas:", sorted(afectadas))
''')
nb.md("En Databricks también puedes hacerlo con una CTE recursiva (`WITH RECURSIVE`) o ver el grafo en Catalog Explorer.")

# 8
nb.md("""
## 8. Historial de consultas

`query.history` tiene las sentencias de SQL warehouses y serverless: `executed_by`, `statement_text`,
`execution_status`, `compute.warehouse_id`, `total_duration_ms`, `read_bytes`, `produced_rows`… Sirve para encontrar
consultas lentas o que leen demasiado (candidatas a optimizar en el Bloque 18).
""")
nb.code('''
spark.sql(f"""
    SELECT executed_by, COUNT(*) AS consultas, ROUND(SUM(read_bytes) / 1e9, 1) AS gb_leidos,
           ROUND(PERCENTILE(total_duration_ms, 0.95) / 1000, 1) AS p95_s,
           SUM(CAST(execution_status = 'FAILED' AS INT)) AS fallidas
    FROM {SIS['query.history']} GROUP BY ALL ORDER BY gb_leidos DESC""").show()
''')

# 9
nb.md("""
## 9. Permisos sobre las tablas del sistema

* Por defecto solo los **administradores de la cuenta** pueden consultarlas. Un usuario que sea admin de la cuenta **y**
  del metastore concede el acceso a otros.
* Hace falta `USE CATALOG` sobre `system`, `USE SCHEMA` sobre el esquema y `SELECT` sobre la tabla.
* Mínimo privilegio: `billing` para FinOps, `lakeflow` para el equipo de plataforma, `access.audit` solo para
  seguridad. Para dar acceso parcial, crea **vistas** filtradas y da permisos sobre ellas.

```sql
GRANT USE CATALOG ON CATALOG system TO `finops`;
GRANT USE SCHEMA ON SCHEMA system.billing TO `finops`;
GRANT SELECT ON TABLE system.billing.usage TO `finops`;
GRANT SELECT ON TABLE system.billing.list_prices TO `finops`;
```
""")
casos(nb, N, "permisos")

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Costo con el join completo (SKU, nube y vigencia del precio).
* Agrupar `job_run_timeline` por `run_id` y tomar la última fila de `lakeflow.jobs`.
* Etiquetas obligatorias (políticas de cómputo, presupuestos) para repartir el gasto.
* Alertas SQL sobre costo, fallos y auditoría; permisos mínimos y vistas.

**❌ Malas prácticas**

* Unir `usage` y `list_prices` solo por SKU.
* Contar filas de `job_run_timeline` como si fueran ejecuciones.
* Esperar datos en tiempo real.
* Dar `SELECT` a todo el catálogo `system`.

**🎯 Tips para el examen**

* Costo = `usage_quantity × pricing.effective_list.default` con join por SKU, nube y vigencia.
* `usage_metadata.job_id` / `warehouse_id` / `cluster_id`; `custom_tags`; `billing_origin_product`; `identity_metadata.run_as`.
* `job_run_timeline`: filas por hora, `result_state` en la última. `lakeflow.jobs`: SCD, última por `change_time`.
* `access.audit`: `service_name`, `action_name`, `request_params`, `response.status_code`. Linaje en `access.*_lineage`.
* Solo lectura, con retraso de horas; acceso con `USE CATALOG` + `USE SCHEMA` + `SELECT`.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "DBU por día", """
Calcula las DBU totales por día de la primera semana.
""", """
`usage_date` ya viene calculado; las DBU no necesitan precios.
""", '''
(spark.table(SIS["billing.usage"]).filter("usage_date < '2026-06-08'").groupBy("usage_date")
 .agg(F.round(F.sum("usage_quantity"), 1).alias("dbu")).orderBy("usage_date").show())
''')
resuelto(nb, "🟡", 2, "¿Cuánto ahorró el cambio de precio?", """
Calcula el costo del job serverless `ventas_diarias` (id 11) en la segunda quincena con el precio nuevo y con el
precio antiguo.
""", """
Los precios están en `list_prices`; aquí basta con multiplicar las DBU por cada precio.
""", '''
dbu = (spark.table(SIS["billing.usage"]).filter("usage_metadata.job_id = '11' AND usage_date >= '2026-06-16'")
       .agg(F.sum("usage_quantity")).first()[0])
print(f"DBU: {dbu:.2f} | precio nuevo: {dbu * 0.30:.2f} USD | precio antiguo: {dbu * 0.35:.2f} USD")
''')
resuelto(nb, "🔴", 3, "Costo de las ejecuciones fallidas", """
¿Cuánto costaron las ejecuciones **fallidas** de cada job?
""", """
Une el costo por `usage_metadata.job_run_id` con las ejecuciones agrupadas de `job_run_timeline`.
""", '''
spark.sql("""
    SELECT j.name, COUNT(DISTINCT e.run_id) AS fallidas, ROUND(SUM(c.costo_usd), 2) AS usd_desperdiciados
    FROM ejec_b16 e
    JOIN costo_b16 c ON c.usage_metadata.job_run_id = CAST(e.run_id AS STRING)
    JOIN jobs_b16 j ON j.job_id = e.job_id
    WHERE e.resultado = 'FAILED' GROUP BY ALL ORDER BY usd_desperdiciados DESC""").show()
''')
resuelto(nb, "🟣", 4, "Tablas sin dueño aguas abajo", """
Encuentra las tablas finales del linaje (que no son origen de ninguna otra) y la entidad que las escribe.
""", """
Un `left_anti` de destinos contra orígenes da las hojas del grafo: lo que consumen las personas o los tableros.
""", '''
l = spark.table(SIS["access.table_lineage"])
(l.join(l.select(F.col("source_table_full_name").alias("target_table_full_name")), "target_table_full_name", "left_anti")
 .select("target_table_full_name", "entity_type", "entity_id").distinct().orderBy("target_table_full_name").show(truncate=False))
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "El catálogo `system` responde costo (`billing`), ejecuciones (`lakeflow`), auditoría y linaje (`access`), cómputo y consultas.",
    "Costo = usage × list_prices con join por SKU, nube y vigencia del precio.",
    "`job_run_timeline` va por horas: agrupa por `run_id`. `lakeflow.jobs` es SCD: última fila por job.",
    "`access.audit` para quién hizo qué; `table_lineage` para el impacto de un cambio; `query.history` para consultas.",
    "Solo lectura, con retraso; acceso con USE CATALOG, USE SCHEMA y SELECT, con mínimo privilegio.",
])
nb.guardar(notebook_teoria(N))
