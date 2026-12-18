"""Construye el notebook de teoría del Bloque 9 · Datos semiestructurados, funciones de orden superior y UDF."""
from pathlib import Path

from codigo_bloques import PREP_B09
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_09_semiestructurados" / "B09_teoria_semiestructurados.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 9 · Datos semiestructurados, funciones de orden superior y UDF de SQL

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere los Bloques 4 y 5)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Reconocer los tipos complejos de Spark (`STRUCT`, `ARRAY`, `MAP`) y acceder a sus campos.
2. Extraer datos de **JSON guardado como texto** (`:`, `get_json_object`, `from_json`, `schema_of_json`).
3. Usar el tipo **`VARIANT`** para JSON flexible (`parse_json`, `variant_get`).
4. Aplanar arrays con la familia **`explode`** y volver a agruparlos con `collect_list` / `collect_set`.
5. Transformar arrays **sin explotarlos** con funciones de orden superior (`transform`, `filter`, `exists`,
   `aggregate`).
6. Crear **UDF de SQL** gobernadas en Unity Catalog y saber cuándo (no) usar UDF de Python.

## 🧭 Relación con el examen

* Sección **2 · Data Ingestion and Loading (21 %)**: objetivo 2.7, datos semiestructurados (JSON anidado).
* Sección **3 · Data Transformation and Modeling (22 %)**: manipular columnas, filas y estructuras (3.3).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. Tipos complejos: `STRUCT`, `ARRAY` y `MAP`
3. JSON guardado como texto
4. El tipo `VARIANT`
5. Aplanar arrays: la familia `explode`
6. Funciones de arrays y agregaciones a array
7. Funciones de orden superior
8. UDF de SQL (y de Python)
9. Buenas prácticas, malas prácticas y tips para el examen
10. Ejercicios con soluciones explicadas
11. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación crea tres tablas: `TE` (eventos web como **texto** JSON), `TP` (pedidos con el array `items`) "
      "y `TPR` (productos con el *struct* `proveedor` y el array `etiquetas`).")
nb.code(PREP_B09)

# 2
nb.md(f"""
## 2. Tipos complejos: `STRUCT`, `ARRAY` y `MAP`

Los datos semiestructurados (JSON, XML, Avro) tienen campos anidados. Spark los representa con tres tipos
complejos{sup(1)}:

| Tipo | Qué es | Ejemplo | Acceso |
|---|---|---|---|
| `STRUCT<a: T, b: U>` | Registro con campos con nombre (como un objeto JSON) | `proveedor` | `proveedor.nombre`, `proveedor.*` |
| `ARRAY<T>` | Lista ordenada del mismo tipo | `etiquetas`, `items` | `etiquetas[0]` (base 0), `get(etiquetas, 0)`, `size` |
| `MAP<K, V>` | Pares clave-valor con claves variables | `map('a', 1)` | `m['a']`, `map_keys(m)` |

Se combinan: `items` es un `ARRAY<STRUCT<...>>`, y `items[0].cantidad` es la cantidad del primer ítem.
""" + refs([(1, "Complex data types (Databricks)", DBX + "sql/language-manual/sql-ref-datatypes")]))
nb.code('''
spark.table(TPR).printSchema()
display(spark.sql(f"""
    SELECT id_producto, proveedor.nombre AS proveedor, proveedor.codigo_pais AS pais,
           etiquetas, get(etiquetas, 0) AS primera_etiqueta, size(etiquetas) AS n_etiquetas
    FROM {TPR} ORDER BY id_producto LIMIT 5"""))
''')
nb.md("""
Hay productos sin etiquetas: con el modo ANSI (el de serverless) `etiquetas[0]` sobre un array vacío **da error**,
por eso usamos `get(etiquetas, 0)` (o `try_element_at(etiquetas, 1)`, base 1), que devuelve `NULL`. Con
`proveedor.*` el *struct* se convierte en columnas:
""")
nb.code('display(spark.sql(f"SELECT id_producto, proveedor.* FROM {TPR} LIMIT 3"))')

# 3
nb.md(f"""
## 3. JSON guardado como texto

Es muy común recibir JSON **como una cadena** (una columna `STRING`): mensajes de Kafka, respuestas de APIs, logs.
Hay tres formas de leerlo:

| Forma | Ejemplo | Devuelve |
|---|---|---|
| Operador `:` (solo Databricks) | `json:pagina.referer` | `STRING` (convierte con `::`) |
| `get_json_object` | `get_json_object(json, '$.pagina.referer')` | `STRING` |
| `from_json` + esquema | `from_json(json, 'pagina STRUCT<referer STRING>')` | `STRUCT` tipado |

El operador `:` de Databricks SQL{sup(2)} recorre el JSON con puntos y corchetes: `json:pagina.url`,
`json:items[0].cantidad`. Los nombres distinguen mayúsculas solo si se escriben entre corchetes (`json:['Id']`).
El resultado es texto: `json:propiedades.tiempo_ms::int` lo convierte a entero.
""" + refs([(2, "Query JSON strings", DBX + "semi-structured/json")]))
nb.code('''
display(spark.table(TE).limit(2))
display(spark.sql(f"""
    SELECT get_json_object(json, '$.tipo')               AS tipo,
           get_json_object(json, '$.pagina.referer')     AS referer,
           get_json_object(json, '$.propiedades.tiempo_ms') AS tiempo_ms
    FROM {TE} LIMIT 5"""))
''')
nb.code('''
if EN_DATABRICKS:   # el operador ":" solo existe en Databricks
    display(spark.sql(f"""
        SELECT json:tipo AS tipo, json:pagina.referer AS referer,
               json:propiedades.tiempo_ms::int AS tiempo_ms
        FROM {TE} LIMIT 5"""))
else:
    print("ℹ️ El operador ':' es de Databricks; en local usamos get_json_object (resultado equivalente).")
''')
nb.md("""
Para trabajar con muchos campos conviene convertir el texto en un **`STRUCT` tipado** con `from_json`. El esquema se
puede escribir a mano o deducir de un ejemplo con `schema_of_json`:
""")
nb.code('''
ejemplo = spark.table(TE).orderBy(F.desc("json")).first()["json"]   # un evento con todos los campos
esquema = spark.sql(f"SELECT schema_of_json('{ejemplo}') AS e").first()["e"]
print(esquema)

eventos = (spark.table(TE)
           .select(F.from_json("json", esquema).alias("e"))
           .select("e.*"))
eventos.printSchema()
display(eventos.select("id_evento", "tipo", "pagina.referer", "propiedades.tiempo_ms", "dispositivo").limit(5))
''')
nb.md("""
> ⚠️ `from_json` pone `NULL` en los campos que no existen en el texto (aquí, `dispositivo` en los archivos 1 a 3) y
> **ignora** los campos que no están en el esquema. Si el esquema cambia a menudo, mira `VARIANT` (sección 4) o
> Auto Loader con evolución de esquema (Bloque 7). `to_json(struct)` hace el camino inverso.
""")

# 4
nb.md(f"""
## 4. El tipo `VARIANT`

`VARIANT` guarda datos semiestructurados en un **formato binario** eficiente sin fijar un esquema{sup(3)}: es tan
flexible como un `STRING` JSON pero mucho más rápido de consultar.

| | `STRING` con JSON | `STRUCT` | `VARIANT` |
|---|---|---|---|
| Esquema fijo | No | **Sí** | No |
| Cambios de esquema | Sin problema | Hay que evolucionarlo | Sin problema |
| Rendimiento de lectura | Lento (se analiza cada vez) | **El mejor** | Bueno |
| Cuándo | Guardar tal cual | Esquema estable y conocido | JSON variable o desconocido |

Funciones clave: `parse_json(texto)` → `VARIANT`; `variant_get(v, '$.ruta', 'tipo')`; `try_variant_get` (devuelve
`NULL` si no se puede convertir); `schema_of_variant(v)`. En Databricks también vale `v:pagina.referer::string`, y
`read_files(..., singleVariantColumn => 'datos')` o Auto Loader pueden ingerir cada registro directamente como
`VARIANT`.
""" + refs([(3, "Query variant data", DBX + "semi-structured/variant")]))
nb.code('''
TV = tabla("b09_eventos_variant")
spark.sql(f"CREATE OR REPLACE TABLE {TV} AS SELECT parse_json(json) AS v FROM {TE}")
spark.table(TV).printSchema()
display(spark.sql(f"""
    SELECT variant_get(v, '$.tipo', 'string')                 AS tipo,
           variant_get(v, '$.pagina.referer', 'string')       AS referer,
           variant_get(v, '$.propiedades.tiempo_ms', 'int')   AS tiempo_ms,
           try_variant_get(v, '$.pagina.url', 'int')          AS url_como_entero   -- NULL: no es un número
    FROM {TV} LIMIT 5"""))
display(spark.sql(f"SELECT schema_of_variant(v) AS esquema FROM {TV} LIMIT 1"))
''')

# 5
nb.md(f"""
## 5. Aplanar arrays: la familia `explode`

`explode(array)` genera **una fila por elemento** del array y repite el resto de columnas{sup(4)}. Es la forma de
pasar de "un pedido con sus ítems" a "una fila por ítem" (la granularidad de una tabla de hechos).


| Función | Qué hace |
|---|---|
| `explode(a)` | Una fila por elemento; **descarta** las filas con array vacío o `NULL` |
| `explode_outer(a)` | Igual, pero conserva esas filas (con `NULL`) |
| `posexplode(a)` | Añade la **posición** del elemento (`pos`) |
| `inline(array_de_structs)` | Explota y además separa los campos del *struct* en columnas |
| `explode(map)` | Una fila por par, con columnas `key` y `value` |
""" + refs([(4, "explode function", DBX + "sql/language-manual/functions/explode")]))
nb.code('''
items = (spark.table(TP)
         .select("id_pedido", F.posexplode("items").alias("posicion", "item"))
         .select("id_pedido", "posicion", "item.*"))
display(items.limit(6))
print("Pedidos:", spark.table(TP).count(), "| filas de ítems:", items.count())
''')
nb.md("En SQL se puede usar en el `SELECT` o con `LATERAL VIEW`. Compara `explode` y `explode_outer` con las "
      "etiquetas (hay productos sin etiquetas):")
nb.code('''
display(spark.sql(f"""
    SELECT 'explode' AS funcion, count(*) AS filas FROM (SELECT explode(etiquetas) FROM {TPR})
    UNION ALL
    SELECT 'explode_outer', count(*) FROM (SELECT explode_outer(etiquetas) FROM {TPR})"""))
display(spark.sql(f"SELECT id_pedido, inline(items) FROM {TP} LIMIT 4"))
''')

# 6
nb.md(f"""
## 6. Funciones de arrays y agregaciones a array

| Función | Para qué |
|---|---|
| `size(a)` / `array_size(a)` | Número de elementos |
| `array_contains(a, v)` | ¿Contiene el valor? |
| `array_distinct`, `array_union`, `array_intersect`, `array_except` | Operaciones de conjuntos |
| `sort_array(a)`, `array_sort(a)` | Ordenar |
| `flatten(array_de_arrays)` | Aplanar un nivel |
| `arrays_overlap(a, b)` | ¿Comparten algún elemento? |
| `collect_list(col)` / `array_agg(col)` | Agregación: junta los valores del grupo en un array (con repetidos) |
| `collect_set(col)` | Igual, pero **sin repetidos** |

`collect_list` y `explode` son operaciones inversas: explotas para trabajar por elemento y agrupas para volver a
tener un array por fila{sup(5)}.
""" + refs([(5, "Built-in functions (array)", DBX + "sql/language-manual/sql-ref-functions-builtin#array-functions")]))
nb.code('''
display(spark.sql(f"""
    SELECT count_if(array_contains(etiquetas, 'oferta')) AS en_oferta,
           count_if(size(etiquetas) = 0)                AS sin_etiquetas,
           sort_array(collect_set(proveedor.codigo_pais)) AS paises_proveedores
    FROM {TPR}"""))
# Volver a agrupar: productos distintos comprados por cada cliente
display(items.join(spark.table(TP).select("id_pedido", "id_cliente"), "id_pedido")
        .groupBy("id_cliente")
        .agg(F.sort_array(F.collect_set("id_producto")).alias("productos"))
        .orderBy("id_cliente").limit(5))
''')

# 7
nb.md(f"""
## 7. Funciones de orden superior

Las **funciones de orden superior** (*higher-order functions*) reciben una función **lambda** (`x -> ...`) y la
aplican a cada elemento de un array, **sin explotarlo ni volver a agrupar**{sup(6)}. Son más simples y rápidas que
`explode` + `groupBy` cuando el resultado sigue siendo una fila por registro.


| Función | Resultado |
|---|---|
| `transform(a, x -> f(x))` | Nuevo array con `f` aplicado a cada elemento (también `(x, i) -> ...` con el índice) |
| `filter(a, x -> cond)` | Array con los elementos que cumplen la condición |
| `exists(a, x -> cond)` | `true` si **alguno** cumple |
| `forall(a, x -> cond)` | `true` si **todos** cumplen |
| `aggregate(a, inicio, (acc, x) -> ..., [final])` | Reduce el array a un valor (`reduce` es un alias) |
""" + refs([(6, "Higher-order functions", DBX + "semi-structured/higher-order-functions")]))
nb.code('''
display(spark.sql(f"""
    SELECT id_pedido,
           transform(items, x -> x.id_producto)                          AS productos,
           filter(items, x -> x.cantidad <= 0)                           AS items_erroneos,
           exists(items, x -> x.cantidad <= 0)                           AS tiene_errores,
           round(aggregate(items, 0D, (acc, x) -> acc + x.cantidad * x.precio_unitario), 2) AS bruto
    FROM {TP} ORDER BY tiene_errores DESC, id_pedido LIMIT 5"""))
''')
nb.md("Lo mismo en Python: `F.transform`, `F.filter`, `F.exists`, `F.forall` y `F.aggregate` reciben funciones "
      "de Python que construyen expresiones (no se ejecutan fila a fila en Python):")
nb.code('''
validos = F.filter("items", lambda x: x["cantidad"] > 0)
pedidos = spark.table(TP).select(
    "id_pedido",
    F.size(validos).alias("items_validos"),
    F.round(F.aggregate(validos, F.lit(0.0), lambda acc, x: acc + x["cantidad"] * x["precio_unitario"])
            * (1 - F.col("descuento")), 2).alias("total"))
display(pedidos.orderBy(F.desc("total")).limit(5))
''')

# 8
nb.md(f"""
## 8. UDF de SQL (y de Python)

Una **UDF de SQL** (*user-defined function*) encapsula una expresión SQL reutilizable con nombre{sup(7)}. Con Unity
Catalog se guarda como un objeto más del esquema (`catalogo.esquema.funcion`): se gobierna con permisos (`EXECUTE`),
aparece en el linaje y la puede usar cualquiera con acceso, desde SQL o Python.

```sql
CREATE OR REPLACE FUNCTION catalogo.esquema.total_item(cantidad BIGINT, precio DOUBLE, descuento DOUBLE)
  RETURNS DOUBLE
  COMMENT 'Importe de un ítem con descuento'
  RETURN round(cantidad * precio * (1 - descuento), 2);
```

* **Escalares** (`RETURNS tipo`) o **de tabla** (`RETURNS TABLE (...)`, se usan en el `FROM`).
* Al ser SQL, el optimizador las "abre" (*inline*): rinden como las funciones nativas.
* `DESCRIBE FUNCTION EXTENDED` muestra su definición; `DROP FUNCTION` la borra.

| Tipo de función | Rendimiento | Cuándo |
|---|---|---|
| Nativas de Spark | ⭐⭐⭐ | Siempre que exista una |
| UDF de SQL | ⭐⭐⭐ | Reutilizar lógica SQL con gobierno |
| *Pandas UDF* (vectorizada, Arrow) | ⭐⭐ | Lógica de Python por lotes (librerías) |
| UDF de Python fila a fila | ⭐ | Último recurso (serializa cada fila) |
| UDF de Python en Unity Catalog (`LANGUAGE PYTHON`) | ⭐⭐ | Lógica Python gobernada y compartida |
""" + refs([(7, "CREATE FUNCTION (SQL and Python)", DBX + "sql/language-manual/sql-ref-syntax-ddl-create-sql-function")]))
nb.code('''
FN = tabla("b09_total_item")
spark.sql(f"""
    CREATE OR REPLACE FUNCTION {FN}(cantidad BIGINT, precio DOUBLE, descuento DOUBLE)
    RETURNS DOUBLE
    COMMENT 'Importe de un ítem con descuento'
    RETURN round(cantidad * precio * (1 - descuento), 2)""")

display(spark.sql(f"""
    SELECT p.id_pedido, i.id_producto, {FN}(i.cantidad, i.precio_unitario, p.descuento) AS importe
    FROM {TP} p LATERAL VIEW inline(p.items) i
    ORDER BY p.id_pedido LIMIT 5"""))
display(spark.sql(f"DESCRIBE FUNCTION EXTENDED {FN}"))
''')
nb.md("Una UDF de Python y una *pandas UDF* hacen lo mismo, pero se ejecutan en Python (más lento). Las mostramos "
      "solo para comparar la sintaxis:")
nb.code('''
import pandas as pd
from pyspark.sql.functions import pandas_udf, udf


@udf("string")
def canal_normalizado(c):                 # fila a fila
    return c.strip().lower() if c else None


@pandas_udf("string")
def canal_normalizado_vec(c: pd.Series) -> pd.Series:    # por lotes (vectorizada)
    return c.str.strip().str.lower()


display(spark.table(TP).select("canal", canal_normalizado("canal").alias("udf"),
                               canal_normalizado_vec("canal").alias("pandas_udf"),
                               F.lower(F.trim("canal")).alias("nativa")).distinct())
''')
nb.md("""
> 💡 Las tres columnas dan lo mismo, pero la **nativa** es la más rápida y la única que el optimizador entiende.
> Regla: nativa → UDF de SQL → *pandas UDF* → UDF de Python.
""")

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Convertir el JSON a `STRUCT` (o `VARIANT`) en plata: no analizar texto en cada consulta.
* `VARIANT` para JSON cuyo esquema cambia; `STRUCT` cuando el esquema es estable.
* Funciones de orden superior en lugar de `explode` + `groupBy` cuando no cambia la granularidad.
* UDF de SQL en Unity Catalog para reutilizar lógica de negocio, con `COMMENT` y permisos.

### ❌ Malas prácticas

* `explode` sin pensar en la granularidad (multiplica filas y puede duplicar sumas al hacer *joins*).
* `explode` cuando hay arrays vacíos que no quieres perder (usa `explode_outer`).
* UDF de Python para algo que ya hace una función nativa.
* Guardar el JSON solo como texto y consultarlo con `get_json_object` en cada informe.

### 💡 Tips para el examen

* `json:campo.sub[0]` (Databricks) y `::tipo` para convertir; `from_json` + `schema_of_json` para un `STRUCT`.
* `explode` (descarta vacíos) vs `explode_outer` (los conserva); `posexplode` añade la posición.
* `collect_list` (con repetidos) vs `collect_set` (sin repetidos).
* `transform`, `filter`, `exists`, `forall`, `aggregate` = funciones de orden superior con lambdas `x -> ...`.
* `CREATE FUNCTION ... RETURNS ... RETURN expresión` = UDF de SQL; permiso `EXECUTE` en Unity Catalog.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿De qué páginas vienen las compras?

Cuenta los eventos de tipo `compra` por `referer` usando `get_json_object` sobre `TE`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`get_json_object` devuelve texto, así que se puede filtrar y agrupar directamente. En Databricks también valdría
`json:tipo = 'compra'`.
</details>""")
nb.code('''
display(spark.sql(f"""
    SELECT get_json_object(json, '$.pagina.referer') AS referer, count(*) AS compras
    FROM {TE} WHERE get_json_object(json, '$.tipo') = 'compra'
    GROUP BY 1 ORDER BY compras DESC"""))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Unidades vendidas por producto

Usa `explode` sobre `TP` (solo pedidos `completado` y cantidades positivas) para obtener las unidades vendidas por
producto, y une con `TPR` para mostrar el nombre. Muestra el top 5.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Primero se cambia la granularidad (una fila por ítem) y después se agrega. El *join* con productos se hace
**después** de agregar, sobre 60 filas en lugar de miles.
</details>""")
nb.code('''
unidades = (spark.table(TP).filter("estado = 'completado'")
            .select(F.explode("items").alias("i"))
            .filter("i.cantidad > 0")
            .groupBy(F.col("i.id_producto").alias("id_producto"))
            .agg(F.sum("i.cantidad").alias("unidades")))
display(unidades.join(spark.table(TPR).select("id_producto", "nombre"), "id_producto")
        .orderBy(F.desc("unidades"), "id_producto").limit(5))
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Corregir cantidades sin explotar

Algunos ítems tienen cantidades negativas (errores de captura). Crea una columna `items_corregidos` que reemplace
cada cantidad negativa por su valor absoluto **sin** usar `explode`. ¿Cuántos pedidos tenían algún error?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`transform` devuelve un array del mismo tamaño; con `named_struct` se reconstruye cada elemento cambiando solo el
campo necesario. `exists` cuenta los pedidos con algún error. (En Python también existe `Column.withField`).
</details>""")
nb.code('''
corregidos = spark.sql(f"""
    SELECT id_pedido, exists(items, x -> x.cantidad < 0) AS tenia_error,
           transform(items, x -> named_struct('id_producto', x.id_producto,
                                              'cantidad', abs(x.cantidad),
                                              'precio_unitario', x.precio_unitario)) AS items_corregidos
    FROM {TP}""")
print("Pedidos con algún error:", corregidos.filter("tenia_error").count())
display(corregidos.filter("tenia_error").limit(3))
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Una UDF de tabla

Crea una **UDF de tabla** `b09_items_de(id BIGINT)` que devuelva los ítems (producto, cantidad, importe) de un pedido
y úsala para el pedido `100001`. Después borra las funciones del bloque.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Una UDF de tabla declara `RETURNS TABLE (...)` y su cuerpo es una consulta. Se llama en el `FROM` como si fuera una
tabla con parámetros. Puede llamar a otras funciones, como `b09_total_item`.
</details>""")
nb.code('''
FT = tabla("b09_items_de")
spark.sql(f"""
    CREATE OR REPLACE FUNCTION {FT}(id BIGINT)
    RETURNS TABLE (id_producto BIGINT, cantidad BIGINT, importe DOUBLE)
    RETURN SELECT i.id_producto, i.cantidad, {FN}(i.cantidad, i.precio_unitario, p.descuento)
           FROM {TP} p LATERAL VIEW inline(p.items) i
           WHERE p.id_pedido = id""")
if EN_DATABRICKS:
    display(spark.sql(f"SELECT * FROM {FT}(100001)"))
else:   # Spark local no admite nombres calificados en funciones de tabla: usamos el nombre corto
    spark.sql(f"USE {ESQUEMA}")
    display(spark.sql("SELECT * FROM b09_items_de(100001)"))
''')

nb.md("Limpieza: borramos las funciones y tablas del bloque.")
nb.code('''
for f in [FT, FN]:
    spark.sql(f"DROP FUNCTION IF EXISTS {f}")
for t in [TE, TP, TPR, TV]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas y funciones del Bloque 9 eliminadas")
''')

nb.md("""
## 11. Resumen

* Tipos complejos: `STRUCT` (`a.b`), `ARRAY` (`a[0]`, `size`), `MAP` (`m['k']`).
* JSON en texto: `:` (Databricks), `get_json_object`, `from_json` + `schema_of_json`; `to_json` para volver.
* `VARIANT`: JSON flexible y rápido (`parse_json`, `variant_get`, `try_variant_get`).
* `explode` / `explode_outer` / `posexplode` / `inline` cambian la granularidad; `collect_list` / `collect_set`
  la deshacen.
* Funciones de orden superior: `transform`, `filter`, `exists`, `forall`, `aggregate`.
* UDF de SQL en Unity Catalog: reutilizables, gobernadas y tan rápidas como las nativas.

**Siguiente:** `B09_guia_teorica.pdf` → `B09_ejercicios.ipynb` → `B09_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
