"""Construye el notebook de teoría del Bloque 10 · Limpieza bronce → plata."""
from pathlib import Path

from codigo_bloques import PREP_B10
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_10_bronce_plata" / "B10_teoria_bronce_plata.ipynb"
SQLREF = DBX + "sql/language-manual/"

nb = Notebook()
nb.md(f"""
# Bloque 10 · Limpieza bronce → plata: tipos, nulos, duplicados, *joins* y uniones

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere los Bloques 3, 4 y 5)
**Tiempo estimado:** 3,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Saber qué cambia entre la capa **bronce** y la capa **plata** de la arquitectura *medallion*.
2. **Perfilar** una tabla (nulos, distintos, rangos) antes de limpiarla.
3. Limpiar texto, convertir tipos y fechas con funciones **tolerantes a errores** (`try_cast`, `try_to_timestamp`).
4. Tratar **nulos** y eliminar **duplicados** (`distinct`, `dropDuplicates`, `row_number`).
5. Dominar los **joins** (incluidos *semi*, *anti*, *cross* y la igualdad **null-safe** `<=>`) y las **uniones**.
6. Separar los registros inválidos en una tabla de **cuarentena** y escribir la tabla plata.

## 🧭 Relación con el examen

* Sección **3 · Data Transformation and Modeling (22 %)**: limpieza bronce → plata (3.1), *joins* y uniones (3.2),
  manipular columnas, filas y estructuras de tabla (3.3) y deduplicar (3.4).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. Bronce y plata: qué cambia
3. Perfilar los datos
4. Texto, tipos y fechas
5. Nulos
6. Duplicados
7. *Joins*
8. Uniones y operaciones de conjuntos
9. Cambiar la estructura de las tablas
10. Cuarentena y escritura de la tabla plata
11. Buenas prácticas, malas prácticas y tips para el examen
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación crea las tablas bronce `CB` (clientes, todo como texto) y `PB` (pedidos, con repetidos), y "
      "las de referencia `TT` (tiendas) y `TPA` (países).")
nb.code(PREP_B10)

# 2
nb.md(f"""
## 2. Bronce y plata: qué cambia

En la arquitectura *medallion*{sup(1)} cada capa tiene un propósito:

| | 🥉 Bronce | 🥈 Plata | 🥇 Oro |
|---|---|---|---|
| Contenido | Datos **tal como llegan** (más metadatos de ingesta) | Datos **limpios, tipados y sin duplicados** | Agregados y modelos para el negocio |
| Esquema | Flexible (texto, `VARIANT`, `_rescued_data`) | Explícito y validado | Orientado a consultas |
| Calidad | Ninguna regla (no se pierde nada) | Reglas aplicadas; los errores van a **cuarentena** | Métricas confiables |
| Quién lo usa | Ingenieros de datos | Analistas, ciencia de datos | Negocio, dashboards |

Bronce **nunca** se corrige: es la copia fiel para auditar y reprocesar. La limpieza se hace al pasar a plata, de
forma **reproducible** (si cambian las reglas, se reprocesa desde bronce).
""" + refs([(1, "What is the medallion lakehouse architecture?", DBX + "lakehouse/medallion")]))

# 3
nb.md(f"""
## 3. Perfilar los datos

Antes de limpiar hay que **conocer** los datos: cuántos nulos, cuántos valores distintos, rangos y formatos. Con
`summary()` (o `describe()`) se obtiene un perfil rápido; en Databricks, el botón **Data Profile** de `display()` y
`dbutils.data.summarize(df)` hacen lo mismo con gráficos{sup(2)}.
""" + refs([(2, "Data profiles in notebooks", DBX + "notebooks/notebooks-code#data-profiles")]))
nb.code('''
clientes_b = spark.table(CB)
display(clientes_b.limit(5))
display(clientes_b.select("edad", "fecha_registro", "segmento").summary("count", "min", "max"))
''')
nb.md("Contar nulos y vacíos de todas las columnas a la vez con una comprensión de listas:")
nb.code('''
display(clientes_b.select([F.count_if(F.col(c).isNull() | (F.trim(F.col(c)) == "")).alias(c)
                           for c in clientes_b.columns]))
display(spark.sql(f"""
    SELECT count(*) AS filas, count(DISTINCT id_cliente) AS clientes,
           count_if(email <> lower(trim(email))) AS emails_sucios,
           count_if(fecha_registro LIKE '__/__/____') AS fechas_dd_mm_aaaa
    FROM {CB}"""))
''')
nb.md("> 💡 `count(columna)` **no cuenta los nulos**; `count(*)` cuenta todas las filas. `count_if(condición)` "
      "cuenta las filas que cumplen la condición.")

# 4
nb.md(f"""
## 4. Texto, tipos y fechas

| Problema | Función |
|---|---|
| Espacios, mayúsculas | `trim`, `lower`, `upper`, `initcap` |
| Patrones | `regexp_replace`, `regexp_extract`, `rlike` |
| Texto → número sin errores | `try_cast(x AS INT)` (devuelve `NULL` si no se puede) |
| Texto → fecha | `to_date(x, 'formato')`; `try_to_timestamp(x, 'formato')` (tolerante) |
| Varios formatos de fecha | `coalesce(fecha_formato_1, fecha_formato_2)` |
| Reglas | `CASE WHEN ... THEN ... ELSE ... END` / `F.when().otherwise()` |

Con el **modo ANSI** (el predeterminado en serverless){sup(3)}, `CAST('abc' AS INT)` **falla** en lugar de devolver
`NULL`. Por eso en la limpieza se usan las variantes `try_` (`try_cast`, `try_to_timestamp`, `try_divide`...).
""" + refs([(3, "ANSI compliance in Databricks", SQLREF + "sql-ref-ansi-compliance")]))
nb.code('''
fecha_iso = F.to_date(F.try_to_timestamp("fecha_registro", F.lit("yyyy-MM-dd")))
fecha_dmy = F.to_date(F.try_to_timestamp("fecha_registro", F.lit("dd/MM/yyyy")))

clientes_limpios = clientes_b.select(
    F.col("id_cliente").try_cast("bigint").alias("id_cliente"),
    F.initcap(F.trim("nombre")).alias("nombre"),
    F.nullif(F.lower(F.trim("email")), F.lit("")).alias("email"),
    F.col("edad").try_cast("int").alias("edad"),
    F.trim("ciudad").alias("ciudad"),
    F.upper("codigo_pais").alias("codigo_pais"),
    F.coalesce(fecha_iso, fecha_dmy).alias("fecha_registro"),
    F.lower("segmento").alias("segmento"),
    "_archivo")
clientes_limpios.printSchema()
display(clientes_limpios.filter(F.col("fecha_registro") > "2021-07-01").limit(5))
''')
nb.md("""
> ⚠️ El formato importa: `04/07/2021` es **4 de julio** con `dd/MM/yyyy` y **7 de abril** con `MM/dd/yyyy`. Pregunta
> siempre al dueño de los datos cuál es el formato de origen.
""")

# 5
nb.md(f"""
## 5. Nulos

`NULL` significa "desconocido": cualquier comparación con `NULL` (`=`, `<>`, `>`) da `NULL`, que en un `WHERE`
equivale a **falso**{sup(4)}. Para tratarlos:

| Función | Qué hace |
|---|---|
| `IS NULL` / `IS NOT NULL` | La única forma correcta de preguntar por nulos |
| `coalesce(a, b, ...)` / `nvl(a, b)` / `ifnull` | Primer valor no nulo |
| `nullif(a, b)` | `NULL` si `a = b` (útil para convertir `''` en `NULL`) |
| `df.fillna({{"col": valor}})` / `df.na.fill` | Rellenar nulos por columna |
| `df.dropna(subset=[...])` | Eliminar filas con nulos en ciertas columnas |
| `a <=> b` / `eqNullSafe` | Igualdad que trata `NULL = NULL` como verdadero |

Las funciones de agregación (`sum`, `avg`, `count(col)`) **ignoran** los nulos.
""" + refs([(4, "NULL semantics", SQLREF + "sql-ref-null-semantics")]))
nb.code('''
display(spark.sql("SELECT NULL = NULL AS igual, NULL <=> NULL AS igual_null_safe, 1 <> NULL AS distinto"))
display(clientes_limpios.select(
    F.count("*").alias("filas"), F.count("edad").alias("con_edad"),
    F.round(F.avg("edad"), 1).alias("edad_media"),
    F.count_if(F.col("email").isNull()).alias("sin_email")))
display(clientes_limpios.fillna({"edad": -1, "email": "desconocido"}).filter("edad = -1").limit(3))
''')

# 6
nb.md(f"""
## 6. Duplicados

| Situación | Técnica |
|---|---|
| Filas **idénticas** repetidas | `distinct()` / `SELECT DISTINCT` |
| Misma **clave**, cualquier fila vale | `dropDuplicates(["clave"])` (la fila que queda no es determinista) |
| Misma clave, quedarse con la **más reciente** | `row_number() OVER (PARTITION BY clave ORDER BY fecha DESC) = 1` |
| Evitar duplicados al **cargar** | `MERGE INTO` por la clave (Bloque 3) |
| Duplicados en **streaming** | `dropDuplicatesWithinWatermark` o `foreachBatch` + `MERGE` (Bloque 6) |

En Databricks SQL, `QUALIFY` filtra por una función de ventana sin subconsulta{sup(5)}:

```sql
SELECT * FROM pedidos_bronce
QUALIFY row_number() OVER (PARTITION BY id_pedido ORDER BY _archivo DESC) = 1
```
""" + refs([(5, "QUALIFY clause", SQLREF + "sql-ref-syntax-qry-select-qualify")]))
nb.code('''
pedidos_b = spark.table(PB)
print("Filas:", pedidos_b.count(), "| distintas:", pedidos_b.drop("_archivo").distinct().count(),
      "| id_pedido distintos:", pedidos_b.select("id_pedido").distinct().count())

ultima = Window.partitionBy("id_pedido").orderBy(F.desc("_archivo"))
pedidos_unicos = (pedidos_b.withColumn("rn", F.row_number().over(ultima))
                  .filter("rn = 1").drop("rn"))
print("Tras row_number:", pedidos_unicos.count())
''')
nb.md("""
¿Por qué hay repetidos si las filas distintas son iguales que los `id_pedido` distintos? Porque cada repetido llega
en **otro archivo** (`_archivo` diferente). Al quitar los metadatos de ingesta las filas son idénticas. En plata se
conserva la versión del archivo más reciente.
""")

# 7
nb.md(f"""
## 7. *Joins*

| Tipo | Devuelve | Uso típico |
|---|---|---|
| `INNER` | Filas con coincidencia en ambos lados | Enriquecer con datos obligatorios |
| `LEFT [OUTER]` | Todas las de la izquierda (+ coincidencias o `NULL`) | Enriquecer sin perder filas |
| `RIGHT` / `FULL [OUTER]` | Todas las de la derecha / de ambos lados | Comparar dos fuentes |
| `LEFT SEMI` | Filas de la izquierda **que tienen** coincidencia (sin columnas de la derecha) | `EXISTS` / filtrar por lista |
| `LEFT ANTI` | Filas de la izquierda **sin** coincidencia | Huérfanos, claves inválidas, "nuevos" |
| `CROSS` | Producto cartesiano (todas las combinaciones) | Calendarios, combinaciones (¡cuidado con el tamaño!) |

**Join *null-safe***: con `ON a.k = b.k` las filas con `k` nulo **nunca** coinciden. Si `NULL` debe coincidir con
`NULL` (por ejemplo, al comparar dos versiones de una tabla), usa `a.k <=> b.k` (SQL) o `a.k.eqNullSafe(b.k)`
(Python){sup(6)}.

**Broadcast join**: si una tabla es pequeña, Spark la copia a todos los nodos y evita el *shuffle* de la grande. Lo
hace solo por debajo de `spark.sql.autoBroadcastJoinThreshold` (o con AQE), o lo fuerzas con `F.broadcast(df)` o
`/*+ BROADCAST(t) */`.
""" + refs([(6, "JOIN (SQL reference)", SQLREF + "sql-ref-syntax-qry-select-join")]))
nb.code('''
pedidos = pedidos_unicos.withColumn("canal", F.lower(F.trim("canal")))
tiendas = spark.table(TT)

# LEFT: los pedidos web y app no tienen tienda (id_tienda NULL) y se conservan
con_tienda = pedidos.join(F.broadcast(tiendas.select("id_tienda", F.col("nombre").alias("tienda"))),
                          "id_tienda", "left")
display(con_tienda.groupBy("canal").agg(F.count("*").alias("pedidos"),
                                        F.count("tienda").alias("con_tienda")).orderBy("canal"))

# ANTI: pedidos cuyo cliente NO existe en clientes (huérfanos), incluidos los id_cliente nulos
huerfanos = pedidos.join(clientes_limpios.select("id_cliente").distinct(), "id_cliente", "left_anti")
print("Pedidos sin cliente válido:", huerfanos.count())
''')
nb.md("Comparar bronce y plata: ¿cuántos clientes conservan exactamente el mismo email tras la limpieza?")
nb.code('''
b = clientes_b.select(F.col("id_cliente").try_cast("bigint").alias("id"), F.col("email").alias("email_b")).distinct()
s = clientes_limpios.select(F.col("id_cliente").alias("id"), F.col("email").alias("email_s")).distinct()
igual = b.join(s, (b.id == s.id) & (b.email_b == s.email_s)).count()
igual_ns = b.join(s, (b.id == s.id) & b.email_b.eqNullSafe(s.email_s)).count()
print("Con '=':", igual, "| con '<=>':", igual_ns, "→ la diferencia son los emails nulos en ambos lados")
''')
nb.md("""
> ⚠️ **Explosión de un join**: si la clave se repite en los dos lados, cada fila se multiplica. Antes de unir,
> comprueba que la clave es única en la tabla de dimensión (`count() == select(clave).distinct().count()`).
""")
nb.code('''
display(spark.sql(f"""
    SELECT /*+ BROADCAST(p) */ t.codigo_pais, p.pais, count(*) AS tiendas
    FROM {TT} t JOIN {TPA} p ON t.codigo_pais = p.codigo_pais
    GROUP BY ALL ORDER BY tiendas DESC"""))
''')

# 8
nb.md(f"""
## 8. Uniones y operaciones de conjuntos

| Operación | Qué hace |
|---|---|
| `UNION ALL` / `df.union(otro)` | Apila filas **por posición** de columna, con repetidos |
| `UNION` (`UNION DISTINCT`) | Igual, pero quita repetidos |
| `df.unionByName(otro, allowMissingColumns=True)` | Apila **por nombre**; rellena con `NULL` las columnas que faltan |
| `INTERSECT` / `EXCEPT` (`MINUS`) | Filas comunes / filas del primero que no están en el segundo |

> ⚠️ `union` empareja por **posición**: si las columnas están en otro orden, mezcla datos sin dar error (si los tipos
> son compatibles). Usa `unionByName`{sup(7)}.
""" + refs([(7, "Set operators", SQLREF + "sql-ref-syntax-qry-select-setops")]))
nb.code('''
nuevos = spark.createDataFrame([(9001, "Nuevo Cliente", "MX")], "id_cliente BIGINT, nombre STRING, codigo_pais STRING")
mal = clientes_limpios.select("id_cliente", "codigo_pais", "nombre").union(nuevos)   # ¡orden distinto!
bien = clientes_limpios.select("id_cliente", "nombre", "codigo_pais", "segmento") \\
                       .unionByName(nuevos, allowMissingColumns=True)
display(mal.filter("id_cliente = 9001"))
display(bien.filter("id_cliente = 9001"))
''')
nb.code('''
display(spark.sql(f"""
    SELECT trim(ciudad) AS ciudad FROM {CB}
    EXCEPT
    SELECT ciudad FROM {TT}
    ORDER BY ciudad"""))   # ciudades con clientes pero sin tienda física (EXCEPT quita repetidos)
''')

# 9
nb.md(f"""
## 9. Cambiar la estructura de las tablas

En DataFrames: `withColumn`, `withColumns({{...}})`, `withColumnRenamed`, `withColumnsRenamed({{...}})`, `drop`,
`select`/`selectExpr`. En tablas Delta{sup(8)}:

```sql
ALTER TABLE t ADD COLUMNS (canal_normalizado STRING COMMENT 'canal en minúsculas');
ALTER TABLE t ALTER COLUMN email COMMENT 'email en minúsculas';
ALTER TABLE t ALTER COLUMN edad SET NOT NULL;              -- falla si ya hay nulos
ALTER TABLE t RENAME COLUMN segmento TO nivel;              -- requiere column mapping
ALTER TABLE t DROP COLUMN _archivo;                          -- requiere column mapping
```

Renombrar y borrar columnas sin reescribir los datos requiere el **column mapping**
(`'delta.columnMapping.mode' = 'name'`), activado por defecto en las tablas nuevas de Unity Catalog. Cambiar el
**tipo** de una columna (por ejemplo, `INT` → `BIGINT`) es posible con *type widening*; los demás cambios de tipo
requieren reescribir la tabla (`CREATE OR REPLACE TABLE ... AS SELECT` o `overwriteSchema`).
""" + refs([(8, "ALTER TABLE", SQLREF + "sql-ref-syntax-ddl-alter-table")]))

# 10
nb.md("""
## 10. Cuarentena y escritura de la tabla plata

Un patrón muy usado: cada regla de calidad se evalúa como una columna booleana; las filas que fallan alguna van a
una tabla de **cuarentena** (con el motivo), y las válidas a plata. Así no se pierde nada y se puede corregir
después. (Los pipelines declarativos automatizan esto con *expectations*, Bloque 15).
""")
nb.code('''
CS = tabla("b10_clientes_plata")
CQ = tabla("b10_clientes_cuarentena")

ultima_cli = Window.partitionBy("id_cliente").orderBy(F.desc("_archivo"))
con_reglas = (clientes_limpios
              .withColumn("rn", F.row_number().over(ultima_cli)).filter("rn = 1").drop("rn")
              .withColumn("motivo", F.concat_ws(", ",
                  F.when(F.col("id_cliente").isNull(), F.lit("id_cliente nulo")),
                  F.when(F.col("email").isNull(), F.lit("sin email")),
                  F.when(~F.col("email").rlike("^[^@ ]+@[^@ ]+$"), F.lit("email inválido")),
                  F.when(F.col("fecha_registro").isNull(), F.lit("fecha inválida")))))

guardar(con_reglas.filter("motivo = ''").drop("motivo", "_archivo"), CS)
guardar(con_reglas.filter("motivo <> ''"), CQ)
print("Plata:", spark.table(CS).count(), "| cuarentena:", spark.table(CQ).count())
display(spark.table(CQ).groupBy("motivo").count())
''')
nb.md("""
> 💡 `concat_ws` ignora los `NULL`: si ninguna regla falla, el motivo queda vacío. La edad nula **no** manda a
> cuarentena: es un dato opcional (decisión de negocio). En producción, plata se actualiza con `MERGE` (Bloque 3)
> o con un pipeline declarativo (Bloque 14) para no reprocesar todo.
""")

# 11
nb.md("""
## 11. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Perfilar antes de limpiar; documentar cada regla.
* Funciones `try_` para conversiones; formatos de fecha explícitos.
* `row_number()` con un orden claro para quedarse con la versión correcta de cada clave.
* Cuarentena en lugar de borrar filas; bronce intacto para reprocesar.
* `unionByName` en lugar de `union`; `broadcast` para dimensiones pequeñas.

### ❌ Malas prácticas

* Comparar con `= NULL` (siempre falso); olvidar que `count(col)` ignora nulos.
* `dropDuplicates` sin pensar qué fila se conserva.
* *Joins* con claves repetidas en la dimensión (multiplican filas).
* Corregir datos directamente en bronce.

### 💡 Tips para el examen

* `<=>` / `eqNullSafe` = igualdad null-safe; `LEFT ANTI` = filas sin coincidencia; `LEFT SEMI` = con coincidencia.
* `CROSS JOIN` = todas las combinaciones; `BROADCAST` = copiar la tabla pequeña a todos los nodos.
* `UNION` quita duplicados, `UNION ALL` no; `unionByName(allowMissingColumns=True)`.
* `try_cast` devuelve `NULL` en lugar de error; `coalesce` = primer no nulo.
* `QUALIFY row_number() OVER (...) = 1` para deduplicar en SQL.
""")

# 12
nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Canales sucios

¿Qué valores distintos tiene `canal` en `PB`? Normalízalos y vuelve a contar.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Hay valores en mayúsculas (`WEB`, `APP`...). `lower(trim(canal))` los unifica.
</details>""")
nb.code('''
display(spark.sql(f"SELECT canal, count(*) AS n FROM {PB} GROUP BY canal ORDER BY canal"))
display(spark.sql(f"SELECT lower(trim(canal)) AS canal, count(*) AS n FROM {PB} GROUP BY 1 ORDER BY 1"))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Deduplicar en SQL

Escribe en SQL la deduplicación de `PB` (una fila por `id_pedido`, la del último archivo) y cuenta las filas. En
Databricks usa `QUALIFY`; en local, una subconsulta.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`QUALIFY` es a las funciones de ventana lo que `HAVING` es a las agregaciones: filtra después de calcularlas.
</details>""")
nb.code('''
if EN_DATABRICKS:
    q = f"""SELECT * FROM {PB}
            QUALIFY row_number() OVER (PARTITION BY id_pedido ORDER BY _archivo DESC) = 1"""
else:
    q = f"""SELECT * FROM (SELECT *, row_number() OVER (PARTITION BY id_pedido ORDER BY _archivo DESC) AS rn
                          FROM {PB}) WHERE rn = 1"""
print("Pedidos únicos:", spark.sql(q).count())
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Calendario × canal

Crea una tabla con **todas** las combinaciones de día (del 1 al 14 de enero de 2025) y canal (`app`, `tienda`,
`web`) y cuenta los pedidos de cada combinación (con 0 si no hubo). ¿Cuántas filas tiene?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Un `CROSS JOIN` genera las 14 × 3 = 42 combinaciones; un `LEFT JOIN` con los conteos reales y `coalesce(..., 0)`
rellena las que no tienen pedidos. Es el patrón para series temporales sin huecos.
</details>""")
nb.code('''
dias = spark.sql("SELECT explode(sequence(DATE'2025-01-01', DATE'2025-01-14')) AS dia")
canales = pedidos.select("canal").distinct()
reales = pedidos.groupBy(F.to_date("fecha_hora").alias("dia"), "canal").agg(F.count("*").alias("pedidos"))
calendario = (dias.crossJoin(canales).join(reales, ["dia", "canal"], "left")
              .withColumn("pedidos", F.coalesce("pedidos", F.lit(0))))
print("Filas:", calendario.count())
display(calendario.orderBy("dia", "canal").limit(6))
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Pedidos plata con cuarentena

Construye `b10_pedidos_plata` a partir de `pedidos` (ya deduplicados y con canal normalizado): solo pedidos cuyo
cliente exista en `CS` y sin ítems con cantidad ≤ 0. El resto va a `b10_pedidos_cuarentena` con un motivo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Un `LEFT JOIN` con una marca (`F.lit(True)`) dice si el cliente existe sin perder filas; `exists` revisa los ítems
sin explotarlos. Las dos tablas suman exactamente los pedidos de entrada: no se pierde nada.
</details>""")
nb.code('''
PS, PQ = tabla("b10_pedidos_plata"), tabla("b10_pedidos_cuarentena")
existe = spark.table(CS).select("id_cliente", F.lit(True).alias("cliente_ok"))
evaluados = (pedidos.join(existe, "id_cliente", "left")
             .withColumn("motivo", F.concat_ws(", ",
                 F.when(F.col("cliente_ok").isNull(), F.lit("cliente inexistente")),
                 F.when(F.exists("items", lambda x: x["cantidad"] <= 0), F.lit("cantidad inválida"))))
             .drop("cliente_ok"))
guardar(evaluados.filter("motivo = ''").drop("motivo"), PS)
guardar(evaluados.filter("motivo <> ''"), PQ)
print("Entrada:", pedidos.count(), "| plata:", spark.table(PS).count(), "| cuarentena:", spark.table(PQ).count())
display(spark.table(PQ).groupBy("motivo").count())
''')

nb.md("Limpieza: borramos las tablas del bloque.")
nb.code('''
for t in [CB, PB, TT, TPA, CS, CQ, PS, PQ]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas del Bloque 10 eliminadas")
''')

nb.md("""
## 13. Resumen

* Bronce = tal cual llega; plata = limpio, tipado, sin duplicados; los errores, a **cuarentena**.
* Perfilar: `summary`, `count_if`, nulos por columna.
* Limpiar: `trim`/`lower`, `try_cast`, `try_to_timestamp` + `coalesce` para varios formatos, `CASE WHEN`.
* Nulos: `IS NULL`, `coalesce`, `nullif`, `fillna`, `dropna`; `<=>` para comparar con nulos.
* Duplicados: `distinct`, `dropDuplicates`, `row_number` (o `QUALIFY`), `MERGE`.
* *Joins*: `inner`, `left`, `full`, `semi`, `anti`, `cross`, *broadcast*; uniones con `unionByName`.

**Siguiente:** `B10_guia_teorica.pdf` → `B10_ejercicios.ipynb` → `B10_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
