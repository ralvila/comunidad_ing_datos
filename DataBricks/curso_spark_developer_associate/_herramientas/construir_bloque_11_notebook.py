"""Construye el notebook de teoría del Bloque 11 · Spark SQL."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_11_spark_sql" / "B11_teoria_spark_sql.ipynb"
DOCS = "https://spark.apache.org/docs/latest/"
API = "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql."


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 11 · Spark SQL

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere los Bloques 5 a 10)
**Tiempo estimado:** 3-4 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Ejecutar SQL desde Python con `spark.sql()` y combinarlo con la API de DataFrames.
2. Crear **vistas temporales** y **vistas temporales globales**, y entender su alcance.
3. Consultar **archivos directamente** con SQL (`parquet.\\`ruta\\``).
4. Escribir consultas con **CTE**, subconsultas, `CASE`, operaciones de conjuntos y **parámetros**.
5. Crear y gestionar **tablas**: administradas frente a externas, `CREATE TABLE AS SELECT`, `INSERT`, `DESCRIBE`.
6. Explorar el **catálogo** con `spark.catalog` y comandos `SHOW`.

Cubre **Using Spark SQL (20 %)**.

## 📚 Contenido

1. Preparación del entorno
2. spark.sql() y DataFrames: dos caras de lo mismo
3. Vistas temporales
4. Vistas temporales globales
5. SQL directamente sobre archivos
6. Consultas: CTE, subconsultas y operaciones de conjuntos
7. Consultas parametrizadas
8. Tablas administradas y externas
9. El catálogo: spark.catalog, SHOW y DESCRIBE
10. EXPLAIN en SQL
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
tiendas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/tiendas.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")

# Esquema donde crearemos tablas: en Databricks, el del curso en Unity Catalog; en local, "default"
ESQ = f"{CATALOGO}.{ESQUEMA}" if EN_DATABRICKS else "default"
print("Las tablas de este bloque se crean en:", ESQ)
''')

nb.md(f"""
## 2. spark.sql() y DataFrames: dos caras de lo mismo

`spark.sql("...")` devuelve un **DataFrame**{sup(1)}. SQL y la API de DataFrames pasan por el **mismo optimizador
(Catalyst)** y producen el mismo plan: no hay diferencia de rendimiento entre ellos. Elige el que haga el código más
claro y combínalos libremente.

```python
df = spark.sql("SELECT canal, count(*) AS n FROM ventas GROUP BY canal")   # SQL → DataFrame
df.filter("n > 100").orderBy("canal")                                      # y seguimos con la API
```
""" + refs([(1, "PySpark API: SparkSession.sql", API + "SparkSession.sql.html")]))

nb.md(f"""
## 3. Vistas temporales

Para usar un DataFrame desde SQL hay que darle un **nombre**: una **vista temporal**{sup(2)}.

| Método | Si ya existe | Alcance |
|---|---|---|
| `df.createTempView("v")` | **Error** | La SparkSession actual |
| `df.createOrReplaceTempView("v")` | La reemplaza | La SparkSession actual |
| `df.createGlobalTempView("v")` | Error | Toda la aplicación, en el esquema `global_temp` |
| `df.createOrReplaceGlobalTempView("v")` | La reemplaza | Toda la aplicación |

Una vista **no guarda datos**: guarda la **consulta** (el plan). Cada vez que la usas, Spark vuelve a calcularla a
partir de las fuentes. Desaparece al terminar la sesión.
""" + refs([(2, "PySpark API: DataFrame.createOrReplaceTempView", API + "DataFrame.createOrReplaceTempView.html")]))
nb.code('''
ventas.createOrReplaceTempView("ventas")
clientes.createOrReplaceTempView("clientes")
productos.createOrReplaceTempView("productos")
tiendas.createOrReplaceTempView("tiendas")

spark.sql("""
    SELECT canal, COUNT(*) AS ventas, ROUND(SUM(cantidad * precio_unitario * (1 - descuento)), 2) AS neto
    FROM ventas
    GROUP BY canal
    ORDER BY neto DESC
""").show()

try:
    ventas.createTempView("ventas")
except Exception as e:
    print("createTempView sobre una vista que ya existe → error:", type(e).__name__)

# Una vista también puede definirse con SQL
spark.sql("CREATE OR REPLACE TEMP VIEW ventas_web AS SELECT * FROM ventas WHERE canal = 'web'")
print("Ventas web:", spark.table("ventas_web").count())
''')

nb.md(f"""
## 4. Vistas temporales globales

Una **vista temporal global** se registra en el esquema especial **`global_temp`** y la comparten todas las
SparkSession de la misma aplicación (por ejemplo, las creadas con `spark.newSession()`){sup(3)}. Para consultarla hay
que escribir el prefijo: `SELECT * FROM global_temp.nombre`.

> ⚠️ En **Databricks serverless** y en clústeres con Unity Catalog en modo compartido, las vistas temporales globales
> no están disponibles. Por eso la celda siguiente maneja el error.
""" + refs([(3, "Spark SQL: Global Temporary View", DOCS + "sql-getting-started.html#global-temporary-view")]))
nb.code('''
try:
    tiendas.createOrReplaceGlobalTempView("tiendas_global")
    print("Desde global_temp:", spark.sql("SELECT COUNT(*) FROM global_temp.tiendas_global").first()[0])
    try:
        spark.sql("SELECT COUNT(*) FROM tiendas_global").collect()
    except Exception as e:
        print("Sin el prefijo global_temp → error:", type(e).__name__)
    otra = spark.newSession()
    print("Otra sesión ve la vista global:", otra.sql("SELECT COUNT(*) FROM global_temp.tiendas_global").first()[0])
    print("¿Otra sesión ve la vista temporal 'ventas'?", otra.catalog.tableExists("ventas"))
    spark.catalog.dropGlobalTempView("tiendas_global")
except Exception as e:
    print("Vistas temporales globales no disponibles en este entorno:", type(e).__name__)
''')

nb.md(f"""
## 5. SQL directamente sobre archivos

Puedes consultar un archivo sin crear una vista, escribiendo el formato y la ruta entre comillas invertidas{sup(4)}:

```sql
SELECT * FROM parquet.`/ruta/ventas.parquet`
SELECT * FROM json.`/ruta/productos.json`
```

> ⚠️ Con `csv.\\`ruta\\`` no se pueden pasar opciones: no hay cabecera ni inferencia de tipos (columnas `_c0`,
> `_c1`...). Para CSV es mejor crear una vista con `spark.read` o usar la función `read_files` de Databricks.
""" + refs([(4, "Spark SQL: Run SQL on files directly", DOCS + "sql-data-sources-load-save-functions.html#run-sql-on-files-directly")]))
nb.code('''
spark.sql(f"SELECT canal, COUNT(*) AS n FROM parquet.`{RUTA_DATOS}/parquet/ventas.parquet` GROUP BY canal ORDER BY canal").show()
spark.sql(f"SELECT categoria, COUNT(*) AS n FROM json.`{RUTA_DATOS}/json/productos.json` GROUP BY categoria ORDER BY categoria").show()
print(spark.sql(f"SELECT * FROM csv.`{RUTA_DATOS}/csv/tiendas.csv`").columns)
''')

nb.md(f"""
## 6. Consultas: CTE, subconsultas y operaciones de conjuntos

* **CTE** (`WITH nombre AS (...)`): da nombre a subconsultas y hace el SQL legible{sup(5)}.
* **Subconsultas** escalares (`(SELECT avg(...) FROM ...)`), con `IN` / `EXISTS`, y correlacionadas.
* **Operaciones de conjuntos:** `UNION ALL`, `UNION` (sin duplicados), `INTERSECT`, `EXCEPT`. En SQL, `UNION`
  **elimina duplicados**; en la API de DataFrames, `union()` **no** (equivale a `UNION ALL`).
""" + refs([(5, "Spark SQL: Common Table Expression", DOCS + "sql-ref-syntax-qry-select-cte.html")]))
nb.code('''
spark.sql("""
    WITH gasto AS (
        SELECT id_cliente, SUM(cantidad * precio_unitario * (1 - descuento)) AS total
        FROM ventas GROUP BY id_cliente
    ),
    promedio AS (SELECT AVG(total) AS media FROM gasto)
    SELECT c.pais,
           COUNT(*) AS clientes_sobre_media
    FROM gasto g
    JOIN clientes c USING (id_cliente)
    CROSS JOIN promedio p
    WHERE g.total > p.media
    GROUP BY c.pais
    ORDER BY clientes_sobre_media DESC
""").show()

# Subconsulta con EXISTS: clientes que compraron algún producto de Tecnología en la tienda física
spark.sql("""
    SELECT COUNT(*) AS clientes
    FROM clientes c
    WHERE EXISTS (SELECT 1 FROM ventas v JOIN productos p USING (id_producto)
                  WHERE v.id_cliente = c.id_cliente AND p.categoria = 'Tecnología' AND v.canal = 'tienda')
""").show()

# UNION frente a UNION ALL
spark.sql("""SELECT COUNT(*) AS union_all FROM (SELECT pais FROM clientes UNION ALL SELECT pais FROM tiendas)""").show()
spark.sql("""SELECT COUNT(*) AS union_distinct FROM (SELECT pais FROM clientes UNION SELECT pais FROM tiendas)""").show()
''')

nb.md(f"""
## 7. Consultas parametrizadas

No construyas SQL concatenando texto con valores (`f"... WHERE pais = '{{pais}}'"`): es frágil y abre la puerta a
**inyección SQL**. Desde Spark 3.4, `spark.sql` acepta **marcadores de parámetro**{sup(6)}:

* Con nombre: `:nombre` y `args={{"nombre": valor}}`.
* Posicionales (Spark 3.5+): `?` y `args=[valor1, valor2]`.

Para nombres de tabla o columna variables, usa la cláusula `IDENTIFIER(:nombre)`.
""" + refs([(6, "PySpark API: SparkSession.sql (args)", API + "SparkSession.sql.html")]))
nb.code('''
pais = "Chile"
spark.sql("SELECT COUNT(*) AS clientes FROM clientes WHERE pais = :pais AND edad >= :edad_min",
          args={"pais": pais, "edad_min": 40}).show()

spark.sql("SELECT canal, COUNT(*) AS n FROM ventas WHERE cantidad > ? GROUP BY canal ORDER BY canal", args=[3]).show()

tabla = "tiendas"
spark.sql("SELECT COUNT(*) AS filas FROM IDENTIFIER(:t)", args={"t": tabla}).show()
''')

nb.md(f"""
## 8. Tablas administradas y externas

Una **tabla** sí **persiste** en el catálogo (a diferencia de una vista temporal){sup(7)}:

| | Administrada (*managed*) | Externa (*external*) |
|---|---|---|
| ¿Quién gestiona los archivos? | Spark / el catálogo | Tú (`LOCATION '...'`) |
| `DROP TABLE` | Borra metadatos **y datos** | Borra **solo los metadatos** |
| Creación | `saveAsTable`, `CREATE TABLE ... AS SELECT` | `CREATE TABLE ... LOCATION`, `option("path", ...)` |

En Databricks las tablas administradas son **Delta** en Unity Catalog; las externas necesitan una *external
location* configurada por un administrador (no disponible en Free Edition).

Comandos útiles: `CREATE TABLE ... AS SELECT` (CTAS), `INSERT INTO` / `INSERT OVERWRITE`, `DESCRIBE [EXTENDED]`,
`SHOW TABLES`, `DROP TABLE [IF EXISTS]`, y vistas **permanentes** con `CREATE VIEW` (guardan la consulta en el
catálogo; no pueden depender de vistas temporales).
""" + refs([(7, "Spark SQL: CREATE TABLE", DOCS + "sql-ref-syntax-ddl-create-table.html")]))
nb.code('''
spark.sql(f"DROP TABLE IF EXISTS {ESQ}.b11_resumen_canal")
spark.sql(f"""
    CREATE TABLE {ESQ}.b11_resumen_canal AS
    SELECT canal, COUNT(*) AS ventas, ROUND(SUM(cantidad * precio_unitario * (1 - descuento)), 2) AS neto
    FROM ventas GROUP BY canal
""")
spark.sql(f"INSERT INTO {ESQ}.b11_resumen_canal VALUES ('telefono', 0, 0.0)")
spark.table(f"{ESQ}.b11_resumen_canal").orderBy("canal").show()

detalle = spark.sql(f"DESCRIBE EXTENDED {ESQ}.b11_resumen_canal")
for fila in detalle.filter(F.col("col_name").isin("Type", "Provider")).collect():
    print(f"{fila['col_name']}: {fila['data_type']}")

# Vista permanente (guardada en el catálogo): no puede depender de vistas temporales
spark.sql(f"CREATE OR REPLACE VIEW {ESQ}.b11_canales_grandes AS SELECT * FROM {ESQ}.b11_resumen_canal WHERE ventas > 1000")
print("Filas en la vista permanente:", spark.table(f"{ESQ}.b11_canales_grandes").count())
try:
    spark.sql(f"CREATE OR REPLACE VIEW {ESQ}.b11_vista_mala AS SELECT * FROM ventas_web")
except Exception as e:
    print("Vista permanente sobre una vista temporal → error:", type(e).__name__)
''')
nb.code('''
# Tabla externa: solo en local (en Databricks requiere una external location)
if not EN_DATABRICKS:
    import tempfile
    ruta_ext = tempfile.mkdtemp() + "/tiendas_ext"
    tiendas.write.parquet(ruta_ext)
    spark.sql(f"CREATE TABLE b11_tiendas_ext USING parquet LOCATION '{ruta_ext}'")
    print("Tipo:", spark.sql("DESCRIBE EXTENDED b11_tiendas_ext").filter("col_name = 'Type'").first()["data_type"])
    spark.sql("DROP TABLE b11_tiendas_ext")
    print("Tras DROP TABLE, los archivos siguen ahí:", spark.read.parquet(ruta_ext).count(), "filas")
else:
    print("En Databricks Free Edition no hay external locations: revisa el ejemplo en la guía PDF.")
''')

nb.md(f"""
## 9. El catálogo: spark.catalog, SHOW y DESCRIBE

`spark.catalog`{sup(8)} permite explorar el catálogo desde Python:

| Método | Para qué |
|---|---|
| `currentCatalog()`, `currentDatabase()` | Catálogo y esquema actuales |
| `listDatabases()`, `listTables(esquema)` | Listar esquemas y tablas (las vistas temporales aparecen con `isTemporary=True`) |
| `listColumns(tabla)` | Columnas de una tabla |
| `tableExists(nombre)` | ¿Existe? |
| `dropTempView(nombre)` | Eliminar una vista temporal |

En SQL: `SHOW DATABASES`, `SHOW TABLES [IN esquema]`, `SHOW COLUMNS IN tabla`, `DESCRIBE TABLE`, `SHOW CREATE TABLE`.
""" + refs([(8, "PySpark API: Catalog", API + "Catalog.html")]))
nb.code('''
print("Catálogo actual:", spark.catalog.currentCatalog(), "| Esquema actual:", spark.catalog.currentDatabase())
temporales = [t.name for t in spark.catalog.listTables() if t.isTemporary]
print("Vistas temporales:", sorted(temporales))
print("¿Existe la tabla del bloque?", spark.catalog.tableExists(f"{ESQ}.b11_resumen_canal"))
print("Columnas:", [c.name for c in spark.catalog.listColumns(f"{ESQ}.b11_resumen_canal")])
spark.sql(f"SHOW TABLES IN {ESQ}").filter(F.col("tableName").startswith("b11")).show()

spark.catalog.dropTempView("ventas_web")
print("¿Sigue la vista ventas_web?", spark.catalog.tableExists("ventas_web"))
''')

nb.md("""
## 10. EXPLAIN en SQL

`EXPLAIN` muestra el plan de una consulta SQL, igual que `df.explain()`:

* `EXPLAIN SELECT ...`: plan físico.
* `EXPLAIN EXTENDED SELECT ...`: planes lógico (analizado y optimizado) y físico.
* `EXPLAIN FORMATTED SELECT ...`: plan físico resumido y detalles por operador.

Comprobemos que SQL y la API generan **el mismo plan**.
""")
nb.code('''
sql_df = spark.sql("SELECT canal, COUNT(*) AS n FROM ventas WHERE cantidad > 2 GROUP BY canal")
api_df = ventas.filter(F.col("cantidad") > 2).groupBy("canal").agg(F.count("*").alias("n"))

import io, re
from contextlib import redirect_stdout


def plan(df):
    b = io.StringIO()
    with redirect_stdout(b):
        df.explain()
    # quitamos los identificadores internos (#12, #34L, plan_id=56) que cambian en cada consulta
    return re.sub(r"#\\d+L?|plan_id=\\d+", "", b.getvalue())


print("¿Mismo plan físico en SQL y en la API?", plan(sql_df) == plan(api_df))
spark.sql("EXPLAIN SELECT canal, COUNT(*) FROM ventas GROUP BY canal").show(truncate=False)
''')

nb.md("""
## 11. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Usa `createOrReplaceTempView` en notebooks (se puede volver a ejecutar sin error).
* Usa **consultas parametrizadas** en lugar de concatenar texto.
* Organiza el SQL largo con **CTE**.
* Usa nombres completos (`catalogo.esquema.tabla`) en código que se ejecutará como job.
* Limpia las tablas y vistas de prueba (`DROP ... IF EXISTS`).

### ❌ Malas prácticas

* Construir SQL con f-strings y datos del usuario (inyección SQL).
* Creer que una vista temporal guarda los datos (se recalcula cada vez).
* `SELECT *` en tablas anchas cuando solo necesitas pocas columnas.
* Confundir `UNION` (SQL, sin duplicados) con `union()` (API, con duplicados).

### 💡 Tips para el examen

* `spark.sql` devuelve un DataFrame; SQL y la API tienen el mismo rendimiento.
* `createTempView` falla si existe; `createOrReplaceTempView` no.
* Vistas globales en `global_temp`; visibles desde otras sesiones de la misma aplicación.
* `DROP TABLE` en una tabla administrada borra los datos; en una externa, solo los metadatos.
* SQL sobre archivos: ``SELECT * FROM parquet.`ruta` ``.
""")

nb.md("## 12. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · De DataFrame a SQL y vuelta

Con SQL, calcula el número de clientes por `segmento`. Recibe el resultado como DataFrame y, con la API, añade una
columna `pct` con el porcentaje sobre el total (1 decimal).
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`spark.sql` devuelve un DataFrame normal, así que podemos seguir con `withColumn`. El total lo calculamos con una
subconsulta escalar dentro del propio SQL para no recorrer los datos dos veces desde Python.
</details>""")
nb.code('''
seg = spark.sql("""SELECT segmento, COUNT(*) AS clientes, (SELECT COUNT(*) FROM clientes) AS total
                   FROM clientes GROUP BY segmento""")
seg.withColumn("pct", F.round(100 * F.col("clientes") / F.col("total"), 1)).drop("total").orderBy(F.desc("clientes")).show()
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Ranking en SQL

Con SQL y una función de ventana, obtén para cada país de **tienda** la tienda con más ventas (número de ventas).
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La CTE `por_tienda` agrega; la segunda CTE numera con `ROW_NUMBER() OVER (PARTITION BY pais ...)`. Como `QUALIFY`
solo existe en Databricks, filtramos en la consulta externa para que funcione en cualquier Spark.
</details>""")
nb.code('''
spark.sql("""
    WITH por_tienda AS (
        SELECT t.pais, t.nombre_tienda, COUNT(*) AS ventas
        FROM ventas v JOIN tiendas t USING (id_tienda)
        GROUP BY t.pais, t.nombre_tienda
    ),
    numeradas AS (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY pais ORDER BY ventas DESC, nombre_tienda) AS rn
        FROM por_tienda
    )
    SELECT pais, nombre_tienda, ventas FROM numeradas WHERE rn = 1 ORDER BY pais
""").show(truncate=False)
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Función reutilizable y segura

Escribe una función de Python `ventas_por_canal(spark, anio, canal)` que devuelva el número de ventas y el total
neto de un año y canal dados usando una **consulta parametrizada**. Pruébala con `(2025, "web")` y con un valor
malicioso como `"web' OR '1'='1"`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Con parámetros, el valor malicioso se trata como **un texto** (no como SQL): no coincide con ningún canal y devuelve
0 ventas. Con una f-string, la condición `OR '1'='1'` se habría ejecutado y habría devuelto todas las ventas.
</details>""")
nb.code('''
def ventas_por_canal(spark, anio, canal):
    return spark.sql("""
        SELECT COUNT(*) AS ventas, ROUND(SUM(cantidad * precio_unitario * (1 - descuento)), 2) AS neto
        FROM ventas
        WHERE year(to_timestamp(fecha_hora)) = :anio AND canal = :canal
    """, args={"anio": anio, "canal": canal}).first()


print("2025 web:", ventas_por_canal(spark, 2025, "web"))
print("Valor malicioso:", ventas_por_canal(spark, 2025, "web' OR '1'='1"))
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Mini data mart en SQL

Construye con SQL, en el esquema `ESQ`, una tabla `b11_mart_mensual` con: mes (`yyyy-MM`), categoría, unidades, neto
y el **puesto** de la categoría dentro del mes por neto. Después, crea una vista permanente `b11_top_categoria` con la
categoría número 1 de cada mes y consulta cuántos meses ganó cada categoría. Al final, elimina ambos objetos.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

CTAS materializa el resultado (una tabla real, a diferencia de una vista temporal). La vista permanente puede
apoyarse en esa tabla porque ambas viven en el catálogo. `DROP ... IF EXISTS` deja el entorno limpio para volver a
ejecutar el ejercicio.
</details>""")
nb.code('''
spark.sql(f"DROP VIEW IF EXISTS {ESQ}.b11_top_categoria")
spark.sql(f"DROP TABLE IF EXISTS {ESQ}.b11_mart_mensual")
spark.sql(f"""
    CREATE TABLE {ESQ}.b11_mart_mensual AS
    WITH base AS (
        SELECT date_format(to_timestamp(v.fecha_hora), 'yyyy-MM') AS mes, p.categoria,
               SUM(v.cantidad) AS unidades,
               ROUND(SUM(v.cantidad * v.precio_unitario * (1 - v.descuento)), 2) AS neto
        FROM ventas v JOIN productos p USING (id_producto)
        GROUP BY 1, 2
    )
    SELECT *, RANK() OVER (PARTITION BY mes ORDER BY neto DESC) AS puesto FROM base
""")
spark.sql(f"CREATE OR REPLACE VIEW {ESQ}.b11_top_categoria AS SELECT mes, categoria, neto FROM {ESQ}.b11_mart_mensual WHERE puesto = 1")
spark.sql(f"SELECT categoria, COUNT(*) AS meses_ganados FROM {ESQ}.b11_top_categoria GROUP BY categoria ORDER BY meses_ganados DESC").show()
spark.sql(f"DROP VIEW IF EXISTS {ESQ}.b11_top_categoria")
spark.sql(f"DROP TABLE IF EXISTS {ESQ}.b11_mart_mensual")
''')

nb.code('''
# 🧹 Limpieza del bloque
spark.sql(f"DROP VIEW IF EXISTS {ESQ}.b11_canales_grandes")
spark.sql(f"DROP TABLE IF EXISTS {ESQ}.b11_resumen_canal")
print("Objetos b11 restantes:", [t.name for t in spark.catalog.listTables(ESQ) if t.name.startswith("b11")])
''')

nb.md("""
## 13. Resumen

* `spark.sql()` devuelve un DataFrame; SQL y API comparten optimizador y rendimiento.
* Vistas temporales (`createOrReplaceTempView`) por sesión; globales en `global_temp` por aplicación.
* SQL directo sobre archivos: ``parquet.`ruta` ``, ``json.`ruta` `` (CSV sin opciones).
* CTE, subconsultas (`IN`, `EXISTS`), `UNION` (sin duplicados) frente a `UNION ALL`.
* Parámetros: `:nombre` con `args={...}`, `?` con `args=[...]`, `IDENTIFIER(:t)`.
* Tablas administradas (DROP borra datos) frente a externas (DROP solo metadatos); CTAS, INSERT, vistas permanentes.
* `spark.catalog`: `listTables`, `tableExists`, `listColumns`, `dropTempView`; `SHOW`, `DESCRIBE`, `EXPLAIN`.

**Siguiente:** `B11_ejercicios.ipynb`, `B11_guia_teorica.pdf` y `B11_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
