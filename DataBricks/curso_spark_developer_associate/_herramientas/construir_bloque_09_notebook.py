"""Construye el notebook de teoría del Bloque 9 · Funciones de Spark SQL."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_09_funciones_sql" / "B09_teoria_funciones_sql.ipynb"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.functions."
SQLREF = "https://spark.apache.org/docs/latest/api/sql/index.html"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 9 · Funciones de Spark SQL

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere los Bloques 4 a 6)
**Tiempo estimado:** 4-5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Encontrar y usar las **funciones integradas** (`pyspark.sql.functions`) en lugar de escribir UDF.
2. Manipular **texto**: concatenar, cortar, limpiar, rellenar y usar **expresiones regulares**.
3. Trabajar con **fechas y horas**: convertir, formatear, extraer partes, sumar y restar, truncar, zonas horarias.
4. Usar funciones **matemáticas** y de **nulos** (`round` frente a `bround`, `coalesce`, `nullif`, `nvl`).
5. Transformar **arrays** con funciones de orden superior (`transform`, `filter`, `exists`, `aggregate`).
6. Manejar **maps** y **structs** (`create_map`, `map_keys`, `withField`).
7. Leer y generar **JSON** dentro de columnas (`from_json`, `to_json`, `get_json_object`, `schema_of_json`).

Cubre **Using Spark SQL (20 %)** y **Developing Apache Spark DataFrame/DataSet API Applications (30 %)**.

## 📚 Contenido

1. Preparación del entorno
2. Dónde están las funciones (y por qué evitar UDF)
3. Funciones de texto
4. Expresiones regulares
5. Fechas y horas: convertir y formatear
6. Fechas y horas: extraer, sumar y truncar
7. Matemáticas y nulos
8. Arrays y funciones de orden superior
9. Maps y structs
10. JSON en columnas
11. Buenas prácticas, malas prácticas y tips
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
from pyspark.sql import functions as F

ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
print("Zona horaria de la sesión:", spark.conf.get("spark.sql.session.timeZone"))
''')

nb.md(f"""
## 2. Dónde están las funciones (y por qué evitar UDF)

Spark trae **cientos** de funciones integradas{sup(1)}. Se usan de tres formas equivalentes:

```python
from pyspark.sql import functions as F
df.select(F.upper("nombre"))                 # API de Python
df.selectExpr("upper(nombre)")               # expresión SQL
spark.sql("SELECT upper(nombre) FROM t")     # SQL completo
```

Las funciones integradas se ejecutan dentro de la JVM (o de Photon), las optimiza **Catalyst** y no requieren
mover datos a Python. Una **UDF** de Python es una caja negra para el optimizador y obliga a serializar cada fila
(Bloque 12). Regla de oro: **busca primero una función integrada**.

> 💡 Algunas funciones solo existen en SQL o aparecieron en `pyspark.sql.functions` en versiones recientes. Si no
> encuentras la versión de Python, `F.expr("funcion(...)")` siempre funciona.
""" + refs([(1, "Spark SQL, Built-in Functions", SQLREF)]))

nb.md(f"""
## 3. Funciones de texto

| Función | Ejemplo | Resultado |
|---|---|---|
| `concat` | `concat('a', null, 'b')` | `null` (¡un nulo anula todo!) |
| `concat_ws` | `concat_ws('-', 'a', null, 'b')` | `a-b` (ignora nulos) |
| `substring(col, pos, len)` | `substring('Spark', 2, 3)` | `par` (posición desde **1**) |
| `split` | `split('a,b,,c', ',')` | `['a', 'b', '', 'c']` (array) |
| `upper`, `lower`, `initcap` | `initcap('hola MUNDO')` | `Hola Mundo` |
| `trim`, `ltrim`, `rtrim` | `trim('  x ')` | `x` |
| `lpad`, `rpad` | `lpad('7', 3, '0')` | `007` |
| `length` | `length('Spark')` | `5` |
| `instr`, `locate` | `instr('Spark', 'a')` | `3` (0 si no aparece) |
| `translate` | `translate('abc', 'ab', 'xy')` | `xyc` (carácter a carácter) |
| `format_string`, `format_number` | `format_number(1234567.891, 2)` | `1,234,567.89` |

Ver `pyspark.sql.functions`{sup(2)}.
""" + refs([(2, "PySpark API: functions", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/functions.html")]))
nb.code('''
(clientes.select(
    "nombre", "apellido",
    F.concat_ws(" ", "nombre", F.upper("apellido")).alias("nombre_completo"),
    F.substring("email", 1, 5).alias("inicio_email"),
    F.split("email", "@").getItem(1).alias("dominio"),
    F.length("nombre").alias("largo"),
    F.lpad(F.col("id_cliente").cast("string"), 6, "0").alias("codigo"))
 .show(5, truncate=False))

# concat frente a concat_ws con nulos (hay clientes sin email)
(clientes.filter(F.col("email").isNull())
         .select(F.concat("nombre", F.lit(" <"), "email", F.lit(">")).alias("concat"),
                 F.concat_ws(" ", "nombre", "email").alias("concat_ws"))
         .show(3))
''')

nb.md(f"""
## 4. Expresiones regulares

* `rlike(patron)`: filtro booleano.
* `regexp_extract(col, patron, grupo)`: devuelve el grupo indicado (0 = todo el texto que coincide). Si no hay
  coincidencia devuelve **cadena vacía**, no `null`.
* `regexp_replace(col, patron, reemplazo)`: reemplaza todas las coincidencias.

Spark usa la sintaxis de expresiones regulares de **Java**{sup(3)}. En Python usa cadenas *raw* (`r"\\d+"`) para no
duplicar las barras.
""" + refs([(3, "Java Pattern (sintaxis de regex)", "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/regex/Pattern.html")]))
nb.code('''
codigos = spark.createDataFrame([("pedido-2025-001",), ("PEDIDO-2024-117",), ("sin código",)], "texto STRING")
codigos.select(
    "texto",
    F.regexp_extract("texto", r"(\\d{4})-(\\d{3})", 1).alias("anio"),
    F.regexp_extract("texto", r"(\\d{4})-(\\d{3})", 2).alias("numero"),
    F.regexp_replace("texto", r"\\d", "#").alias("enmascarado"),
    F.col("texto").rlike(r"(?i)^pedido").alias("empieza_por_pedido")).show(truncate=False)

# Dominio del email con regex y validación simple
(clientes.select("email", F.regexp_extract("email", r"@(.+)$", 1).alias("dominio"))
         .groupBy("dominio").count().show())
''')

nb.md(f"""
## 5. Fechas y horas: convertir y formatear

| Tipo | Ejemplo | Contiene |
|---|---|---|
| `DATE` | `2025-01-15` | Año, mes, día |
| `TIMESTAMP` | `2025-01-15 10:30:00` | Fecha + hora, en la zona horaria de la sesión |

* `to_date(col, formato)` y `to_timestamp(col, formato)`: de texto a fecha. Sin formato esperan ISO
  (`yyyy-MM-dd`, `yyyy-MM-dd HH:mm:ss`).
* `date_format(col, formato)`: de fecha a **texto**.
* Patrones{sup(4)}: `yyyy` año, `MM` mes, `dd` día, `HH` hora 0-23, `mm` **minutos**, `ss` segundos, `EEEE` día de
  la semana, `MMM` mes abreviado.

> ⚠️ **Modo ANSI (Spark 4):** `to_date('2025-13-01')` **lanza un error**. Para datos sucios usa
> `try_to_timestamp` o `F.try_to_date` (o `try_cast`), que devuelven `null`.

> 📝 **Examen:** `MM` es mes y `mm` son minutos. Confundirlos es un error clásico.

> 💡 Los nombres de días y meses (`EEEE`, `MMMM`) salen en **inglés**: Spark usa una configuración regional fija.
""" + refs([(4, "Spark SQL: Datetime Patterns", "https://spark.apache.org/docs/latest/sql-ref-datetime-pattern.html")]))
nb.code('''
fechas = spark.createDataFrame([("15/01/2025 08:05",), ("31/12/2024 23:59",), ("32/01/2025 10:00",)], "texto STRING")
(fechas.select(
    "texto",
    F.expr("try_to_timestamp(texto, 'dd/MM/yyyy HH:mm')").alias("ts"))
 .withColumn("solo_fecha", F.to_date("ts"))
 .withColumn("bonito", F.date_format("ts", "EEEE d 'de' MMMM yyyy, HH:mm"))
 .show(truncate=False))

try:
    spark.sql("SELECT to_date('2025-13-01') AS f").collect()
except Exception as e:
    print("to_date con mes 13 en modo ANSI → error:", type(e).__name__)

# En nuestros datos fecha_hora llega como texto o timestamp según la lectura: lo normalizamos
v = ventas.withColumn("ts", F.to_timestamp("fecha_hora"))
v.select("fecha_hora", "ts").printSchema()
''')

nb.md(f"""
## 6. Fechas y horas: extraer, sumar y truncar

| Función | Ejemplo | Resultado |
|---|---|---|
| `year`, `month`, `dayofmonth`, `hour`, `minute` | `month('2025-01-15')` | `1` |
| `dayofweek` | `dayofweek('2025-01-15')` (miércoles) | `4` (1 = **domingo**) |
| `weekday` | `weekday('2025-01-15')` | `2` (0 = **lunes**) |
| `date_add`, `date_sub` | `date_add('2025-01-31', 1)` | `2025-02-01` |
| `add_months` | `add_months('2025-01-31', 1)` | `2025-02-28` (ajusta al último día) |
| `datediff(fin, inicio)` | `datediff('2025-03-01', '2025-02-01')` | `28` días |
| `months_between(fin, inicio)` | `months_between('2025-03-31', '2025-01-31')` | `2.0` |
| `trunc(fecha, 'year'/'month')` | `trunc('2025-05-20', 'year')` | `2025-01-01` (DATE) |
| `date_trunc('month', ts)` | | `2025-01-01 00:00:00` (TIMESTAMP) |
| `last_day` | `last_day('2024-02-10')` | `2024-02-29` |
| `unix_timestamp`, `from_unixtime` | `from_unixtime(0)` | `1970-01-01 00:00:00` (UTC) |
| `from_utc_timestamp(ts, zona)` | | Convierte de UTC a la zona indicada |

Ver la referencia de funciones de fecha{sup(5)}.

> 📝 **Examen:** ojo al **orden** de argumentos: `datediff(fin, inicio)` y `trunc(fecha, formato)`, pero
> `date_trunc(formato, ts)`.
""" + refs([(5, "Spark SQL: Datetime functions", SQLREF + "#date_add")]))
nb.code('''
(v.select("ts",
          F.year("ts").alias("anio"), F.month("ts").alias("mes"), F.dayofweek("ts").alias("dia_semana"),
          F.date_format("ts", "E").alias("dia_txt"),
          F.date_trunc("month", "ts").alias("inicio_mes"),
          F.last_day("ts").alias("fin_mes"),
          F.datediff(F.lit("2026-01-01"), "ts").alias("dias_hasta_2026"))
  .show(4, truncate=False))

# Ventas por día de la semana (1 = domingo ... 7 = sábado)
v.groupBy(F.dayofweek("ts").alias("dia"), F.date_format("ts", "E").alias("nombre")).count().orderBy("dia").show()

# Antigüedad de los clientes en meses
(clientes.select("id_cliente", "fecha_registro",
                 F.round(F.months_between(F.lit("2026-01-01"), "fecha_registro"), 1).alias("meses"))
         .orderBy(F.desc("meses")).show(3))

# Zonas horarias: la misma hora UTC vista en Bogotá y Madrid
spark.sql("""SELECT timestamp'2025-01-15 12:00:00' AS utc,
                    from_utc_timestamp(timestamp'2025-01-15 12:00:00', 'America/Bogota') AS bogota,
                    from_utc_timestamp(timestamp'2025-01-15 12:00:00', 'Europe/Madrid') AS madrid""").show()
''')

nb.md(f"""
## 7. Matemáticas y nulos

| Función | Ejemplo | Resultado |
|---|---|---|
| `round(x, d)` | `round(2.5)` | `3` (redondeo HALF_UP) |
| `bround(x, d)` | `bround(2.5)` | `2` (redondeo del banquero, HALF_EVEN) |
| `ceil`, `floor` | `ceil(2.1)` | `3` |
| `abs`, `pow`, `sqrt`, `exp`, `log` | `pow(2, 10)` | `1024.0` |
| `greatest`, `least` | `greatest(1, null, 3)` | `3` (ignora nulos) |
| `coalesce(a, b, ...)` | `coalesce(null, 3)` | Primer valor no nulo |
| `nvl(a, b)` / `ifnull` | `nvl(null, 3)` | `3` |
| `nullif(a, b)` | `nullif(5, 5)` | `null` si son iguales |
| `try_divide`, `try_add` | `try_divide(1, 0)` | `null` en lugar de error |

Ver `bround`{sup(6)}.
""" + refs([(6, "PySpark API: functions.bround", API + "bround.html")]))
nb.code('''
nums = spark.createDataFrame([(2.5,), (3.5,), (-2.5,), (2.345,)], "x DOUBLE")
nums.select("x", F.round("x").alias("round"), F.bround("x").alias("bround"),
            F.round("x", 2).alias("round_2"), F.ceil("x").alias("ceil"), F.floor("x").alias("floor")).show()

(ventas.select("precio_unitario", "descuento",
               F.nullif("descuento", F.lit(0.0)).alias("descuento_o_null"),
               F.coalesce(F.nullif("descuento", F.lit(0.0)), F.lit(-1.0)).alias("marcado"))
       .show(4))
''')

nb.md(f"""
## 8. Arrays y funciones de orden superior

Funciones básicas: `array`, `size`, `array_contains`, `array_distinct`, `sort_array`, `array_join`, `slice`,
`element_at` (posición desde **1**; negativa cuenta desde el final), `array_union`, `array_intersect`,
`array_except`, `flatten`, `arrays_zip`, `sequence`, `explode` / `explode_outer` / `posexplode`.

Las **funciones de orden superior** reciben una **lambda** y trabajan dentro del array sin explotarlo{sup(7)}:

| Función | Qué hace | Ejemplo |
|---|---|---|
| `transform(arr, f)` | Aplica `f` a cada elemento | `transform(precios, x -> x * 1.19)` |
| `filter(arr, f)` | Conserva los que cumplen | `filter(etiquetas, e -> e != 'eco')` |
| `exists(arr, f)` / `forall` | ¿Alguno / todos cumplen? | `exists(etiquetas, e -> e = 'popular')` |
| `aggregate(arr, inicio, f)` | Reduce a un valor | `aggregate(arr, 0, (acc, x) -> acc + x)` |

> 💡 `size(null)` devuelve `null` en Spark 4 con ANSI activo (en Spark 3 devolvía `-1`). `size([])` es `0`.
""" + refs([(7, "PySpark API: functions.transform", API + "transform.html")]))
nb.code('''
(productos.select(
    "nombre", "etiquetas",
    F.size("etiquetas").alias("n"),
    F.array_contains("etiquetas", "popular").alias("es_popular"),
    F.transform("etiquetas", lambda e: F.upper(e)).alias("mayus"),
    F.filter("etiquetas", lambda e: e != "eco").alias("sin_eco"),
    F.exists("etiquetas", lambda e: e.startswith("p")).alias("alguna_p"),
    F.array_join(F.sort_array("etiquetas"), " | ").alias("texto"))
 .show(6, truncate=False))

# aggregate: suma de los elementos de un array
spark.range(1).select(F.aggregate(F.array(F.lit(1), F.lit(2), F.lit(3)), F.lit(0), lambda acc, x: acc + x).alias("suma")).show()

# Etiquetas distintas de todo el catálogo SIN explode: collect_set + flatten + array_distinct
productos.agg(F.array_distinct(F.flatten(F.collect_list("etiquetas"))).alias("todas")).show(truncate=False)
''')

nb.md(f"""
## 9. Maps y structs

* **Map** (clave → valor): `create_map`, `map_from_arrays`, `map_keys`, `map_values`, `element_at(m, clave)` o
  `m[clave]`, `map_concat`, `explode` (devuelve `key` y `value`).
* **Struct** (registro con campos): `struct(...)`, `named_struct`, acceso con `col.campo` o `col["campo"]`,
  `withField` / `dropFields` para modificar un campo sin reconstruir el struct{sup(8)}.

> ⚠️ El **orden de las claves** dentro de un map no está garantizado (puede cambiar de una fila a otra o entre
> ejecuciones). Si necesitas un orden, usa `array_sort(map_keys(m))`.
""" + refs([(8, "PySpark API: Column.withField", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.Column.withField.html")]))
nb.code('''
# Map: métricas por canal en una sola columna
por_canal = (ventas.groupBy("id_cliente", "canal").agg(F.sum("cantidad").alias("u"))
                   .groupBy("id_cliente").agg(F.map_from_entries(F.collect_list(F.struct("canal", "u"))).alias("unidades")))
por_canal.orderBy("id_cliente").show(3, truncate=False)
(por_canal.select("id_cliente", F.element_at("unidades", "web").alias("web"),
                  F.map_keys("unidades").alias("canales")).orderBy("id_cliente").show(3, truncate=False))
por_canal.select("id_cliente", F.explode("unidades")).orderBy("id_cliente", "key").show(4)

# Struct: leer y modificar un campo anidado
productos.select("nombre", "proveedor.nombre", F.col("proveedor")["pais"].alias("pais")).show(3)
(productos.withColumn("proveedor", F.col("proveedor").withField("pais", F.upper("proveedor.pais")))
          .select("nombre", "proveedor").show(3, truncate=False))
''')

nb.md(f"""
## 10. JSON en columnas

Muchas fuentes (APIs, Kafka) entregan **una columna de texto con JSON**:

| Función | Uso |
|---|---|
| `from_json(col, esquema)` | Texto JSON → struct/map/array (con esquema) |
| `to_json(col)` | struct/map/array → texto JSON |
| `get_json_object(col, '$.a.b')` | Extrae un valor con una ruta JSONPath (devuelve texto) |
| `json_tuple(col, 'a', 'b')` | Extrae varios campos de primer nivel |
| `schema_of_json('{{...}}')` | Deduce el esquema DDL a partir de un ejemplo |

Ver `from_json`{sup(9)}. Si el JSON es inválido, en modo PERMISSIVE `from_json` devuelve un struct con **todos
los campos nulos** (no un `null`): para descartarlos, filtra por un campo obligatorio.
""" + refs([(9, "PySpark API: functions.from_json", API + "from_json.html")]))
nb.code('''
eventos = spark.createDataFrame([
    ('{"usuario": "ana", "accion": "compra", "detalle": {"monto": 120.5, "items": 3}}',),
    ('{"usuario": "luis", "accion": "visita", "detalle": {"monto": 0, "items": 0}}',),
    ('{esto no es json}',)], "json STRING")

esquema = "usuario STRING, accion STRING, detalle STRUCT<monto: DOUBLE, items: INT>"
parseado = eventos.select(F.from_json("json", esquema).alias("e"))
parseado.select("e.usuario", "e.accion", "e.detalle.monto").show()

eventos.select(F.get_json_object("json", "$.detalle.items").alias("items")).show()
print(spark.range(1).select(F.schema_of_json(F.lit(eventos.first()["json"]))).first()[0])

# Y de vuelta a JSON
parseado.filter(F.col("e.usuario").isNotNull()).select(F.to_json("e.detalle").alias("detalle_json")).show(truncate=False)
''')

nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Busca una **función integrada** antes de escribir una UDF.
* Convierte texto a `DATE`/`TIMESTAMP` **al principio** del pipeline, con el formato explícito.
* Usa `try_to_timestamp`, `try_cast`, `try_divide` con datos sucios en modo ANSI.
* Usa funciones de orden superior en lugar de `explode` + `groupBy` + `collect_list`.
* Declara el **esquema** en `from_json`.

### ❌ Malas prácticas

* `concat` con columnas que pueden ser nulas (todo el resultado se vuelve nulo).
* Comparar fechas como texto en formatos no ISO (`'15/01/2025' > '02/02/2024'` compara caracteres).
* Confundir `MM` (mes) con `mm` (minutos).
* Parsear JSON con `regexp_extract`.

### 💡 Tips para el examen

* Posiciones desde **1**: `substring`, `instr`, `element_at`, `slice`.
* `dayofweek`: 1 = domingo. `weekday`: 0 = lunes.
* `round` (HALF_UP) frente a `bround` (HALF_EVEN).
* `datediff(fin, inicio)`; `add_months` ajusta al fin de mes.
* `regexp_extract` sin coincidencia → cadena vacía.
* `get_json_object` devuelve texto; `from_json` necesita esquema.
""")

nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Usuario del email

Crea `usuario` con la parte del email anterior a `@`, en minúsculas, y `iniciales` con la primera letra de
`nombre` y de `apellido` en mayúsculas (por ejemplo `LM`). Muestra 5 clientes con email.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`split` devuelve un array y `getItem(0)` toma la primera parte. `substring(col, 1, 1)` toma la primera letra
(posición 1). `concat` es seguro aquí porque nombre y apellido nunca son nulos.
</details>""")
nb.code('''
(clientes.filter(F.col("email").isNotNull())
         .select("nombre", "apellido", "email",
                 F.lower(F.split("email", "@").getItem(0)).alias("usuario"),
                 F.upper(F.concat(F.substring("nombre", 1, 1), F.substring("apellido", 1, 1))).alias("iniciales"))
         .show(5, truncate=False))
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Ventas por trimestre y franja horaria

Clasifica cada venta en una franja: `madrugada` (0-5 h), `mañana` (6-11), `tarde` (12-18) y `noche` (19-23).
Cuenta ventas por trimestre (`2025-T1`...) y franja, solo para 2025.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`hour` extrae la hora y un `when` encadenado asigna la franja. El trimestre se construye con `quarter` y
`format_string`. Pivotamos por franja con la lista de valores para fijar el orden de las columnas.
</details>""")
nb.code('''
h = F.hour("ts")
franja = F.when(h < 6, "madrugada").when(h < 12, "mañana").when(h < 19, "tarde").otherwise("noche")
(v.filter(F.year("ts") == 2025)
  .withColumn("trimestre", F.format_string("%d-T%d", F.year("ts"), F.quarter("ts")))
  .withColumn("franja", franja)
  .groupBy("trimestre").pivot("franja", ["madrugada", "mañana", "tarde", "noche"]).count()
  .orderBy("trimestre")
  .show())
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Etiquetas con funciones de orden superior

Para cada categoría de producto calcula, **sin usar `explode`**:

* `etiquetas`: lista de etiquetas distintas de la categoría, ordenada.
* `n_eco`: cuántos productos tienen la etiqueta `eco`.
* `precio_con_iva`: array con el precio de cada producto multiplicado por 1.19 y redondeado a 2 decimales.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`collect_list` de arrays produce un array de arrays: `flatten` lo aplana, `array_distinct` quita repetidos y
`sort_array` ordena. `array_contains` dentro de `count(when(...))` cuenta productos. `transform` aplica el IVA a
cada elemento del array de precios.
</details>""")
nb.code('''
(productos.groupBy("categoria")
          .agg(F.sort_array(F.array_distinct(F.flatten(F.collect_list("etiquetas")))).alias("etiquetas"),
               F.count(F.when(F.array_contains("etiquetas", "eco"), 1)).alias("n_eco"),
               F.collect_list("precio_unitario").alias("precios"))
          .withColumn("precio_con_iva", F.transform("precios", lambda p: F.round(p * 1.19, 2)))
          .drop("precios").orderBy("categoria").show(truncate=60))
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Procesar eventos JSON sucios

Tienes registros de una API (`eventos_api`). Algunos son JSON inválidos y otros tienen la fecha en formatos
distintos. Construye una tabla limpia con `usuario`, `fecha` (DATE), `monto` (DOUBLE) y `n_items` (tamaño del
array `items`), descartando los registros inválidos, y calcula el monto total por usuario.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

1. `from_json` con esquema: los JSON inválidos quedan como un struct con campos nulos; se descartan filtrando
   por `usuario`.
2. `coalesce` de varios `try_to_timestamp` con formatos distintos: el primero que funcione gana; los que no
   encajan con ninguno quedan en `null`.
3. `size` del array y agregación final.
</details>""")
nb.code('''
eventos_api = spark.createDataFrame([
    ('{"usuario": "ana", "fecha": "2025-03-01", "monto": 50.0, "items": ["a", "b"]}',),
    ('{"usuario": "ana", "fecha": "02/03/2025", "monto": 20.5, "items": ["c"]}',),
    ('{"usuario": "luis", "fecha": "2025-03-05", "monto": 99.9, "items": []}',),
    ('{"usuario": "luis", "fecha": "ayer", "monto": 10.0, "items": ["d"]}',),
    ('{roto',)], "json STRING")

esquema = "usuario STRING, fecha STRING, monto DOUBLE, items ARRAY<STRING>"
fecha = F.coalesce(F.expr("try_to_timestamp(e.fecha, 'yyyy-MM-dd')"), F.expr("try_to_timestamp(e.fecha, 'dd/MM/yyyy')"))
limpio = (eventos_api.select(F.from_json("json", esquema).alias("e"))
                     .filter(F.col("e.usuario").isNotNull())
                     .select(F.col("e.usuario").alias("usuario"), F.to_date(fecha).alias("fecha"),
                             F.col("e.monto").alias("monto"), F.size("e.items").alias("n_items"))
                     .filter(F.col("fecha").isNotNull()))
limpio.show()
limpio.groupBy("usuario").agg(F.sum("monto").alias("total"), F.sum("n_items").alias("items")).orderBy("usuario").show()
''')

nb.md("""
## 13. Resumen

* Funciones integradas primero: `F.funcion`, `selectExpr` o SQL; `F.expr` para las que solo existen en SQL.
* Texto: `concat` (nulo contagia) frente a `concat_ws`, `substring` (desde 1), `split`, `lpad`, `regexp_*`.
* Fechas: `to_date`/`to_timestamp` con formato, `date_format`, `MM` ≠ `mm`, `try_to_timestamp` en ANSI.
* `dayofweek` (1 = domingo), `datediff(fin, inicio)`, `add_months`, `trunc` frente a `date_trunc`.
* `round` (HALF_UP) frente a `bround` (HALF_EVEN); `coalesce`, `nvl`, `nullif`, `try_divide`.
* Arrays: `transform`, `filter`, `exists`, `aggregate`, `flatten`, `array_distinct`, `element_at` (desde 1).
* Maps (`map_keys`, `element_at`) y structs (`col.campo`, `withField`).
* JSON: `from_json` con esquema, `to_json`, `get_json_object`, `schema_of_json`.

**Siguiente:** `B09_ejercicios.ipynb`, `B09_guia_teorica.pdf` y `B09_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
