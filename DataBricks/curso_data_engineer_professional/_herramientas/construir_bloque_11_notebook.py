"""Construye el notebook de teoría del Bloque 11 · Expectations, cuarentena y event log."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B11
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 11
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Aplicar **expectations** en pipelines y elegir la acción correcta: avisar, descartar o detener.",
    "Agrupar reglas con `expect_all*` y reutilizarlas desde un diccionario.",
    "Construir una tabla de **cuarentena** que conserve lo descartado y el motivo.",
    "Leer el **event log** del pipeline: tipos de evento, métricas de calidad, errores y linaje.",
    "Vigilar la **salud** de un pipeline y la calidad de sus datos con consultas y alertas.",
], [
    "Preparación del entorno",
    "Expectations: tres acciones",
    "Agrupar reglas: expect_all",
    "El código del pipeline",
    "Primeras actualizaciones",
    "La cuarentena",
    "Cuando una regla detiene el pipeline",
    "El event log",
    "Vigilar la salud del pipeline",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b11", PREP_B11, """
La preparación genera lotes de 20 pedidos con errores a propósito: montos negativos (cada 9.º pedido), monedas no
válidas (`EUR`, cada 7.º) y correos sin `@` (cada 5.º). `llegar_lote(n, con_id_nulo=True)` deja además un pedido sin
`id_pedido`.

Las reglas viven en diccionarios (`REGLAS`, `REGLA_AVISO`, `REGLA_ID`) que el código del pipeline reutiliza.
`event_log()` devuelve el event log del pipeline (en local, una tabla con la misma forma) y `calidad()` resume las
métricas de cada regla.
""")

# 2
nb.md(f"""
## 2. Expectations: tres acciones

Una *expectation* es una condición SQL booleana con nombre que se evalúa sobre **cada fila** que entra en una
tabla del pipeline{sup(1)}. Lo que cambia es qué pasa con la fila que **no** la cumple:

| Python | SQL | Fila que no cumple | Métricas en el event log |
|---|---|---|---|
| `@dp.expect(nombre, cond)` | `CONSTRAINT n EXPECT (cond)` | **Se escribe** igual (solo aviso) | Sí |
| `@dp.expect_or_drop(nombre, cond)` | `... ON VIOLATION DROP ROW` | **Se descarta** | Sí |
| `@dp.expect_or_fail(nombre, cond)` | `... ON VIOLATION FAIL UPDATE` | **La actualización falla** (nada se confirma) | El error |

```sql
CREATE OR REFRESH STREAMING TABLE pedidos_plata (
  CONSTRAINT email_con_arroba EXPECT (email LIKE '%@%'),
  CONSTRAINT monto_positivo   EXPECT (monto > 0) ON VIOLATION DROP ROW,
  CONSTRAINT id_informado     EXPECT (id_pedido IS NOT NULL) ON VIOLATION FAIL UPDATE
) AS SELECT * FROM STREAM(pedidos_bronce);
```

* Un `NULL` en la condición cuenta como **no cumple** (por eso usamos `coalesce(email, '')`).
* La condición solo ve **la fila**: nada de subconsultas ni agregados de otras filas. Para reglas entre tablas (la
  clave existe en la dimensión) se hace un join en una vista y la expectation va sobre ella.
* `expect_or_fail` es **atómico**: falla toda la actualización del flujo; se corrige y se relanza.
* Expectations ≠ restricciones `CHECK` de Delta (Bloque 3): `CHECK` rechaza **toda la escritura** si una fila no
  cumple, y no genera métricas.
""" + refs([(1, "Manage data quality with pipeline expectations", DBX + "ldp/expectations")]))
casos(nb, N, "accion")

# 3
nb.md(f"""
## 3. Agrupar reglas: expect_all

`expect_all`, `expect_all_or_drop` y `expect_all_or_fail` reciben un **diccionario** `nombre → condición`. Cada regla
mantiene su propia métrica{sup(2)}. Guardar las reglas en un diccionario (o en una tabla de reglas) permite:

* Reutilizarlas en varias tablas y en la cuarentena (la condición inversa).
* Cambiarlas sin tocar el código del pipeline (por ejemplo, leyéndolas de una tabla de Delta con `spark.read`).
* Probarlas con pruebas unitarias (Bloque 19).

```python
REGLAS = {{"monto_positivo": "monto > 0", "moneda_valida": "moneda IN ('COP', 'USD', 'PEN')"}}

@dp.table
@dp.expect_all_or_drop(REGLAS)
def pedidos_plata():
    return spark.readStream.table("pedidos_bronce")
```

> 🎯 Los decoradores se pueden **apilar**: varias `expect*` sobre la misma tabla, cada una con su acción.
""" + refs([(2, "Expectation recommendations and advanced patterns", DBX + "ldp/expectation-patterns")]))

# 4
nb.md("## 4. El código del pipeline")
nb.code("print(CODIGO_PIPELINE)")
nb.md("""
* Los decoradores se aplican **como funciones** (`dp.expect(...)(_plata)`) para elegir la acción de `id_informado`
  según la configuración `curso.modo_id`: es lo mismo que apilar `@`.
* `pedidos_cuarentena` lee el mismo bronce con la condición **inversa** de todas las reglas que descartan o
  detienen, y guarda en `reglas_fallidas` el nombre de cada regla incumplida.
* La regla de aviso (`email_con_arroba`) no descarta: no forma parte de la cuarentena.
""")

# 5
nb.md("## 5. Primeras actualizaciones")
nb.code('''
llegar_lote(1)
llegar_lote(2)
ejecutar_pipeline()
for nombre in ("pedidos_bronce", "pedidos_plata", "pedidos_cuarentena"):
    print(f"{nombre:20s}", spark.table(T[nombre]).count())
spark.table(T["ventas_moneda"]).orderBy("moneda").show()
''')
nb.md("""
De 40 pedidos, 32 llegan a plata y 8 van a cuarentena. Los correos sin `@` **siguen** en plata: su regla solo avisa.
`EUR` no aparece en `ventas_moneda` porque esos pedidos se descartaron.
""")
nb.code('''
calidad().show(truncate=False)
''')
nb.md("""
Las métricas salen del **event log**: cada regla con sus filas que pasan (`passed`) y que no (`failed`). Una fila
puede fallar varias reglas a la vez, así que la suma de `failed` puede superar las filas descartadas.
""")

# 6
nb.md("## 6. La cuarentena")
nb.code('''
(spark.table(T["pedidos_cuarentena"]).select("id_pedido", "monto", "moneda", "reglas_fallidas")
 .orderBy("id_pedido").show(truncate=False))
''')
nb.md("""
* Plata + cuarentena = bronce: ninguna fila se pierde ni se duplica, porque las dos condiciones salen del mismo
  diccionario.
* Con la columna `reglas_fallidas` alguien puede corregir el origen y reenviar los pedidos.
* Otra variante: una sola tabla con una columna `es_valido` y vistas encima. Evita leer el bronce dos veces, pero
  obliga a todos los consumidores a filtrar.
""")
nb.code('''
b, p, c = (spark.table(T[n]).count() for n in ("pedidos_bronce", "pedidos_plata", "pedidos_cuarentena"))
print(f"bronce {b} = plata {p} + cuarentena {c} →", b == p + c)
''')
casos(nb, N, "cuarentena")

# 7
nb.md("""
## 7. Cuando una regla detiene el pipeline

El lote 3 trae un pedido sin `id_pedido`. Con `curso.modo_id = fail`, la regla `id_informado` usa `expect_or_fail`:
la actualización **falla** y no confirma nada, ni siquiera las 19 filas buenas del lote.
""")
nb.code('''
llegar_lote(3, con_id_nulo=True)
antes = spark.table(T["pedidos_plata"]).count()
try:
    ejecutar_pipeline()
except RuntimeError as e:
    print("❌", e)
print("Filas en plata antes y después:", antes, spark.table(T["pedidos_plata"]).count())
''')
nb.md("""
Para seguir, hay que **decidir**: corregir el origen o cambiar la regla a `drop` (si el negocio acepta descartar esos
pedidos). Aquí cambiamos la configuración del pipeline, sin tocar el código, y relanzamos. Como el fallo no avanzó el
checkpoint, el lote 3 se procesa entero.
""")
nb.code('''
CONFIGURACION["curso.modo_id"] = "drop"
ejecutar_pipeline()
print("Filas en plata:", spark.table(T["pedidos_plata"]).count())
spark.table(T["pedidos_cuarentena"]).filter("id_pedido IS NULL").select("monto", "reglas_fallidas").show()
''')

# 8
nb.md(f"""
## 8. El event log

Cada pipeline escribe un **event log**: una tabla de Delta con todo lo que pasa en él{sup(3)}. Se consulta con la
función de tabla `event_log(...)` o, si se publicó en Unity Catalog, como una tabla más.

| Columna | Qué tiene |
|---|---|
| `timestamp`, `level` (`INFO`, `WARN`, `ERROR`), `message` | Cuándo, gravedad y texto |
| `event_type` | El tipo de evento (tabla siguiente) |
| `origin` | `pipeline_id`, `update_id`, `flow_name`, `dataset_name`… |
| `details` | JSON con el detalle propio de cada tipo |
| `error` | Detalle del error, si lo hubo |

| `event_type` | Para qué |
|---|---|
| `create_update`, `update_progress` | Inicio de una actualización y sus estados (`RUNNING`, `COMPLETED`, `FAILED`) |
| `flow_progress` | Estado de cada flujo, filas escritas, backlog y **`data_quality.expectations`** |
| `flow_definition`, `dataset_definition` | Esquema, tipo de flujo y **linaje** (`input_datasets`, `output_dataset`) |
| `planning_information` | Por qué una vista materializada se refrescó completa o de forma incremental |
| `cluster_resources`, `autoscale` | Recursos y escalado (pipelines con clúster) |
| `user_action` | Quién inició, cambió o borró el pipeline |

```sql
-- Métricas de calidad por regla (Databricks)
SELECT e.dataset, e.name, SUM(e.passed_records) AS passed, SUM(e.failed_records) AS failed
FROM (
  SELECT explode(from_json(details:flow_progress.data_quality.expectations,
         'array<struct<name:string, dataset:string, passed_records:bigint, failed_records:bigint>>')) AS e
  FROM event_log('<id del pipeline>')
  WHERE event_type = 'flow_progress'
)
GROUP BY ALL;
```

> 💡 `event_log()` admite el id del pipeline o `TABLE(una_tabla_del_pipeline)`. Para dar acceso a otros equipos,
> publica el event log en Unity Catalog desde la configuración del pipeline (`event_log` → catálogo, esquema y
> nombre).
""" + refs([(3, "Pipeline event log", DBX + "ldp/monitor-event-logs")]))
nb.code('''
(event_log().select("timestamp", "event_type", "level", "dataset", "message")
 .orderBy("timestamp").show(truncate=60))
''')
nb.code('''
print("Errores registrados:")
event_log().filter("level = 'ERROR'").select("event_type", "message").show(truncate=False)

print("Detalle de calidad de la última actualización correcta:")
ultimo = (event_log().filter("event_type = 'flow_progress'")
          .filter(F.get_json_object("details", "$.flow_progress.status") == "COMPLETED")
          .orderBy(F.desc("timestamp")).first())
print(json.dumps(json.loads(ultimo.details)["flow_progress"]["data_quality"], indent=2))
''')
nb.code('''
# Solo en Databricks: el event log real tiene más tipos de evento (linaje, planificación, acciones de usuario)
if EN_DATABRICKS:
    spark.sql(f"""
        SELECT event_type, count(*) AS eventos FROM event_log('{ID_PIPELINE}') GROUP BY ALL ORDER BY eventos DESC
    """).show()
    spark.sql(f"""
        SELECT details:flow_definition.output_dataset AS destino,
               details:flow_definition.input_datasets AS origenes
        FROM event_log('{ID_PIPELINE}') WHERE event_type = 'flow_definition'
    """).show(truncate=False)
else:
    print("En local solo están los eventos que escribe la emulación (flow_progress y update_progress).")
''')
casos(nb, N, "eventlog")

# 9
nb.md("""
## 9. Vigilar la salud del pipeline

La guía del examen pide **monitorear la salud y la calidad** de los pipelines. Las piezas:

* **Notificaciones del pipeline**: correo cuando una actualización falla o un flujo da error (configuración del
  pipeline). Para avisos a Slack o Teams, destinos de notificación del workspace.
* **Tasa de descarte por regla**: `failed / (passed + failed)` desde el event log, con una **alerta de Databricks
  SQL** cuando supera un umbral (Bloque 15).
* **Duración y backlog**: `update_progress` (duración entre `RUNNING` y `COMPLETED`) y
  `flow_progress.metrics.backlog_bytes` para saber si el streaming se está quedando atrás.
* **Pipelines y jobs en las tablas de sistema**: `system.lakeflow` (Bloque 16) para ver todos los pipelines a la vez.
* **Calidad fuera del pipeline**: *data quality monitoring* (anomalías de frescura y completitud) y *data
  profiling* sobre tablas de Unity Catalog (Bloque 15).
""")
nb.code('''
tasa = (calidad().withColumn("tasa_fallo", F.round(F.col("failed") / (F.col("passed") + F.col("failed")) * 100, 1))
        .withColumn("alerta", F.col("tasa_fallo") > 5))
tasa.show()
''')
nb.md("""
La consulta anterior es exactamente la que pondrías en una alerta SQL: dispara si alguna fila tiene `alerta = true`.
Una regla de aviso (`email_con_arroba`) con mucho fallo no rompe nada, pero la tendencia dice que algo cambió en el
origen.
""")
casos(nb, N, "monitoreo")

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Reglas en un diccionario o tabla, reutilizadas en plata y en la cuarentena.
* `expect` para lo que conviene medir, `drop` para basura previsible, `fail` para lo que haría publicar datos falsos.
* Cuarentena cuando lo descartado se corrige o se audita.
* Alertas sobre la tasa de fallos del event log; event log publicado en Unity Catalog.

**❌ Malas prácticas**

* `expect_or_fail` para errores que llegan todos los días.
* Cuarentena con una condición escrita a mano, distinta de la de plata.
* Buscar en el event log las filas descartadas (solo guarda conteos).
* Revisar la interfaz a mano en lugar de configurar notificaciones y alertas.

**🎯 Tips para el examen**

* `expect` = avisa · `expect_or_drop` = descarta · `expect_or_fail` = falla la actualización.
* SQL: `CONSTRAINT n EXPECT (c) [ON VIOLATION DROP ROW | FAIL UPDATE]`.
* `expect_all*` recibe un diccionario; cada regla tiene su métrica.
* Métricas de calidad: `event_type = 'flow_progress'` → `details:flow_progress.data_quality.expectations`.
* Linaje: `flow_definition`; errores: `level = 'ERROR'`; quién hizo qué: `user_action`.
* Un `NULL` en la condición cuenta como fallo.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Pedidos por regla incumplida", """
Cuenta cuántos pedidos de la cuarentena incumplen cada regla.
""", """
`explode` del array `reglas_fallidas` y `groupBy`. Un pedido con dos reglas cuenta en las dos.
""", '''
(spark.table(T["pedidos_cuarentena"]).select(F.explode("reglas_fallidas").alias("regla"))
 .groupBy("regla").count().orderBy("regla").show())
''')
resuelto(nb, "🟡", 2, "Correos sin @ en plata", """
La regla `email_con_arroba` solo avisa. Comprueba que el número de pedidos en plata con correo sin `@` coincide con
los fallos de esa regla en el event log.
""", """
Las métricas cuentan **todas** las filas evaluadas, también las que luego se descartan por otra regla. Por eso hay
que comparar con bronce, no con plata.
""", '''
en_bronce = spark.table(T["pedidos_bronce"]).filter("NOT (coalesce(email, '') LIKE '%@%')").count()
en_plata = spark.table(T["pedidos_plata"]).filter("NOT (coalesce(email, '') LIKE '%@%')").count()
segun_log = calidad().filter("name = 'email_con_arroba'").first().failed
print("bronce:", en_bronce, "| plata:", en_plata, "| event log:", segun_log)
''')
resuelto(nb, "🔴", 3, "Calidad por actualización", """
Desde el event log, calcula para cada actualización correcta (`flow_progress` con estado `COMPLETED`) las filas
escritas y las descartadas, en orden temporal.
""", """
`get_json_object` extrae campos del JSON de `details`. En Databricks escribirías `details:flow_progress.metrics.num_output_rows`.
""", '''
(event_log().filter("event_type = 'flow_progress'")
 .filter(F.get_json_object("details", "$.flow_progress.status") == "COMPLETED")
 .select("timestamp",
         F.get_json_object("details", "$.flow_progress.metrics.num_output_rows").cast("int").alias("escritas"),
         F.get_json_object("details", "$.flow_progress.data_quality.dropped_records").cast("int").alias("descartadas"))
 .orderBy("timestamp").show(truncate=False))
''')
resuelto(nb, "🟣", 4, "Reprocesar la cuarentena corregida", """
Corrige los pedidos en cuarentena que **solo** fallan por `monto_positivo` (toma el valor absoluto del monto) y
comprueba cuántos cumplirían ahora todas las reglas.
""", """
Filtra por `reglas_fallidas = array('monto_positivo')`, corrige y vuelve a evaluar las reglas con el mismo
diccionario. En producción escribirías estos pedidos como un archivo nuevo en la entrada para que el pipeline los
procese de nuevo.
""", '''
todas = " AND ".join(f"({c})" for c in [*REGLAS.values(), REGLA_ID[1]])
corregidos = (spark.table(T["pedidos_cuarentena"])
              .filter(F.col("reglas_fallidas") == F.array(F.lit("monto_positivo")))
              .withColumn("monto", F.abs("monto")))
print("Corregidos:", corregidos.count(), "| ahora válidos:", corregidos.filter(todas).count())
''')

nb.md("Limpieza:")
nb.code('''
borrar_pipeline()
spark.sql(f"DROP TABLE IF EXISTS {EVENTOS_LOCAL}")
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "`expect` avisa, `expect_or_drop` descarta, `expect_or_fail` detiene la actualización sin confirmar nada.",
    "`expect_all*` con un diccionario de reglas: cada regla con su métrica y reutilizable en la cuarentena.",
    "La cuarentena es la condición inversa de las reglas, con el motivo; plata + cuarentena = bronce.",
    "El event log guarda métricas, errores, linaje y acciones; `flow_progress` tiene la calidad.",
    "Salud del pipeline: notificaciones, alertas SQL sobre el event log y tablas de sistema.",
])
nb.guardar(notebook_teoria(N))
