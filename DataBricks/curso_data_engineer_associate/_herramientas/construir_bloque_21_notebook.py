"""Construye el notebook de teoría del Bloque 21 · Optimización."""
from pathlib import Path

from codigo_bloques import PREP_B21
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_21_optimizacion" / "B21_teoria_optimizacion.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 21 · Optimización: archivos, data skipping, liquid clustering y consultas

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender el problema de los **archivos pequeños** y resolverlo con `OPTIMIZE` y la optimización automática.
2. Ver cómo funciona el **data skipping** con las estadísticas de Delta.
3. Saber cuándo **particionar** (casi nunca) y por qué se reemplazó **Z-ORDER**.
4. Usar **liquid clustering**: `CLUSTER BY`, `CLUSTER BY AUTO`, cambio de claves y `OPTIMIZE`.
5. Conocer la **optimización predictiva** (`OPTIMIZE`, `VACUUM` y `ANALYZE` automáticos).
6. Reducir el **shuffle** y el **sesgo** en las consultas: filtros tempranos, *broadcast*, AQE y *salting*.

## 🧭 Relación con el examen

* Sección **6 · Troubleshooting, Monitoring and Optimization (10 %)**: liquid clustering y optimización predictiva
  (6.4), y las soluciones a lo diagnosticado en 6.3 (Bloque 20).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. ¿Dónde se va el tiempo?
3. Archivos pequeños y `OPTIMIZE`
4. Data skipping: estadísticas por archivo
5. Particionar: cuándo sí y cuándo no
6. Z-ORDER (el método anterior)
7. Liquid clustering
8. Optimización predictiva
9. Consultas: menos datos, menos shuffle, sin sesgo
10. `VACUUM`, `ANALYZE` y otras piezas
11. Buenas prácticas, malas prácticas y tips para el examen
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación define `ventas_df()` (120 000 ventas de 2025) y utilidades para **medir**: `crear_vacia` (tabla sin
optimizaciones automáticas, para controlar los archivos), `escribir_por_lotes` (un archivo por carga),
`archivos(tabla)` (número de archivos) y `candidatos(tabla, columna, desde, hasta)` (cuántos archivos tendría que
leer un filtro según el mínimo y el máximo de cada archivo).
""")
nb.code('PREFIJO = "b21"')
nb.code(PREP_B21)

# 2
nb.md(f"""
## 2. ¿Dónde se va el tiempo?

Una consulta sobre una tabla Delta gasta tiempo en{sup(1)}:

1. **Listar y abrir archivos**: miles de archivos pequeños cuestan más que pocos grandes.
2. **Leer bytes**: cuantos menos archivos y columnas se lean, mejor (*data skipping*, formato columnar).
3. **Mover datos** entre máquinas (*shuffle*) en `join`, `groupBy`, `distinct`, `orderBy`.
4. **Esperar a la tarea más lenta** (*skew*).

| Palanca | Herramienta |
|---|---|
| Menos archivos | `OPTIMIZE`, *optimized writes*, *auto compaction*, optimización predictiva |
| Saltar archivos | Estadísticas de Delta + **liquid clustering** (antes particiones y Z-ORDER) |
| Menos shuffle | Filtrar y seleccionar pronto, *broadcast join*, AQE |
| Sin sesgo | AQE *skew join*, *salting* |
| Cómputo | Serverless, Photon, tamaño adecuado |
""" + refs([(1, "Optimization recommendations on Databricks", DBX + "optimizations/")]))

# 3
nb.md(f"""
## 3. Archivos pequeños y `OPTIMIZE`

Cada escritura crea al menos un archivo. Una carga cada pocos minutos o un streaming con micro-lotes pequeños
llenan la tabla de archivos diminutos. Simulamos 30 cargas diarias:
""")
nb.code('''
PEQ = tabla("b21_ventas_pequenos")
crear_vacia(PEQ)
escribir_por_lotes(ventas_df().filter("fecha < '2025-01-31'"), PEQ, "fecha")
print("Archivos tras 30 cargas:", archivos(PEQ))
''')
nb.md(f"""
`OPTIMIZE` **compacta** los archivos pequeños en archivos grandes (objetivo por defecto ~1 GB, adaptado al tamaño
de la tabla){sup(2)}. Es una operación de mantenimiento: no cambia los datos, crea una nueva versión y los archivos
antiguos quedan para el *time travel* hasta que `VACUUM` los borra.
""" + refs([(2, "Optimize data file layout", DBX + "delta/optimize")]))
nb.code('''
spark.sql(f"OPTIMIZE {PEQ}")
print("Archivos tras OPTIMIZE:", archivos(PEQ))
h = spark.sql(f"DESCRIBE HISTORY {PEQ}").first()
print("Última operación:", h["operation"], "| archivos quitados:", h["operationMetrics"]["numRemovedFiles"],
      "| añadidos:", h["operationMetrics"]["numAddedFiles"])
print("Filas antes y después iguales:",
      spark.read.option("versionAsOf", h["version"] - 1).table(PEQ).count() == spark.table(PEQ).count())
''')
nb.md("""
Para no tener que acordarte de `OPTIMIZE`, existen dos propiedades (las desactivamos en las tablas del bloque para
ver el problema):

| Propiedad | Qué hace |
|---|---|
| `delta.autoOptimize.optimizeWrite` (*optimized writes*) | Antes de escribir, reorganiza los datos para escribir menos archivos y más grandes |
| `delta.autoOptimize.autoCompact` (*auto compaction*) | Después de escribir, compacta los archivos pequeños de la tabla |

En tablas gestionadas de Unity Catalog con **optimización predictiva** (sección 8), Databricks ejecuta `OPTIMIZE`
solo cuando hace falta.
""")

# 4
nb.md(f"""
## 4. Data skipping: estadísticas por archivo

Delta guarda en su registro, para cada archivo, el **mínimo**, el **máximo** y los **nulos** de las primeras **32
columnas**{sup(3)}. Con un filtro como `WHERE fecha = '2025-03-15'`, Delta descarta sin abrirlos los archivos cuyo
rango no incluye esa fecha. Por eso importa **cómo están ordenados los datos dentro de los archivos**.

Escribimos el mismo año de ventas de dos formas, en 12 archivos cada una:

* **Por mes**: cada archivo tiene un mes (como cargas mensuales).
* **Al azar**: cada archivo tiene ventas de todo el año.
""" + refs([(3, "Data skipping for Delta Lake", DBX + "delta/data-skipping")]))
nb.code('''
MES = tabla("b21_ventas_por_mes")
AZAR = tabla("b21_ventas_azar")
crear_vacia(MES)
escribir_por_lotes(ventas_df().withColumn("_mes", F.month("fecha")), MES, "_mes")
crear_vacia(AZAR)
escribir_por_lotes(ventas_df().withColumn("_lote", F.col("id_venta") % 12), AZAR, "_lote")
print("Archivos:", archivos(MES), archivos(AZAR))
for t in (MES, AZAR):
    print(t.split(".")[-1], "→ archivos a leer para el 15 de marzo:", candidatos(t, "fecha", "2025-03-15"),
          "| para id_cliente = 500:", candidatos(t, "id_cliente", 500))
''')
nb.md("""
Con los datos agrupados por fecha, un filtro de fecha lee **1** archivo de 12; al azar, los 12. Pero ninguno de
los dos ayuda a filtrar por cliente: los datos solo pueden estar "bien ordenados" para algunas columnas. Elegir esas
columnas (las de los filtros y joins más frecuentes) es la idea detrás de particiones, Z-ORDER y liquid clustering.

Detalles de las estadísticas:

* `delta.dataSkippingNumIndexedCols` (32 por defecto) o `delta.dataSkippingStatsColumns` eligen qué columnas tienen
  estadísticas: pon primero las columnas que filtras.
* Las columnas de texto largo (descripciones, JSON) no ayudan y encarecen las escrituras.
* `ANALYZE TABLE ... COMPUTE STATISTICS` calcula estadísticas para el **optimizador** de consultas (no son las de
  data skipping).
""")

# 5
nb.md(f"""
## 5. Particionar: cuándo sí y cuándo no

`PARTITIONED BY (col)` crea una carpeta por cada valor de la columna; un filtro por esa columna lee solo sus
carpetas (*partition pruning*). Recomendación de Databricks{sup(4)}: **no particionar** tablas de menos de 1 TB y,
si se hace, con columnas de **baja cardinalidad** y particiones de al menos 1 GB. Para todo lo demás, liquid
clustering.

Error típico: particionar por una columna con muchos valores.
""" + refs([(4, "When to partition tables on Databricks", DBX + "tables/partitions")]))
nb.code('''
PART = tabla("b21_ventas_part_cliente")
spark.sql(f"DROP TABLE IF EXISTS {PART}")
(ventas_df().coalesce(1).write.partitionBy("id_cliente").option("delta.autoOptimize.optimizeWrite", "false")
 .saveAsTable(PART))
n = archivos(PART)
print(f"Particiones: {spark.table(PART).select('id_cliente').distinct().count()} | archivos: {n} | "
      f"filas por archivo: {spark.table(PART).count() // n}")
''')
nb.md("""
¡1 000 archivos de 120 filas! Cada consulta que no filtre por cliente tiene que abrir los 1 000. Además, la
partición es **rígida**: cambiarla obliga a reescribir toda la tabla. Particionar por fecha en una tabla enorme
con cargas diarias sí puede tener sentido (y facilita borrar o reemplazar días completos).
""")

# 6
nb.md(f"""
## 6. Z-ORDER (el método anterior)

`OPTIMIZE tabla ZORDER BY (col1, col2)` reescribe los archivos ordenándolos por una **curva Z** que mantiene
cercanos los valores de varias columnas a la vez, mejorando el data skipping en ellas{sup(5)}. Limitaciones: no es
**incremental** (reescribe mucho en cada ejecución), hay que lanzarlo a mano y no se combina con liquid clustering.
Hoy Databricks recomienda **liquid clustering** para tablas nuevas.
""" + refs([(5, "Data skipping with Z-order indexes", DBX + "delta/data-skipping#zorder")]))
nb.code('''
spark.sql(f"OPTIMIZE {AZAR} ZORDER BY (id_cliente)")
h = spark.sql(f"DESCRIBE HISTORY {AZAR}").first()
print(h["operation"], h["operationParameters"]["zOrderBy"], "| archivos ahora:", archivos(AZAR))
''')

# 7
nb.md(f"""
## 7. Liquid clustering

**Liquid clustering** reemplaza a las particiones y a Z-ORDER{sup(6)}. Agrupa los datos por las **claves de
clustering** de forma **incremental**: `OPTIMIZE` solo reorganiza lo que no está agrupado todavía.

```sql
CREATE TABLE ventas (...) CLUSTER BY (id_cliente, fecha);   -- hasta 4 columnas
CREATE TABLE ventas (...) CLUSTER BY AUTO;                  -- Databricks elige las claves (optimización predictiva)
ALTER TABLE ventas CLUSTER BY (fecha);                      -- cambiar claves SIN reescribir la tabla
ALTER TABLE ventas CLUSTER BY NONE;                         -- quitar el clustering
OPTIMIZE ventas;                                            -- agrupa lo nuevo (incremental)
OPTIMIZE ventas FULL;                                       -- reagrupa todo (p. ej., tras cambiar las claves)
```

| | Particiones | Z-ORDER | Liquid clustering |
|---|---|---|---|
| Cambiar columnas | Reescribir la tabla | Siguiente `OPTIMIZE` | `ALTER TABLE ... CLUSTER BY` |
| Columnas con muchos valores | ❌ | ✅ | ✅ |
| Incremental | — | ❌ | ✅ |
| Combinable con los otros | — | No con liquid | No con particiones ni Z-ORDER |

Buenas claves: las columnas de los **filtros** más frecuentes (y de los joins), también de alta cardinalidad.
Con `CLUSTER BY AUTO`, Databricks las elige mirando las consultas reales (requiere optimización predictiva).
""" + refs([(6, "Use liquid clustering for tables", DBX + "delta/clustering")]))
nb.code('''
LIQ = tabla("b21_ventas_liquid")
crear_vacia(LIQ, "CLUSTER BY (id_cliente)")
escribir_por_lotes(ventas_df().withColumn("_lote", F.col("id_venta") % 8), LIQ, "_lote")
d = spark.sql(f"DESCRIBE DETAIL {LIQ}").first()
print("Claves:", d["clusteringColumns"], "| archivos:", d["numFiles"],
      "| archivos a leer para id_cliente = 500:", candidatos(LIQ, "id_cliente", 500))
spark.sql(f"OPTIMIZE {LIQ}")
print("Tras OPTIMIZE → archivos:", archivos(LIQ), "| a leer para id_cliente = 500:", candidatos(LIQ, "id_cliente", 500))
''')
nb.md("""
Con solo 120 000 filas, `OPTIMIZE` deja **un** archivo (el tamaño objetivo es mucho mayor), así que no se aprecia
el agrupamiento; en una tabla de cientos de GB, los archivos resultantes cubrirían rangos de clientes distintos y
un filtro por cliente leería solo unos pocos. Cambiar las claves no reescribe nada:
""")
nb.code('''
spark.sql(f"ALTER TABLE {LIQ} CLUSTER BY (fecha, canal)")
print("Claves nuevas:", spark.sql(f"DESCRIBE DETAIL {LIQ}").first()["clusteringColumns"])
spark.sql(f"OPTIMIZE {LIQ} FULL")   # reagrupa todo con las claves nuevas
print(spark.sql(f"DESCRIBE HISTORY {LIQ}").select("version", "operation").limit(3).collect())
''')

# 8
nb.md(f"""
## 8. Optimización predictiva

La **optimización predictiva**{sup(7)} hace que Databricks ejecute automáticamente, cuando le conviene a cada tabla
gestionada de Unity Catalog:

* `OPTIMIZE` (compactación y clustering, incluido elegir claves con `CLUSTER BY AUTO`),
* `VACUUM` (borrar archivos que ya no usa ninguna versión retenida),
* `ANALYZE` (estadísticas para el optimizador).

Características:

* Solo tablas **gestionadas** de Unity Catalog (no externas).
* Se activa o desactiva por cuenta, **catálogo** o **esquema** (los hijos heredan):

```sql
ALTER CATALOG ventas ENABLE PREDICTIVE OPTIMIZATION;
ALTER SCHEMA ventas.bronce DISABLE PREDICTIVE OPTIMIZATION;
ALTER SCHEMA ventas.plata INHERIT PREDICTIVE OPTIMIZATION;
```

* Sus operaciones quedan en `system.storage.predictive_optimization_operations_history`.
* Ejecuta con cómputo serverless (se factura aparte); en cuentas nuevas viene activada por defecto.
""" + refs([(7, "Predictive optimization for Unity Catalog managed tables", DBX + "optimizations/predictive-optimization")]))
nb.code('''
if EN_DATABRICKS:
    try:
        spark.sql(f"DESCRIBE SCHEMA EXTENDED {CATALOGO}.{ESQUEMA}").show(truncate=False)
    except Exception as e:
        print(type(e).__name__)
else:
    print("En Databricks, DESCRIBE SCHEMA EXTENDED muestra si la optimización predictiva está activada.")
''')

# 9
nb.md(f"""
## 9. Consultas: menos datos, menos shuffle, sin sesgo

| Técnica | Ejemplo | Efecto |
|---|---|---|
| Filtrar y seleccionar pronto | `.filter(...).select(cols)` antes del join | Menos bytes leídos y movidos |
| *Broadcast join* | `F.broadcast(dim)` o `/*+ BROADCAST(d) */` | La tabla grande no se mueve |
| AQE (*Adaptive Query Execution*) | Activo por defecto | Junta particiones pequeñas, divide las sesgadas, cambia a broadcast si una tabla resulta pequeña |
| *Salting* | Clave + número aleatorio para la clave caliente | Reparte el sesgo |
| Funciones nativas | `F.upper` en vez de una UDF de Python | Sin serializar a Python; Photon las acelera |
| Evitar `collect()` / `toPandas()` | `limit`, agregar antes | Sin OOM en el driver |

Sobre la caché: en serverless no existen `df.cache()` ni `CACHE TABLE`; Databricks usa automáticamente la **caché de
disco** de los archivos leídos{sup(8)}. En el cómputo clásico, `cache()` sirve si reutilizas el mismo DataFrame
varias veces.

Veamos el **broadcast** en el plan (Bloque 20): la tabla grande ya no se reparte por la clave del join.
""" + refs([(8, "Optimize performance with caching", DBX + "optimizations/disk-cache")]))
nb.code('''
import contextlib, io

def plan(df):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        df.explain()
    return salida.getvalue()

clientes = spark.range(1, 1001).withColumnRenamed("id", "id_cliente").withColumn("segmento", F.col("id_cliente") % 5)
ventas = spark.table(MES)
con_broadcast = ventas.join(F.broadcast(clientes), "id_cliente").groupBy("segmento").agg(F.sum("monto"))
print("BroadcastHashJoin en el plan:", "BroadcastHashJoin" in plan(con_broadcast))
print("Filtrar pronto también reduce lo leído:",
      candidatos(MES, "fecha", "2025-06-01", "2025-06-30"), "de", archivos(MES), "archivos para junio")
''')

# 10
nb.md(f"""
## 10. `VACUUM`, `ANALYZE` y otras piezas

* `VACUUM tabla [RETAIN n HOURS]`: borra los archivos que ya no pertenecen a ninguna versión dentro del periodo de
  retención (**7 días** por defecto). Libera almacenamiento, pero limita el *time travel* a ese periodo{sup(9)}.
* `ANALYZE TABLE tabla COMPUTE STATISTICS [FOR ALL COLUMNS]`: estadísticas para que el optimizador elija bien el
  plan (p. ej., cuándo hacer broadcast).
* **Deletion vectors**: `DELETE`, `UPDATE` y `MERGE` marcan filas borradas sin reescribir el archivo; `OPTIMIZE`
  (o la optimización predictiva) las aplica después.
* **Photon**: motor vectorizado de Databricks, activo en serverless.
""" + refs([(9, "Remove unused data files with vacuum", DBX + "delta/vacuum")]))
nb.code('''
if EN_DATABRICKS:   # Delta Lake de código abierto (local) no admite ANALYZE sobre tablas Delta
    spark.sql(f"ANALYZE TABLE {MES} COMPUTE STATISTICS FOR ALL COLUMNS")
    print("Estadísticas calculadas para el optimizador.")
print("VACUUM con la retención por defecto (no borra archivos de los últimos 7 días):")
spark.sql(f"VACUUM {PEQ}")
print("Versiones disponibles para time travel:", spark.sql(f"DESCRIBE HISTORY {PEQ}").count())
''')

# 11
nb.md("""
## 11. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Tablas gestionadas con optimización predictiva y liquid clustering (`CLUSTER BY AUTO` o claves de filtro).
* Columnas de filtro al principio del esquema (estadísticas).
* Filtrar y seleccionar antes de los joins; broadcast de dimensiones pequeñas.
* Medir antes de optimizar (Query Profile, Bloque 20).

**❌ Malas prácticas**

* Particionar tablas pequeñas o por columnas de alta cardinalidad.
* Mezclar particiones, Z-ORDER y liquid clustering.
* `VACUUM ... RETAIN 0 HOURS` en producción (rompe el time travel y lecturas en curso).
* UDF de Python para lo que hace una función nativa.

**🎯 Tips para el examen**

* Muchos archivos pequeños → `OPTIMIZE`, *optimized writes*, *auto compaction*.
* Liquid clustering: `CLUSTER BY` (hasta 4 columnas), `AUTO`, `ALTER ... CLUSTER BY` sin reescribir, `OPTIMIZE`
  incremental, `OPTIMIZE FULL`.
* Optimización predictiva: `OPTIMIZE` + `VACUUM` + `ANALYZE` automáticos, solo tablas **gestionadas** de UC, se
  hereda de catálogo y esquema.
* Particionar: solo > 1 TB y baja cardinalidad. Z-ORDER: método anterior, no incremental.
* Skew → AQE / salting; shuffle → broadcast / filtrar antes; spill → menos sesgo, más particiones.
""")

# 12
nb.md("""
## 12. Ejercicios con soluciones explicadas

### 🟡 Ejercicio 1 (medio) · ¿Cuántos archivos lee?

En la tabla por mes, ¿cuántos archivos lee un filtro del 20 de febrero al 10 de marzo? ¿Y en la tabla al azar?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El rango cruza dos meses: 2 archivos de la tabla por mes. En la tabla al azar, tras el Z-ORDER por cliente, todo
quedó en un archivo (los datos son pocos), así que se lee ese único archivo entero.
</details>""")
nb.code('''
print(candidatos(MES, "fecha", "2025-02-20", "2025-03-10"), candidatos(AZAR, "fecha", "2025-02-20", "2025-03-10"))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Compactar

Añade 10 cargas pequeñas más (un día cada una, de febrero) a la tabla de archivos pequeños. ¿Cuántos archivos tiene?
Compáctala.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

1 archivo (del OPTIMIZE anterior) + 10 nuevos = 11. Tras `OPTIMIZE`, 1. `OPTIMIZE` solo toca los archivos que lo
necesitan: si la tabla ya estuviera compactada, no haría nada.
</details>""")
nb.code('''
escribir_por_lotes(ventas_df().filter("fecha BETWEEN '2025-02-01' AND '2025-02-10'"), PEQ, "fecha")
print("Antes:", archivos(PEQ))
spark.sql(f"OPTIMIZE {PEQ}")
print("Después:", archivos(PEQ))
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Migrar de particiones a liquid clustering

La tabla particionada por cliente tiene 1 000 archivos. Crea una copia con liquid clustering por `id_cliente` y
compara el número de archivos.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Se crea una tabla nueva con `CLUSTER BY` (CTAS) y se optimiza. Las particiones no se pueden convertir directamente
en clustering: hay que reescribir (una sola vez). Después, cambiar de claves ya no exige reescribir.
</details>""")
nb.code('''
LIQ2 = tabla("b21_ventas_liquid_cliente")
spark.sql(f"DROP TABLE IF EXISTS {LIQ2}")
spark.sql(f"CREATE TABLE {LIQ2} CLUSTER BY (id_cliente) AS SELECT * FROM {PART}")
spark.sql(f"OPTIMIZE {LIQ2}")
print("Particionada:", archivos(PART), "archivos | liquid:", archivos(LIQ2), "archivos | claves:",
      spark.sql(f"DESCRIBE DETAIL {LIQ2}").first()["clusteringColumns"])
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Elegir claves de clustering

Estas son las consultas más frecuentes sobre `ventas` (1,5 TB, crece cada día):

1. `WHERE fecha BETWEEN ...` (todos los tableros)
2. `WHERE id_cliente = ?` (la app de atención al cliente)
3. `GROUP BY canal` (3 valores)
4. `WHERE monto > ?` (rara vez)

¿Qué configuración propones?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`CLUSTER BY (fecha, id_cliente)`: son las columnas de los filtros frecuentes. `canal` tiene solo 3 valores y se usa
para agrupar (no filtra); `monto` es raro. Con optimización predictiva, `CLUSTER BY AUTO` llegaría a algo
parecido observando las consultas. No conviene particionar por `id_cliente` (alta cardinalidad).
</details>""")
nb.code('''
print("CREATE TABLE ventas (...) CLUSTER BY (fecha, id_cliente);  -- o CLUSTER BY AUTO")
''')

nb.md("Limpieza:")
nb.code('''
for t in (PEQ, MES, AZAR, PART, LIQ, LIQ2):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas del bloque eliminadas")
''')

nb.md("""
## 13. Resumen

* Archivos pequeños → `OPTIMIZE`, *optimized writes*, *auto compaction*.
* Data skipping: mínimo y máximo por archivo en las primeras 32 columnas; depende de cómo se agrupan los datos.
* Particiones solo para tablas enormes y columnas de baja cardinalidad; Z-ORDER es el método anterior.
* Liquid clustering: `CLUSTER BY` / `AUTO`, claves cambiables, `OPTIMIZE` incremental, `OPTIMIZE FULL`.
* Optimización predictiva: `OPTIMIZE`, `VACUUM` y `ANALYZE` automáticos en tablas gestionadas de UC.
* Consultas: filtrar pronto, broadcast, AQE, salting, funciones nativas.

**Siguiente:** `B21_guia_teorica.pdf` → `B21_ejercicios.ipynb` → `B21_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
