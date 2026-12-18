"""Construye el notebook de teoría del Bloque 7 · Auto Loader."""
from pathlib import Path

from codigo_bloques import PREP_B07
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_07_auto_loader" / "B07_teoria_auto_loader.ipynb"
AL = DBX + "ingestion/cloud-object-storage/auto-loader/"

nb = Notebook()
nb.md(f"""
# Bloque 7 · Auto Loader

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere los Bloques 5 y 6)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.
>
> ⚠️ Auto Loader es exclusivo de Databricks: ejecuta este bloque en Databricks.

---

## 🎯 Objetivos del bloque

1. Entender qué es **Auto Loader** (`cloudFiles`) y por qué es la forma recomendada de ingerir archivos de forma
   incremental.
2. Configurarlo: formato, `schemaLocation`, checkpoint y trigger.
3. Dominar la **inferencia** del esquema (`inferColumnTypes`, `schemaHints`) y su **evolución**
   (`schemaEvolutionMode`).
4. Usar la columna **`_rescued_data`** y los metadatos de archivo.
5. Elegir entre Auto Loader y `COPY INTO`, y conocer el modo de descubrimiento de archivos.

## 🧭 Relación con el examen

* Sección **2 · Data Ingestion and Loading (21 %)**: ingesta incremental de archivos con Auto Loader, evolución de
  esquema y datos rescatados.
* Se usa de nuevo en los Bloques 13 (multi-hop) y 14 (pipelines declarativos).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es Auto Loader?
3. Tu primera ingesta con Auto Loader
4. Inferencia del esquema: `schemaLocation`, `inferColumnTypes` y `schemaHints`
5. Evolución del esquema: `schemaEvolutionMode`
6. Datos rescatados
7. Opciones útiles y descubrimiento de archivos
8. Auto Loader en SQL: *streaming tables* y `read_files`
9. Auto Loader frente a `COPY INTO`
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación crea las carpetas `ENTRADA`, `CHECKPOINTS` y `ESQUEMAS`, y las funciones `llegan_archivos()` y "
      "`filas_por_lote()`.")
nb.code(PREP_B07)

# 2
nb.md(f"""
## 2. ¿Qué es Auto Loader?

**Auto Loader** es una fuente de Structured Streaming (`format("cloudFiles")`) que procesa **de forma incremental y
eficiente** los archivos nuevos que llegan a una carpeta del almacenamiento en la nube o de un volumen{sup(1)}.

| Ventaja | Detalle |
|---|---|
| **Incremental y exactly-once** | Guarda en el checkpoint (una base RocksDB) qué archivos ya procesó |
| **Escala** | Miles de millones de archivos; puede usar notificaciones en lugar de listar carpetas |
| **Esquema automático** | Infiere el esquema, lo guarda y lo hace evolucionar cuando aparecen columnas nuevas |
| **No pierde datos** | Lo que no encaja va a `_rescued_data` |
| **Batch o continuo** | Con `availableNow` funciona como un proceso por lotes incremental |

```python
(spark.readStream.format("cloudFiles")
      .option("cloudFiles.format", "json")                         # json, csv, parquet, avro, orc, text, binaryFile, xml
      .option("cloudFiles.schemaLocation", "/Volumes/.../esquemas/pedidos")
      .load("/Volumes/.../entrada/pedidos")
 .writeStream
      .option("checkpointLocation", "/Volumes/.../checkpoints/pedidos")
      .trigger(availableNow=True)
      .toTable("pedidos_bronce"))
```
""" + refs([(1, "What is Auto Loader?", AL)]))

# 3
nb.md("## 3. Tu primera ingesta con Auto Loader")
nb.code('''
TB = tabla("b07_pedidos_bronce")
spark.sql(f"DROP TABLE IF EXISTS {TB}")


def cargar_pedidos():
    q = (spark.readStream.format("cloudFiles")
         .option("cloudFiles.format", "json")
         .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/pedidos")
         .option("cloudFiles.inferColumnTypes", "true")
         .load(f"{ENTRADA}/pedidos")
         .select("*", F.col("_metadata.file_name").alias("archivo_origen"),
                 F.current_timestamp().alias("fecha_ingesta"))
         .writeStream
         .option("checkpointLocation", f"{CHECKPOINTS}/pedidos")
         .trigger(availableNow=True)
         .toTable(TB))
    q.awaitTermination()
    print(f"   filas leídas: {sum(filas_por_lote(q))} | total en bronce: {spark.table(TB).count()}")


print("Llegan:", llegan_archivos("pedidos", "pedidos_2025-01-0[1-5].json"))
cargar_pedidos()
print("Sin archivos nuevos:"); cargar_pedidos()
print("Llegan:", llegan_archivos("pedidos", "pedidos_2025-01-0[6-9].json"))
cargar_pedidos()
''')
nb.md("""
Igual que en el Bloque 6, cada ejecución procesa **solo los archivos nuevos**. La diferencia es que aquí **no dimos
el esquema**: Auto Loader lo infirió y lo guardó en `schemaLocation`.
""")
nb.code('''
for p in sorted(Path(f"{ESQUEMAS}/pedidos").rglob("*")):
    if p.is_file() and not p.name.startswith("."):
        print(p.relative_to(ESQUEMAS))
spark.table(TB).printSchema()
''')

# 4
nb.md(f"""
## 4. Inferencia del esquema: `schemaLocation`, `inferColumnTypes` y `schemaHints`

La **primera vez**, Auto Loader lee una muestra de archivos (hasta 50 GB o 1.000 archivos), **infiere** el esquema y
lo guarda en `cloudFiles.schemaLocation/_schemas`. Las ejecuciones siguientes reutilizan ese esquema{sup(2)}.

| Formato | Tipos inferidos por defecto | Con `cloudFiles.inferColumnTypes = true` |
|---|---|---|
| JSON, CSV, XML (sin tipos en el archivo) | **Todo `STRING`** (también los campos anidados) | Tipos reales (`BIGINT`, `DOUBLE`, `TIMESTAMP`...) |
| Parquet, Avro, ORC (con tipos) | Los del archivo | Los del archivo |

Además:

* Se añade automáticamente la columna **`_rescued_data`**.
* `cloudFiles.schemaHints` fija el tipo de algunas columnas: `'monto STRING, fecha DATE'`.
* Para CSV usa las opciones de siempre (`header`, `sep`...).
""" + refs([(2, "Configure schema inference and evolution in Auto Loader", AL + "schema")]))
nb.code('''
def tipos_clientes(inferir, carpeta):
    llegan_archivos("clientes", "clientes.csv")
    df = (spark.readStream.format("cloudFiles")
          .option("cloudFiles.format", "csv").option("header", "true")
          .option("cloudFiles.inferColumnTypes", inferir)
          .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/{carpeta}")
          .load(f"{ENTRADA}/clientes"))
    return dict(df.dtypes)


sin = tipos_clientes("false", "clientes_sin_tipos")
con = tipos_clientes("true", "clientes_con_tipos")
for c in ["id_cliente", "edad", "fecha_registro", "_rescued_data"]:
    print(f"{c:15} sin inferir: {sin[c]:8} | con inferColumnTypes: {con[c]}")
''')
nb.md("""
Para conocer el esquema **no hace falta lanzar una consulta**: basta con definir el DataFrame. `fecha_registro` sigue
como `string` incluso con inferencia porque el archivo mezcla dos formatos de fecha.
""")

# 5
nb.md(f"""
## 5. Evolución del esquema: `schemaEvolutionMode`

¿Qué pasa cuando los archivos traen **columnas nuevas**? Depende de `cloudFiles.schemaEvolutionMode`{sup(3)}:

| Modo | Al aparecer una columna nueva |
|---|---|
| **`addNewColumns`** (por defecto sin esquema explícito) | La consulta **falla** (`UnknownFieldException`) tras **actualizar** el esquema guardado. Al **relanzarla**, sigue con la columna nueva |
| `rescue` | El esquema **no cambia** y la consulta no falla: los datos nuevos van a `_rescued_data` |
| `failOnNewColumns` | La consulta falla y **no** actualiza el esquema: hay que intervenir |
| `none` (por defecto si das el esquema) | Se ignoran las columnas nuevas (y no se rescatan salvo que configures la columna) |

El fallo de `addNewColumns` es **intencionado**: obliga a reiniciar para que el nuevo esquema se aplique. En
producción, un **Job con reintentos** (Bloque 17) o un pipeline declarativo lo hace automáticamente.

> ⚠️ Si el destino es una tabla Delta, añade `.option("mergeSchema", "true")` al `writeStream` para que la tabla
> acepte la columna nueva.

Los eventos web traen el campo `dispositivo` desde el archivo 4. Veámoslo.
""" + refs([(3, "How does Auto Loader schema evolution work?", AL + "schema#evolution")]))
nb.code('''
TE = tabla("b07_eventos")
spark.sql(f"DROP TABLE IF EXISTS {TE}")


def cargar_eventos():
    q = (spark.readStream.format("cloudFiles")
         .option("cloudFiles.format", "json")
         .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/eventos")
         .option("cloudFiles.inferColumnTypes", "true")
         .load(f"{ENTRADA}/eventos_web")
         .writeStream
         .option("checkpointLocation", f"{CHECKPOINTS}/eventos")
         .option("mergeSchema", "true")
         .trigger(availableNow=True)
         .toTable(TE))
    try:
        q.awaitTermination()
        print(f"   ✅ terminó | filas en la tabla: {spark.table(TE).count()} | columnas: {len(spark.table(TE).columns)}")
    except Exception as e:
        print("   ❌ la consulta falló:", str(e).splitlines()[0][:110])


print("Llegan:", llegan_archivos("eventos_web", "eventos_00[1-3].json")); cargar_eventos()
print("Llegan:", llegan_archivos("eventos_web", "eventos_00[4-5].json")); cargar_eventos()
print("Relanzamos:"); cargar_eventos()
print("¿Tiene 'dispositivo'?", "dispositivo" in spark.table(TE).columns)
''')

# 6
nb.md(f"""
## 6. Datos rescatados

Con `schemaEvolutionMode = rescue`, la consulta **no falla** y lo que no encaja se guarda en `_rescued_data` como
JSON, junto con la ruta del archivo de origen{sup(4)}. Es útil cuando prefieres revisar los cambios antes de
aceptarlos en el esquema.
""" + refs([(4, "What is the rescued data column?", AL + "schema#rescue")]))
nb.code('''
TR = tabla("b07_eventos_rescate")
spark.sql(f"DROP TABLE IF EXISTS {TR}")
destino_viejo = f"{ENTRADA}/eventos_rescate"
llegan_archivos("eventos_web", "eventos_00[1-3].json", destino_viejo)


def cargar_rescate():
    q = (spark.readStream.format("cloudFiles")
         .option("cloudFiles.format", "json")
         .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/eventos_rescate")
         .option("cloudFiles.schemaEvolutionMode", "rescue")
         .load(destino_viejo)
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/eventos_rescate")
         .trigger(availableNow=True).toTable(TR))
    q.awaitTermination()


cargar_rescate()
llegan_archivos("eventos_web", "eventos_00[4-5].json", destino_viejo)
cargar_rescate()
t = spark.table(TR)
print("Filas:", t.count(), "| con datos rescatados:", t.filter("_rescued_data IS NOT NULL").count(),
      "| ¿columna dispositivo?", "dispositivo" in t.columns)
print(t.filter("_rescued_data IS NOT NULL").first()["_rescued_data"][:160])
''')

# 7
nb.md(f"""
## 7. Opciones útiles y descubrimiento de archivos

| Opción | Para qué |
|---|---|
| `cloudFiles.maxFilesPerTrigger` / `cloudFiles.maxBytesPerTrigger` | Tamaño máximo de cada micro-lote |
| `cloudFiles.includeExistingFiles` | `true` (por defecto): procesa también los archivos que ya estaban la primera vez |
| `pathGlobFilter` | Solo archivos cuyo nombre cumple un patrón (`*.json`) |
| `cloudFiles.cleanSource` | Mover (`MOVE`) o borrar (`DELETE`) los archivos ya procesados |
| `cloudFiles.useManagedFileEvents` | Descubrir archivos con **eventos de archivo** de una *external location* en lugar de listar |
| `cloudFiles.backfillInterval` | Listado periódico de seguridad cuando se usan notificaciones |

**Descubrimiento de archivos**{sup(5)}:

* **Listado de carpetas** (*directory listing*, por defecto): Auto Loader lista la carpeta en cada lote. Sencillo, sin
  configuración; con muchísimos archivos se vuelve más lento.
* **Eventos de archivo / notificaciones** (*file events*): la nube avisa de cada archivo nuevo (colas de eventos).
  Escala mejor a volúmenes enormes. Hoy lo recomendado son los **eventos de archivo gestionados** de Unity Catalog.
""" + refs([(5, "Auto Loader file detection modes", AL + "file-detection-modes")]))

# 8
nb.md(f"""
## 8. Auto Loader en SQL: *streaming tables* y `read_files`

En SQL, Auto Loader se usa a través de `read_files` dentro de una **streaming table**{sup(6)}:

```sql
CREATE OR REFRESH STREAMING TABLE pedidos_bronce
AS SELECT *, _metadata.file_name AS archivo_origen
FROM STREAM read_files('/Volumes/workspace/curso_de/datos/landing/pedidos/', format => 'json');
```

* `STREAM read_files(...)` lee de forma **incremental** (es Auto Loader por debajo).
* La streaming table guarda su propio checkpoint y esquema: no hay que gestionarlos.
* Se crean dentro de **pipelines declarativos** (Bloque 14) o directamente en Databricks SQL, donde se refrescan con
  `REFRESH STREAMING TABLE` o con una programación (`SCHEDULE`).
""" + refs([(6, "Streaming tables", DBX + "tables/streaming")]))

# 9
nb.md(f"""
## 9. Auto Loader frente a `COPY INTO`

| | `COPY INTO` (Bloque 5) | Auto Loader |
|---|---|---|
| Interfaz | Comando SQL | Fuente de streaming (`cloudFiles`) o `STREAM read_files` |
| Escala | Miles de archivos | Millones o miles de millones |
| Registro de archivos | En los metadatos de la tabla | En el checkpoint (RocksDB) |
| Esquema | `mergeSchema` | Inferencia, `schemaHints`, evolución, rescate |
| Latencia | Por lotes | Por lotes (`availableNow`) o casi tiempo real |
| Recomendado para | Cargas SQL sencillas y puntuales | **Casi todo**: es la opción recomendada |

Fuente: *Ingest data from cloud object storage*{sup(7)}.
""" + refs([(7, "Ingest data from cloud object storage", DBX + "ingestion/cloud-object-storage/")]))

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* `schemaLocation` y `checkpointLocation` propios y estables para cada flujo (pueden ser la misma carpeta base).
* `inferColumnTypes` (o `schemaHints`) para no quedarte con todo en `STRING`.
* `mergeSchema` en la escritura si aceptas evolución de esquema; Jobs con reintentos para `addNewColumns`.
* Guardar `_metadata.file_name` y conservar `_rescued_data` en bronce.

### ❌ Malas prácticas

* Borrar el esquema guardado o el checkpoint para "arreglar" un fallo de evolución (reprocesa todo).
* Usar `COPY INTO` para millones de archivos.
* Ignorar `_rescued_data` (son datos que no llegaron a las columnas).

### 💡 Tips para el examen

* `format("cloudFiles")` + `cloudFiles.format` + `cloudFiles.schemaLocation`.
* JSON/CSV sin `inferColumnTypes` → todo `STRING`.
* `addNewColumns` (por defecto): falla, actualiza el esquema, y al reiniciar continúa.
* `rescue`: no falla, no evoluciona, todo a `_rescued_data`.
* En SQL: `STREAM read_files(...)` dentro de una streaming table.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Completa la llegada de pedidos

Simula la llegada de los días 10 al 14 y relanza `cargar_pedidos()`. ¿Cuántos pedidos hay en bronce?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El checkpoint sabe qué archivos ya se procesaron: solo se leen los 5 nuevos.
</details>""")
nb.code('''
llegan_archivos("pedidos", "pedidos_2025-01-1*.json")
cargar_pedidos()
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Pagos con `schemaHints`

Ingiere `pagos.csv` (separador `;`) con Auto Loader en `tabla("b07_pagos")`, con tipos inferidos pero forzando
`monto` como `STRING` (tiene coma decimal). Muestra los tipos.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Las opciones del lector CSV (`header`, `sep`) se combinan con las de Auto Loader. `schemaHints` gana a la inferencia
para las columnas que nombras.
</details>""")
nb.code('''
TP = tabla("b07_pagos")
spark.sql(f"DROP TABLE IF EXISTS {TP}")
llegan_archivos("pagos", "pagos.csv")
q = (spark.readStream.format("cloudFiles")
     .option("cloudFiles.format", "csv").option("header", "true").option("sep", ";")
     .option("cloudFiles.inferColumnTypes", "true")
     .option("cloudFiles.schemaHints", "monto STRING")
     .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/pagos")
     .load(f"{ENTRADA}/pagos")
     .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/pagos").trigger(availableNow=True).toTable(TP))
q.awaitTermination()
print(spark.table(TP).dtypes)
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Lotes de cambios (CDC)

Los cambios de clientes llegan en tres archivos. Ingiérelos uno a uno con Auto Loader en `tabla("b07_clientes_cdc")`
y muestra cuántas filas entraron en cada ejecución.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Cada ejecución procesa solo el archivo que acaba de llegar. Aplicar estos cambios (insertar, actualizar, borrar) a una
tabla de clientes es trabajo de `MERGE` o de `AUTO CDC` en los pipelines declarativos (Bloque 14).
</details>""")
nb.code('''
TCDC = tabla("b07_clientes_cdc")
spark.sql(f"DROP TABLE IF EXISTS {TCDC}")
for n in [1, 2, 3]:
    llegan_archivos("clientes_cdc", f"clientes_cdc_00{n}.csv")
    q = (spark.readStream.format("cloudFiles")
         .option("cloudFiles.format", "csv").option("header", "true")
         .option("cloudFiles.inferColumnTypes", "true")
         .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/clientes_cdc")
         .load(f"{ENTRADA}/clientes_cdc")
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/clientes_cdc")
         .trigger(availableNow=True).toTable(TCDC))
    q.awaitTermination()
    print(f"Lote {n}: {sum(filas_por_lote(q))} filas")
spark.table(TCDC).groupBy("operacion").count().orderBy("operacion").show()
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · `failOnNewColumns`

Repite la ingesta de eventos de la sección 5 con `schemaEvolutionMode = failOnNewColumns` y comprueba que, a
diferencia de `addNewColumns`, **relanzar no basta**.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Con `failOnNewColumns` el esquema guardado **no se actualiza**: la consulta falla una y otra vez hasta que alguien
decide qué hacer (dar el esquema nuevo con `schemaHints`, cambiar de modo, o usar otra `schemaLocation`). Es la opción
más estricta.
</details>""")
nb.code('''
TF = tabla("b07_eventos_estricto")
spark.sql(f"DROP TABLE IF EXISTS {TF}")
carpeta = f"{ENTRADA}/eventos_estricto"
llegan_archivos("eventos_web", "eventos_00[1-3].json", carpeta)


def cargar_estricto():
    q = (spark.readStream.format("cloudFiles").option("cloudFiles.format", "json")
         .option("cloudFiles.schemaLocation", f"{ESQUEMAS}/eventos_estricto")
         .option("cloudFiles.schemaEvolutionMode", "failOnNewColumns")
         .load(carpeta)
         .writeStream.option("checkpointLocation", f"{CHECKPOINTS}/eventos_estricto")
         .trigger(availableNow=True).toTable(TF))
    try:
        q.awaitTermination(); print("   ✅ terminó | filas:", spark.table(TF).count())
    except Exception as e:
        print("   ❌ falló:", str(e).splitlines()[0][:100])


cargar_estricto()
llegan_archivos("eventos_web", "eventos_00[4-5].json", carpeta)
cargar_estricto()
print("Relanzamos:"); cargar_estricto()
''')

nb.md("Limpieza: borramos las tablas y la carpeta de trabajo (con esquemas y checkpoints).")
nb.code('''
for t in [TB, TE, TR, TP, TCDC, TF]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas, esquemas y checkpoints del Bloque 7 eliminados")
''')

nb.md("""
## 12. Resumen

* Auto Loader = `readStream.format("cloudFiles")`: ingesta **incremental**, *exactly-once* y escalable de archivos.
* Opciones clave: `cloudFiles.format`, `cloudFiles.schemaLocation`, `checkpointLocation`, `availableNow`.
* Inferencia: muestra inicial guardada en `schemaLocation`; JSON/CSV → `STRING` salvo `inferColumnTypes`;
  `schemaHints` para fijar tipos.
* Evolución: `addNewColumns` (falla, actualiza, reinicia), `rescue`, `failOnNewColumns`, `none`; `mergeSchema` en la
  escritura.
* `_rescued_data` guarda lo que no encaja. En SQL: `STREAM read_files(...)` en una streaming table.
* Auto Loader escala más y ofrece más control de esquema que `COPY INTO`.

**Siguiente:** `B07_guia_teorica.pdf` → `B07_ejercicios.ipynb` → `B07_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
