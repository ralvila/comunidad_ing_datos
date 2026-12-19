"""Construye el notebook de teoría del Bloque 9 · Lakeflow Spark Declarative Pipelines para producción."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B09
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 9
nb = Notebook()
cabecera(nb, N, "3 a 4 horas", [
    "Decidir entre **pipelines declarativos** y **Structured Streaming** para un caso concreto.",
    "Elegir entre **streaming table**, **vista materializada** y **vista** según latencia, costo y semántica.",
    "Combinar varios orígenes en una tabla con **`append_flow`** y cargar un histórico con un flujo **`once`**.",
    "Parametrizar un pipeline, entender qué pasa al **cambiar el código** y cuándo hace falta un **full refresh**.",
    "Configurar el pipeline para producción: modos, cómputo, programación y *sinks*.",
], [
    "Preparación del entorno",
    "¿Pipeline declarativo o Structured Streaming?",
    "Streaming tables, vistas materializadas y vistas",
    "El código del pipeline en Python",
    "Primera actualización",
    "Llegan más datos: actualización incremental",
    "Cambiar el código: lo nuevo y lo ya procesado",
    "Full refresh y refresco selectivo",
    "Configuración para producción",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b09", PREP_B09, """
La preparación simula una tienda con **tres orígenes** de pedidos: la web (JSON), la app (CSV) y un **histórico** de
20 pedidos que solo hay que cargar una vez. `llegar_lote(n)` deja 16 pedidos nuevos (10 web + 6 app); algunos tienen
`monto` negativo o no tienen tienda. `TIENDAS` es una dimensión fuera del pipeline (la tienda de Lima está inactiva).

* **En Databricks**, `ejecutar_pipeline()` sube el código a tu carpeta de usuario, crea o actualiza el pipeline
  (serverless, modo desarrollo) con el SDK y espera a que termine (2 a 5 minutos por actualización).
* **En local** los pipelines no existen: `ejecutar_pipeline()` **emula** el resultado con Spark normal, respetando
  la semántica de cada tipo de tabla, para que puedas seguir el notebook.
""")

# 2
nb.md(f"""
## 2. ¿Pipeline declarativo o Structured Streaming?

Los dos procesan datos de forma incremental; la diferencia es **quién gestiona qué**{sup(1)}:

| Necesitas… | Pipeline declarativo | Structured Streaming (job) |
|---|---|---|
| Orquestar muchas tablas con dependencias | ✅ El grafo se deduce de las consultas | Tú ordenas las tareas |
| Checkpoints, reintentos, cómputo | ✅ Gestionados | Tú los configuras |
| Calidad de datos con métricas | ✅ *Expectations* + *event log* | Código propio |
| CDC / SCD tipo 2 | ✅ `AUTO CDC` | `foreachBatch` + `MERGE` a mano |
| Lógica arbitraria por micro-lote (llamar a una API, escribir en varios sitios con transacciones propias) | Limitado (*sinks*, `foreach_batch_sink`) | ✅ `foreachBatch` |
| Estado personalizado (`transformWithState`) | ❌ | ✅ |
| Control fino de `trigger`, particiones del checkpoint, etc. | Limitado | ✅ |

> 🎯 Regla práctica: si el problema es "mantener tablas bronce → plata → oro al día con calidad", **pipeline**. Si es
> "una aplicación de streaming con lógica a medida", **Structured Streaming** en un job.
""" + refs([(1, "Lakeflow Spark Declarative Pipelines", DBX + "ldp/")]))
casos(nb, N, "pipeline")

# 3
nb.md(f"""
## 3. Streaming tables, vistas materializadas y vistas

| | Streaming table | Vista materializada | Vista temporal / vista |
|---|---|---|---|
| Procesa | **Solo lo nuevo**, cada fila una vez | El **resultado completo** de su consulta | Nada: se calcula al leerla |
| Origen | *Append-only* (archivos, Kafka, tablas de solo inserción) | Cualquiera (incluidas tablas con `UPDATE`/`DELETE`) | Cualquiera |
| Si cambias la consulta | Se aplica **solo a las filas nuevas** | El siguiente refresco recalcula todo | Inmediato |
| Latencia típica | Baja (segundos a minutos) | Según la frecuencia de refresco | — |
| Costo | Proporcional a lo nuevo | Incremental cuando la consulta lo permite; si no, recálculo completo | — |
| Uso típico | Bronce, plata *append*, CDC | Joins, agregados, oro | Pasos intermedios |

**Refresco incremental de vistas materializadas**: en cómputo serverless, Databricks intenta refrescar una vista
materializada procesando solo lo que cambió en sus orígenes (agregaciones, joins, filtros, `UNION ALL`...). Si la
consulta usa algo que no lo permite (por ejemplo funciones no deterministas), hace un recálculo completo. En el
*event log* (Bloque 11) se ve qué técnica usó cada refresco{sup(2)}.
""" + refs([(2, "Incremental refresh for materialized views", DBX + "optimizations/incremental-refresh")]))
casos(nb, N, "dataset")

# 4
nb.md(f"""
## 4. El código del pipeline en Python

En la API de Python (`from pyspark import pipelines as dp`; en código antiguo, `import dlt`){sup(3)}:

| Decorador / función | Crea |
|---|---|
| `@dp.table` | Streaming table (si devuelve un `readStream`) |
| `@dp.materialized_view` | Vista materializada |
| `@dp.temporary_view` | Vista que solo existe dentro del pipeline |
| `dp.create_streaming_table(nombre)` + `@dp.append_flow(target=nombre)` | Una streaming table con **varios flujos** |
| `@dp.append_flow(..., once=True)` | Un flujo de **carga única** (*backfill*) |
| `@dp.expect`, `@dp.expect_or_drop`, `@dp.expect_or_fail` | Expectativas (Bloque 11) |
| `spark.conf.get("clave")` | Leer un **parámetro** de la configuración del pipeline |

Nuestro pipeline:
""" + refs([(3, "Develop pipeline code with Python", DBX + "ldp/developer/python-dev")]))
nb.code("print(CODIGO_PIPELINE)")
nb.md(f"""
Pieza a pieza:

* **Tres flujos, una tabla**: la web y la app llegan por Auto Loader a la misma streaming table de bronce. Cada flujo
  tiene su propio checkpoint, así que se puede **añadir un origen nuevo** sin reprocesar los demás{sup(4)}.
* **`once=True`**: el histórico se carga una sola vez (en la primera actualización y en un *full refresh*). Es la forma
  recomendada de hacer un *backfill* sin dejar un flujo leyendo una carpeta que no va a cambiar.
* **`MINIMO`** viene de la configuración del pipeline (`curso.monto_minimo`). Así el mismo código sirve en desarrollo
  y producción con valores distintos.
* **`tiendas_activas`** es una vista temporal: no se publica en Unity Catalog.
* El **orden** de las funciones no importa: el pipeline construye el grafo leyendo qué tabla usa cada consulta.
""" + refs([(4, "Load and process data incrementally with flows", DBX + "ldp/flows")]))

# 5
nb.md("""
## 5. Primera actualización

Llega el lote 1 (16 pedidos) y ejecutamos el pipeline. En Databricks puedes abrir **Jobs & Pipelines** y ver el
grafo mientras corre.
""")
nb.code('''
print("Pedidos nuevos:", llegar_lote(1))
ejecutar_pipeline()
spark.table(T["pedidos_bronce"]).groupBy("canal").count().orderBy("canal").show()
print("Bronce:", spark.table(T["pedidos_bronce"]).count(), "| plata:", spark.table(T["pedidos_plata"]).count())
spark.table(T["ventas_ciudad"]).orderBy("ciudad").show()
''')
nb.md("""
* Bronce tiene los 20 del histórico + 16 del lote 1.
* Plata descartó los pedidos con `monto <= 0` y sin tienda (las expectativas `expect_or_drop`).
* La vista materializada solo incluye tiendas **activas**: Lima no aparece.
""")

# 6
nb.md("""
## 6. Llegan más datos: actualización incremental

Segunda actualización con el lote 2. Las streaming tables leen **solo los archivos nuevos**; el histórico **no** se
vuelve a cargar (es `once`).
""")
nb.code('''
llegar_lote(2)
ejecutar_pipeline()
spark.table(T["pedidos_bronce"]).groupBy("canal").count().orderBy("canal").show()
print("Bronce:", spark.table(T["pedidos_bronce"]).count(), "| plata:", spark.table(T["pedidos_plata"]).count())
''')

# 7
nb.md("""
## 7. Cambiar el código: lo nuevo y lo ya procesado

Negocio decide que solo cuentan los pedidos de **más de 50**. Cambiamos el parámetro y llega el lote 3. Pregunta de
examen: ¿qué pasa con los pedidos de 10 a 50 que **ya** están en plata?
""")
nb.code('''
CONFIGURACION["curso.monto_minimo"] = "50"
llegar_lote(3)
ejecutar_pipeline()
(spark.table(T["pedidos_plata"]).withColumn("lote", F.floor(F.col("id_pedido") / 100))
 .groupBy("lote").agg(F.count("*").alias("pedidos"), F.min("monto").alias("monto_minimo"))
 .orderBy("lote").show())
''')
nb.md("""
La regla nueva solo se aplicó al **lote 3**: los lotes anteriores conservan pedidos de menos de 50. Es la semántica de
una **streaming table**: cada fila se procesa una vez, con el código vigente en ese momento. La vista materializada
de oro, en cambio, sí refleja siempre su consulta (sobre lo que haya en plata).
""")
casos(nb, N, "cambios")

# 8
nb.md(f"""
## 8. Full refresh y refresco selectivo

Un **full refresh** vacía las tablas elegidas y las recalcula desde el principio (y vuelve a ejecutar los flujos
`once`){sup(5)}:

| Opción | Efecto |
|---|---|
| Actualización normal | Solo lo nuevo en streaming tables; refresco de vistas materializadas |
| `full_refresh=True` | Todas las tablas desde cero |
| `full_refresh_selection=[...]` | Solo las tablas indicadas desde cero |
| `refresh_selection=[...]` | Actualización normal, solo de esas tablas |
| `pipelines.reset.allowed = false` (propiedad de tabla) | Impide el full refresh de esa tabla (p. ej. un bronce cuyo origen ya no conserva los datos) |

⚠️ Un full refresh de **bronce** solo es seguro si el origen todavía tiene todos los datos (Kafka con retención
corta, archivos borrados...). Si no, **se pierden datos**: por eso existe `pipelines.reset.allowed`.

Aquí basta con reprocesar plata (bronce conserva todo):
""" + refs([(5, "Run an update on a pipeline", DBX + "ldp/updates")]))
nb.code('''
ejecutar_pipeline(full_refresh=True, seleccion=[f"{PREFIJO}_pedidos_plata"])
(spark.table(T["pedidos_plata"]).withColumn("lote", F.floor(F.col("id_pedido") / 100))
 .groupBy("lote").agg(F.count("*").alias("pedidos"), F.min("monto").alias("monto_minimo"))
 .orderBy("lote").show())
spark.table(T["ventas_ciudad"]).orderBy("ciudad").show()
''')
casos(nb, N, "refresh")

# 9
nb.md(f"""
## 9. Configuración para producción

| Ajuste | Opciones | Recomendación |
|---|---|---|
| Modo de ejecución | **Triggered** (procesa lo pendiente y para) / **Continuous** (siempre encendido) | Triggered + programación salvo que necesites latencia de segundos |
| Modo de desarrollo | **Development** (reutiliza cómputo, sin reintentos) / **Production** (reintentos, reinicios) | Production en producción |
| Cómputo | Serverless (estándar o rendimiento) / clásico | Serverless: arranque rápido y refresco incremental |
| Destino | Catálogo y esquema por defecto; nombres completos para publicar en otros esquemas | Un esquema por capa si el equipo lo prefiere |
| Programación | Tarea de pipeline dentro de un job (Bloque 14) o programación del pipeline | Job: permite encadenar con otras tareas |
| *Run as* | Usuario o *service principal* | *Service principal* en producción |
| Parámetros | `configuration` (clave → valor) | Valores por entorno en un bundle (Bloque 21) |

**Sinks**: para escribir fuera de las tablas del pipeline (Kafka, Event Hubs, una tabla Delta externa) se usa
`dp.create_sink(...)` + `@dp.append_flow(target="mi_sink")`; para lógica arbitraria por micro-lote,
`@dp.foreach_batch_sink`{sup(6)}.
""" + refs([(6, "Sinks in Lakeflow Spark Declarative Pipelines", DBX + "ldp/ldp-sinks")]))

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Streaming tables para ingesta y plata *append*; vistas materializadas para joins y agregados.
* Un flujo por origen con `append_flow`; `once=True` para el histórico.
* Parámetros en la configuración, no valores fijos en el código.
* `pipelines.reset.allowed = false` en bronces cuyo origen no se puede releer.
* Modo producción, serverless y *service principal* en producción.

**❌ Malas prácticas**

* Vista materializada para ingerir archivos (recalcula y no aprovecha Auto Loader).
* Streaming table leyendo una tabla que recibe `UPDATE`/`DELETE` (falla: no es *append-only*).
* Cambiar una regla de una streaming table y esperar que se aplique a lo ya procesado sin full refresh.
* Full refresh de bronce con un origen que ya borró los datos.
* Pipeline *continuous* para datos que llegan una vez al día.

**🎯 Tips para el examen**

* Streaming table = solo lo nuevo, cada fila una vez; vista materializada = siempre correcta.
* `append_flow`: varios orígenes → una tabla; `once=True`: *backfill*.
* Cambio de lógica en una streaming table → solo filas nuevas; para todo, *full refresh* (de esa tabla).
* `full_refresh_selection` reprocesa solo algunas tablas; `pipelines.reset.allowed = false` lo impide.
* Development: sin reintentos y cómputo reutilizado; Production: reintentos.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "¿Cuántos pedidos descartó cada regla?", """
Compara bronce y plata para saber cuántos pedidos se descartaron por monto, por tienda o por ambos motivos.
""", """
Las expectativas `expect_or_drop` no guardan las filas descartadas. Se pueden reconstruir comparando las tablas (o
leerlas del *event log*, Bloque 11). Recuerda que plata se recalculó con el mínimo de 50.
""", '''
b = spark.table(T["pedidos_bronce"])
(b.withColumn("motivo", F.when((F.col("monto") <= 50) & F.col("id_tienda").isNull(), "ambos")
                         .when(F.col("monto") <= 50, "monto").when(F.col("id_tienda").isNull(), "tienda"))
 .groupBy("motivo").count().orderBy("motivo").show())
''')
resuelto(nb, "🟡", 2, "Pedidos por canal y ciudad", """
Calcula, solo con tablas del pipeline y la dimensión, los pedidos válidos por canal y ciudad (tiendas activas).
""", """
Es la consulta que convendría añadir al pipeline como **vista materializada**: un agregado sobre plata con un join a
una dimensión.
""", '''
(spark.table(T["pedidos_plata"]).join(spark.table(TIENDAS).filter("activa"), "id_tienda")
 .groupBy("canal", "ciudad").count().orderBy("canal", "ciudad").show())
''')
resuelto(nb, "🔴", 3, "¿Qué pasaría con un full refresh de bronce?", """
El histórico se cargó con `once=True`. Si alguien borra la carpeta `historico/` y luego hace un full refresh de todo
el pipeline, ¿cuántos pedidos perdería bronce? Calcúlalo sin ejecutarlo.
""", """
Un full refresh vacía bronce y vuelve a ejecutar los flujos, incluido el `once`, que leería una carpeta vacía. Para
proteger una tabla así: `pipelines.reset.allowed = false`.
""", '''
perdidos = spark.table(T["pedidos_bronce"]).filter("canal = 'historico'").count()
print("Pedidos que se perderían:", perdidos)
print("Protección: TBLPROPERTIES ('pipelines.reset.allowed' = 'false') en la tabla de bronce")
''')
resuelto(nb, "🟣", 4, "Añadir un origen nuevo sin reprocesar", """
Llega un cuarto canal: un *marketplace* (JSON en `ENTRADA/marketplace`). Escribe el flujo que añadirías al pipeline y
explica qué se reprocesa.
""", """
Con `append_flow`, añadir un flujo nuevo **no** reprocesa los otros: el flujo nuevo tiene su propio checkpoint y
empieza desde el principio de su carpeta. Por eso conviene `create_streaming_table` + flujos en lugar de un
`union` en una sola consulta (cambiar la unión obligaría a un full refresh).
""", '''
print(f"""
@dp.append_flow(target="{PREFIJO}_pedidos_bronce", name="{PREFIJO}_flujo_marketplace")
def flujo_marketplace():
    return (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json").schema(ESQ_PEDIDOS)
            .load(ENTRADA + "/marketplace").withColumn("canal", F.lit("marketplace")))
""")
''')

nb.md("""
Limpieza: borra el pipeline (y sus tablas), la dimensión y los archivos de entrada.
""")
nb.code('''
borrar_pipeline()
spark.sql(f"DROP TABLE IF EXISTS {TIENDAS}")
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Pipeline para tablas medallion con calidad y dependencias; Structured Streaming para lógica a medida.",
    "Streaming table: solo lo nuevo, origen *append-only*; vista materializada: siempre correcta, refresco incremental.",
    "`append_flow` para varios orígenes y `once=True` para el histórico.",
    "Un cambio de lógica en una streaming table solo afecta a lo nuevo; `full_refresh_selection` para reprocesar.",
    "Producción: modo production, serverless, *service principal*, parámetros por entorno, `pipelines.reset.allowed`.",
])
nb.guardar(notebook_teoria(N))
