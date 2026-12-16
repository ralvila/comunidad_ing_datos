"""Construye el notebook de teoría del Bloque 14 · Lakeflow Spark Declarative Pipelines."""
from pathlib import Path

from codigo_bloques import PREP_B14
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_14_pipelines_declarativos" / "B14_teoria_pipelines_declarativos.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 14 · Lakeflow Spark Declarative Pipelines

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio-avanzado (requiere los Bloques 6, 7 y 13)
**Tiempo estimado:** 3,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender qué es un **pipeline declarativo** y en qué se diferencia del flujo "a mano" del Bloque 13.
2. Distinguir **streaming tables**, **vistas materializadas**, vistas temporales y **flujos** (*flows*).
3. Escribir un pipeline en SQL (y reconocer su versión en Python) con ingesta incremental, expectativas y
   **AUTO CDC** (SCD tipo 1 y 2).
4. Crear, ejecutar y actualizar un pipeline; distinguir **actualización incremental** y **full refresh**, modo
   **desarrollo** y **producción**, **triggered** y **continuous**.
5. Revisar el **event log** del pipeline.

## 🧭 Relación con el examen

* Sección **2 · Data Ingestion and Loading (21 %)**: ingesta incremental con streaming tables (2.1, 2.3).
* Sección **3 · Data Transformation and Modeling (22 %)**: bronce → plata (3.1), objetos oro: vistas materializadas
  y streaming tables (3.6), calidad de datos (3.7, más en el Bloque 15).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

> ℹ️ Antes se llamaba **Delta Live Tables (DLT)** y después *Lakeflow Declarative Pipelines*. En el examen y en
> la documentación puedes ver los tres nombres; `APPLY CHANGES INTO` es el nombre antiguo de `AUTO CDC`.

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es un pipeline declarativo?
3. Tipos de datasets: streaming tables, vistas materializadas y vistas
4. El código del pipeline (SQL y Python)
5. Crear y ejecutar el pipeline
6. Resultados: plata, SCD 1 y SCD 2
7. Llegan más datos: actualización incremental
8. Event log y monitorización
9. Configuración: modos, full refresh y programación
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación define el código del pipeline (`codigo_pipeline()`), la función `ejecutar_pipeline()` y los nombres
de sus tablas en el diccionario `T`.

* **En Databricks**, `ejecutar_pipeline()` guarda el código en un archivo `.sql` de tu carpeta de usuario, crea el
  pipeline (serverless, modo desarrollo) con el SDK de Databricks, lanza una actualización y espera a que termine
  (2 a 5 minutos). Es exactamente lo que harías con la interfaz; en la sección 5 está la guía paso a paso.
* **En local** los pipelines no existen: la función **emula** el resultado con Spark normal para que puedas seguir
  el notebook. Las celdas del *event log* solo funcionan en Databricks.
""")
nb.code('PREFIJO = "b14"')
nb.code(PREP_B14)

# 2
nb.md(f"""
## 2. ¿Qué es un pipeline declarativo?

En el Bloque 13 escribimos **cómo** mover los datos: lecturas en streaming, checkpoints, `foreachBatch`, `MERGE`,
el orden de los saltos... En un pipeline **declarativo** escribes **qué** tablas quieres y con qué consulta se
calculan; Lakeflow se encarga del resto{sup(1)}:

| Lo hacías a mano (Bloque 13) | Lo hace el pipeline |
|---|---|
| Ordenar los saltos bronce → plata → oro | Deduce el **grafo de dependencias** (DAG) de las consultas |
| Un checkpoint por consulta | Gestiona checkpoints y estado |
| `MERGE` con el último cambio y control de secuencia | `AUTO CDC ... SEQUENCE BY` |
| Filtros y contadores de calidad | **Expectativas** con métricas en el event log |
| Crear clústeres, reintentos | Cómputo serverless, reintentos automáticos |
| Reprocesar: borrar tabla + checkpoint | **Full refresh** |

Vocabulario:

* **Pipeline**: el conjunto de archivos de código fuente (SQL o Python) y su configuración (catálogo, esquema,
  cómputo, modo).
* **Actualización** (*update*): una ejecución del pipeline. Crea o refresca todas sus tablas (o las elegidas).
* **Dataset**: cada tabla o vista que define el pipeline. **Flujo** (*flow*): cada consulta que escribe en un
  dataset (una streaming table puede recibir varios flujos).
""" + refs([(1, "Lakeflow Spark Declarative Pipelines", DBX + "ldp/")]))

# 3
nb.md(f"""
## 3. Tipos de datasets

| Dataset | Se define con | Cómo se actualiza | Úsalo para |
|---|---|---|---|
| **Streaming table** | `CREATE OR REFRESH STREAMING TABLE ... AS SELECT ... FROM STREAM ...` | Procesa **solo lo nuevo** (cada fila una vez) | Ingesta incremental (bronce), CDC, fuentes *append-only* |
| **Vista materializada** | `CREATE OR REFRESH MATERIALIZED VIEW ... AS SELECT ...` | El resultado **siempre es correcto**: recalcula, de forma incremental cuando puede | Transformaciones, *joins*, agregados (plata y oro) |
| **Vista temporal** | `CREATE TEMPORARY VIEW` | No se guarda; solo existe dentro del pipeline | Pasos intermedios |
| **Vista** | `CREATE VIEW` | Se publica en Unity Catalog, no guarda datos | Exponer una consulta |

Ideas clave{sup(2)}:

* Una **streaming table** lee con `STREAM(...)` o `STREAM read_files(...)` (Auto Loader). Si cambias su consulta,
  las filas ya procesadas **no se recalculan** (salvo *full refresh*). Su fuente debe ser de solo añadir (*append*).
* Una **vista materializada** puede leer cualquier cosa (incluidas tablas que se actualizan o borran) y siempre
  refleja el resultado de su consulta. Tiene **coste de recálculo**: serverless la refresca de forma incremental
  cuando la consulta lo permite.
* Las streaming tables y vistas materializadas también se pueden crear **fuera** de un pipeline, en Databricks SQL
  (Bloque 11); por dentro, Databricks crea un pipeline para mantenerlas.
""" + refs([(2, "Streaming tables y materialized views", DBX + "ldp/streaming-tables")]))

# 4
nb.md(f"""
## 4. El código del pipeline

Nuestro pipeline, en **un solo archivo SQL**, define 7 datasets. Fíjate en que **no hay orden de ejecución**: el
pipeline lo deduce de los nombres que lee cada consulta.
""")
nb.code("print(codigo_pipeline())")
nb.md(f"""
Pieza a pieza:

* **`STREAM read_files(...)`** es Auto Loader en SQL: ingesta incremental de los archivos nuevos de la carpeta. Le
  damos el esquema para no depender de la inferencia.
* **`CONSTRAINT ... EXPECT (...)`** es una **expectativa** (calidad de datos){sup(3)}. Con `ON VIOLATION DROP ROW`
  descarta las filas que no cumplen; sin cláusula solo las **cuenta** (*warn*); con `ON VIOLATION FAIL UPDATE`
  detiene la actualización. Lo veremos a fondo en el Bloque 15.
* **`AUTO CDC INTO ... KEYS ... SEQUENCE BY ...`** aplica cambios CDC{sup(4)}: ordena por `secuencia` (aunque
  lleguen desordenados), borra con `APPLY AS DELETE WHEN` y guarda como **SCD tipo 1** (solo el último valor) o
  **SCD tipo 2** (historial con las columnas `__START_AT` y `__END_AT`). Se escribe como un **flujo** (`CREATE FLOW`)
  hacia una streaming table creada antes sin consulta.
* Las tablas del mismo pipeline se leen por su nombre (`FROM {{p}}_pedidos_bronce`); con `STREAM(...)` si quieres
  leerlas como streaming.

El mismo pipeline en **Python** (en un archivo `.py` del pipeline):

```python
from pyspark import pipelines as dp
from pyspark.sql import functions as F

@dp.table(comment="Pedidos crudos tal como llegan")            # streaming table si devuelve un readStream
def b14_pedidos_bronce():
    return (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json")
            .schema(ESQUEMA_PEDIDOS).load(ENTRADA + "/pedidos")
            .withColumn("_archivo", F.col("_metadata.file_name")))

@dp.materialized_view(comment="Pedidos limpios")
@dp.expect_or_drop("cliente_informado", "id_cliente IS NOT NULL")
@dp.expect("total_positivo", "total > 0")
def b14_pedidos_plata():
    return spark.read.table("b14_pedidos_bronce").select(...).distinct()

dp.create_streaming_table("b14_clientes_scd2")
dp.create_auto_cdc_flow(target="b14_clientes_scd2", source="b14_clientes_cdc_bronce",
                        keys=["id_cliente"], sequence_by=F.col("secuencia"),
                        apply_as_deletes=F.expr("operacion = 'DELETE'"),
                        except_column_list=["operacion", "_archivo"], stored_as_scd_type=2)
```

Otros decoradores útiles: `@dp.temporary_view`, `@dp.expect_or_fail`, `@dp.expect_all_or_drop({{...}})` y
`@dp.append_flow` (varios flujos hacia la misma streaming table). En código antiguo verás `import dlt` y
`@dlt.table`: es lo mismo con el nombre anterior.
""" + refs([(3, "Manage data quality with pipeline expectations", DBX + "ldp/expectations"),
            (4, "The AUTO CDC APIs", DBX + "ldp/cdc")]))

# 5
nb.md(f"""
## 5. Crear y ejecutar el pipeline

### 5.1 Con la interfaz (así lo harás normalmente)

1. En la barra lateral: **Jobs & Pipelines → Create → ETL pipeline**.
2. Ponle nombre, elige el **catálogo** `workspace` y el **esquema** `curso_de` (donde se publican las tablas).
3. Se abre el **Lakeflow Pipelines Editor**: una carpeta del pipeline con `transformations/`. Pega el SQL de la
   sección 4 en un archivo `.sql` de esa carpeta.
4. **Dry run** valida el código y dibuja el grafo sin procesar datos; **Run pipeline** lanza una actualización.
5. Verás el **grafo** (DAG) con cada dataset, sus filas escritas, las expectativas y el estado.

En Free Edition los pipelines son siempre **serverless**{sup(5)}.

### 5.2 Desde este notebook

Llegan los pedidos del 1 al 7 de enero y el primer lote CDC. `ejecutar_pipeline()` hace lo mismo que los pasos
anteriores con el SDK de Databricks (`w.pipelines.create(...)`, `w.pipelines.start_update(...)`).
""" + refs([(5, "Configure a pipeline", DBX + "ldp/configure-pipeline")]))
nb.code('''
print(llegan_archivos("pedidos", "pedidos_2025-01-0[1-7].json"))
print(llegan_archivos("clientes_cdc", "clientes_cdc_001.csv"))
resultado = ejecutar_pipeline()
print(resultado)
''')

# 6
nb.md("## 6. Resultados: plata, SCD 1 y SCD 2")
nb.code('''
display(spark.createDataFrame([(n, spark.table(t).count()) for n, t in T.items()], "dataset STRING, filas BIGINT"))
''')
nb.md("""
* Bronce de pedidos tiene **todas** las filas (con repetidos y sin cliente); plata no tiene repetidos y la
  expectativa `cliente_informado` **descartó** los pedidos sin cliente.
* La expectativa `total_positivo` es solo de aviso: los pedidos con total 0 **siguen** en plata (y quedan contados en
  el event log).
""")
nb.code('''
plata = spark.table(T["pedidos_plata"])
print("Pedidos sin cliente en bronce:", spark.table(T["pedidos_bronce"]).filter("id_cliente IS NULL").count())
print("Pedidos con total <= 0 en plata (expectativa de aviso):", plata.filter("total <= 0").count())
display(plata.groupBy("canal").count().orderBy("canal"))
''')
nb.md("""
Ahora los clientes. Las tablas CDC solo contienen a los clientes que aparecen en los archivos de cambios. En el
primer lote, los clientes **271** y **499** recibieron un `UPDATE`; el **446** solo trae un `DELETE` y, como no
existía, no hay nada que borrar: no aparece en ninguna de las dos tablas.
""")
nb.code('''
display(spark.table(T["clientes_scd1"]).filter("id_cliente IN (271, 446, 499)").orderBy("id_cliente"))
display(spark.table(T["clientes_scd2"]).filter("id_cliente IN (271, 446, 499)")
        .select("id_cliente", "email", "secuencia", "__START_AT", "__END_AT").orderBy("id_cliente", "__START_AT"))
''')

# 7
nb.md("""
## 7. Llegan más datos: actualización incremental

Llegan los pedidos del 8 al 14 y los lotes CDC 2 y 3. Una nueva actualización:

* Las **streaming tables** de bronce leen **solo los archivos nuevos**.
* Los flujos **AUTO CDC** aplican solo los cambios nuevos, en orden de `secuencia`.
* Las **vistas materializadas** se refrescan para reflejar los datos actuales.
""")
nb.code('''
llegan_archivos("pedidos", "pedidos_2025-01-0[89].json")
llegan_archivos("pedidos", "pedidos_2025-01-1*.json")
llegan_archivos("clientes_cdc", "clientes_cdc_00[23].csv")
print(ejecutar_pipeline())
display(spark.createDataFrame([(n, spark.table(t).count()) for n, t in T.items()], "dataset STRING, filas BIGINT"))
''')
nb.md("""
En SCD 2 vemos la historia completa:

* **499**: `DELETE` con secuencia 55. El borrado **cierra** su versión (`__END_AT = 55`), no crea una fila nueva; en
  SCD 1 desaparece.
* **239**: `UPDATE` (48), `DELETE` (60) y otro `UPDATE` (82): dos versiones, y vuelve a estar vigente.
* **446**: el `UPDATE` (49) llega después de su `DELETE` (23), así que aparece como cliente vigente.
* **450**: dos `UPDATE` con el mismo email pero distinta `fecha_cambio`; como esa columna también forma parte del
  historial, son dos versiones.
""")
nb.code('''
display(spark.table(T["clientes_scd2"]).filter("id_cliente IN (239, 446, 450, 499)")
        .select("id_cliente", "email", "fecha_cambio", "__START_AT", "__END_AT").orderBy("id_cliente", "__START_AT"))
''')
nb.md("""
Con `TRACK HISTORY ON * EXCEPT (fecha_cambio)` (SQL) o `track_history_except_column_list` (Python), los cambios
solo en esas columnas **no** crearían una versión nueva: se sobrescribirían en la versión vigente.
""")

# 8
nb.md(f"""
## 8. Event log y monitorización

Cada pipeline guarda un **event log** con todo lo que pasa: inicio y fin de cada actualización, filas escritas por
flujo, **métricas de las expectativas**, errores y linaje{sup(6)}. Se consulta con la función `event_log()` (con el
id del pipeline) o, si lo publicas, como una tabla Delta. En la interfaz, es el panel inferior del pipeline.

> 🧪 Estas celdas solo funcionan en Databricks.
""" + refs([(6, "Monitor pipelines with the event log", DBX + "ldp/monitor-event-logs")]))
nb.code('''
if EN_DATABRICKS:
    display(spark.sql(f"""
        SELECT timestamp, event_type, message FROM event_log('{ID_PIPELINE}')
        WHERE event_type IN ('create_update', 'update_progress', 'flow_progress')
        ORDER BY timestamp DESC LIMIT 20"""))
else:
    print("El event log solo existe en Databricks.")
''')
nb.code('''
if EN_DATABRICKS:
    display(spark.sql(f"""
        SELECT e.dataset, e.name AS expectativa, sum(e.passed_records) AS correctas,
               sum(e.failed_records) AS fallidas
        FROM (SELECT explode(from_json(details:flow_progress.data_quality.expectations,
                     'array<struct<name: string, dataset: string, passed_records: bigint, failed_records: bigint>>')) e
              FROM event_log('{ID_PIPELINE}')
              WHERE event_type = 'flow_progress' AND details:flow_progress.data_quality IS NOT NULL)
        GROUP BY ALL ORDER BY 1, 2"""))
else:
    print("En local: total <= 0 en plata =", spark.table(T["pedidos_plata"]).filter("total <= 0").count())
''')

# 9
nb.md(f"""
## 9. Configuración: modos, full refresh y programación

| Opción | Valores | Qué cambia |
|---|---|---|
| **Modo de ejecución** | *Triggered* / *Continuous* | Triggered procesa lo disponible y para; continuous se queda procesando (latencia baja, coste continuo) |
| **Modo del pipeline** | *Development* / *Production* | Desarrollo reutiliza el cómputo y **no reintenta**; producción **reintenta** fallos y libera el cómputo al terminar |
| **Cómputo** | Serverless / clásico | Free Edition: solo serverless |
| **Destino** | Catálogo y esquema por defecto | Dónde se publican las tablas |
| **Canal** | `current` / `preview` | Versión del runtime |

* **Refresh** (normal): incremental. **Full refresh**: vacía las tablas y reprocesa todo desde el origen (borra
  también el estado de las streaming tables). Se puede limitar a algunas tablas, y una tabla se puede proteger con
  `TBLPROPERTIES ('pipelines.reset.allowed' = 'false')`.
* Para ejecutarlo **programado**, añade el pipeline como una tarea de un **Lakeflow Job** (Bloque 16) o usa
  `SCHEDULE` en una vista materializada o streaming table de Databricks SQL.
* Los pipelines se pueden definir también en un **bundle** (Bloque 19) para desplegarlos entre entornos.
* **Parámetros**: la configuración del pipeline (`configuration`) se lee como `${{clave}}` en SQL o con
  `spark.conf.get("clave")` en Python. Así evitas escribir rutas fijas como hicimos aquí.
""")
nb.code('''
if EN_DATABRICKS:
    from databricks.sdk import WorkspaceClient
    p = WorkspaceClient().pipelines.get(ID_PIPELINE)
    print("Estado:", p.state, "| serverless:", p.spec.serverless, "| development:", p.spec.development,
          "| continuous:", p.spec.continuous, "| catálogo.esquema:", p.spec.catalog, p.spec.schema)
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Streaming tables para la ingesta (bronce) y para CDC; vistas materializadas para transformaciones y agregados.
* Expectativas en plata: `DROP ROW` para datos que no deben pasar, *warn* para vigilar, `FAIL UPDATE` para lo
  crítico.
* `AUTO CDC` con `SEQUENCE BY` en lugar de `MERGE` hecho a mano.
* Parámetros en la configuración del pipeline en lugar de rutas fijas; desarrollo en modo *development* y producción
  en modo *production* (reintentos).

### ❌ Malas prácticas

* Leer con `STREAM(...)` una tabla que recibe `UPDATE` o `DELETE` (la streaming table falla; usa una vista
  materializada, el CDF o `skipChangeCommits`).
* Hacer *full refresh* de bronce cuando los archivos de origen ya no existen (perderías datos).
* Usar modo *continuous* cuando bastan ejecuciones programadas.

### 💡 Tips para el examen

* Streaming table = incremental, cada fila una vez; vista materializada = resultado siempre correcto (recalcula).
* `CREATE OR REFRESH STREAMING TABLE` / `MATERIALIZED VIEW`; `STREAM read_files` = Auto Loader.
* Expectativas: *warn* (por defecto), `DROP ROW`, `FAIL UPDATE`; las métricas están en el **event log**.
* `AUTO CDC` (antes `APPLY CHANGES INTO`): `KEYS`, `SEQUENCE BY`, `APPLY AS DELETE WHEN`, `STORED AS SCD TYPE 1|2`;
  SCD 2 añade `__START_AT` y `__END_AT`.
* Development = sin reintentos y cómputo reutilizado; production = reintentos.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿Cuántos pedidos descartó la expectativa?

Calcula cuántos pedidos **distintos** de bronce no llegaron a plata.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Son los pedidos sin cliente: la expectativa `cliente_informado` tiene `ON VIOLATION DROP ROW`. En Databricks, el
mismo número aparece como `failed_records` en el event log.
</details>""")
nb.code('''
distintos_bronce = spark.table(T["pedidos_bronce"]).select("id_pedido").distinct().count()
print("Pedidos descartados:", distintos_bronce - spark.table(T["pedidos_plata"]).count())
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Vigentes en SCD 2 = SCD 1

Comprueba que las filas **vigentes** de la SCD 2 (`__END_AT IS NULL`) son exactamente las filas de la SCD 1.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`EXCEPT` en los dos sentidos debe dar 0 filas: la versión vigente de cada clave en SCD 2 es el valor de SCD 1.
</details>""")
nb.code('''
cols = "id_cliente, nombre, email, ciudad, secuencia"
vigentes = spark.sql(f"SELECT {cols} FROM {T['clientes_scd2']} WHERE __END_AT IS NULL")
scd1 = spark.sql(f"SELECT {cols} FROM {T['clientes_scd1']}")
print("Diferencias:", vigentes.exceptAll(scd1).count(), scd1.exceptAll(vigentes).count())
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Foto en un momento del pasado

Con la SCD 2, obtén cuántos clientes existían justo después del cambio con secuencia **60** y el email que tenía el
cliente 327 en ese momento.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Una versión está vigente en la secuencia *s* si `__START_AT <= s` y (`__END_AT > s` o es `NULL`). Es la consulta
típica *as of* sobre una SCD 2.
</details>""")
nb.code('''
foto = spark.sql(f"""SELECT * FROM {T['clientes_scd2']}
                     WHERE __START_AT <= 60 AND (__END_AT > 60 OR __END_AT IS NULL)""")
print("Clientes en la secuencia 60:", foto.count())
print("Email del 327:", foto.filter("id_cliente = 327").first().email)
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · ¿Streaming table o vista materializada?

Para cada dataset del pipeline, indica su tipo y justifica. Después responde: si mañana cambiamos la fórmula de
`total`, ¿qué tablas tendrían el valor nuevo en **todas** sus filas tras una actualización normal?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

* Bronce (pedidos y CDC): streaming tables, porque la fuente son archivos que solo se añaden.
* `clientes_scd1` y `clientes_scd2`: streaming tables destino de flujos `AUTO CDC`.
* `pedidos_plata` y las dos de oro: vistas materializadas (necesitan `DISTINCT`, agregados y ver la tabla
  completa).

Como `total` se calcula en una **vista materializada**, tras una actualización normal plata y oro tendrían el valor
nuevo en todas las filas: una vista materializada siempre refleja su consulta. Si `total` se calculara en una
streaming table, solo las filas **nuevas** usarían la fórmula nueva, salvo con un *full refresh*.
</details>""")
nb.code('''
for linea in codigo_pipeline().splitlines():
    if linea.startswith("CREATE OR REFRESH"):
        print(linea)
''')

nb.md("Limpieza: borramos el pipeline (lo que también borra sus tablas) y la carpeta de trabajo.")
nb.code('''
borrar_pipeline()
print("🧹 Pipeline, tablas y archivos del Bloque 14 eliminados")
''')

nb.md("""
## 12. Resumen

* Pipeline declarativo: declaras tablas y consultas; Lakeflow deduce el grafo, gestiona estado, reintentos y cómputo.
* Streaming table = incremental (ingesta, CDC); vista materializada = siempre correcta (transformaciones, agregados).
* `STREAM read_files` = Auto Loader; expectativas = warn / `DROP ROW` / `FAIL UPDATE`.
* `AUTO CDC ... KEYS ... SEQUENCE BY ... STORED AS SCD TYPE 1|2` sustituye al `MERGE` hecho a mano.
* Actualización incremental vs full refresh; development vs production; triggered vs continuous; event log.

**Siguiente:** `B14_guia_teorica.pdf` → `B14_ejercicios.ipynb` → `B14_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
