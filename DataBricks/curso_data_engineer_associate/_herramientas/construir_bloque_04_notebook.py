"""Construye el notebook de teoría del Bloque 4 · Bases de datos, tablas y vistas + Spark SQL esencial."""
from pathlib import Path

from codigo_bloques import PREP_B04
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_04_tablas_vistas" / "B04_teoria_tablas_vistas.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 4 · Bases de datos, tablas y vistas (y Spark SQL esencial)

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Inicial-intermedio (requiere los Bloques 1 y 3)
**Tiempo estimado:** 3,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Navegar el espacio de nombres de **Unity Catalog**: catálogos, esquemas (bases de datos), tablas, vistas,
   volúmenes y funciones.
2. Distinguir **tablas gestionadas** (*managed*) y **externas** (*external*) y qué pasa al borrarlas.
3. Crear tablas con distintas opciones: CTAS, columnas explícitas, comentarios, columnas **generadas**, columnas
   **identidad** y valores por defecto.
4. Distinguir **vistas** persistentes, **vistas temporales**, **vistas temporales globales** y **vistas
   materializadas**.
5. Pasar con soltura de **SQL** a la **API de DataFrames** y viceversa, con consultas **parametrizadas**.

## 🧭 Relación con el examen

* Sección **3 · Data Transformation and Modeling (22 %)**: objetivo 3.6, *objetos de la capa oro: vistas, vistas
  materializadas, tablas*; y el manejo de columnas y filas (3.3) con SQL y PySpark.
* Sección **7 · Governance and Security (15 %)**: objetivo 7.1, *tablas gestionadas frente a externas* (se amplía en
  el Bloque 22).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. El espacio de nombres: catálogo, esquema y objeto
3. Esquemas (bases de datos)
4. Tablas gestionadas y externas
5. Opciones al crear tablas
6. Vistas: persistentes, temporales, globales y materializadas
7. Spark SQL y la API de DataFrames: dos caras de lo mismo
8. Consultas parametrizadas y `IDENTIFIER`
9. Explorar metadatos: `SHOW`, `DESCRIBE` e `information_schema`
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación registra tres **vistas temporales** con los datos crudos: `src_clientes`, `src_productos` y "
      "`src_pedidos`.")
nb.code(PREP_B04)

# 2
nb.md(f"""
## 2. El espacio de nombres: catálogo, esquema y objeto

En Unity Catalog{sup(1)} todo objeto de datos tiene un nombre de **tres niveles**:

```text
catalogo.esquema.objeto          →   workspace.curso_de.pedidos
```

| Nivel | Qué es | Ejemplos |
|---|---|---|
| **Catálogo** | Primer nivel; suele separar entornos o unidades de negocio | `workspace`, `dev`, `prod`, `samples`, `system` |
| **Esquema** (o **base de datos**) | Agrupa objetos relacionados; `SCHEMA` y `DATABASE` son sinónimos | `curso_de`, `bronce`, `ventas` |
| **Objeto** | Tablas, vistas, vistas materializadas, volúmenes, funciones, modelos | `pedidos`, `v_ventas_diarias` |

* `USE CATALOG workspace` y `USE SCHEMA curso_de` fijan los valores por defecto: después puedes escribir solo
  `pedidos`. La celda de configuración del curso ya lo hace.
* `current_catalog()` y `current_schema()` dicen dónde estás.
* El catálogo **`hive_metastore`** es el metastore heredado (anterior a Unity Catalog) y **`system`** contiene las
  tablas del sistema (facturación, auditoría, linaje).
""" + refs([(1, "Unity Catalog object model", DBX + "data-governance/unity-catalog/")]))
nb.code('''
print(spark.sql("SELECT current_catalog() AS catalogo, current_schema() AS esquema").first())
if EN_DATABRICKS:
    spark.sql("SHOW CATALOGS").show()
spark.sql("SHOW SCHEMAS").show(5)
''')

# 3
nb.md(f"""
## 3. Esquemas (bases de datos)

```sql
CREATE SCHEMA IF NOT EXISTS workspace.ventas
  COMMENT 'Datos de ventas de TiendaDatos'
  -- MANAGED LOCATION 's3://mi-bucket/ventas'   (opcional: dónde guardar las tablas gestionadas de este esquema)
;
DESCRIBE SCHEMA EXTENDED workspace.ventas;
DROP SCHEMA workspace.ventas CASCADE;           -- CASCADE borra también todo lo que contiene
```

* Sin `CASCADE`, `DROP SCHEMA` falla si el esquema no está vacío.
* La **ubicación gestionada** (*managed location*) puede definirse en el metastore, el catálogo o el esquema; las
  tablas gestionadas usan la más específica{sup(2)}.
""" + refs([(2, "Specify a managed storage location", DBX + "connect/unity-catalog/cloud-storage/managed-storage")]))
nb.code('''
ESQ = esquema("b04_demo")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {ESQ} COMMENT 'Esquema de prueba del Bloque 4'")
spark.sql(f"DESCRIBE SCHEMA EXTENDED {ESQ}").show(truncate=60)
''')

# 4
nb.md(f"""
## 4. Tablas gestionadas y externas

| | **Gestionada** (*managed*) | **Externa** (*external*) |
|---|---|---|
| ¿Quién decide dónde están los archivos? | Unity Catalog (ubicación gestionada) | Tú, con `LOCATION 'ruta'` |
| `DROP TABLE` | Borra la definición **y los datos** (recuperables 7 días con `UNDROP`) | Borra **solo la definición**; los archivos quedan |
| Formato | Delta (o Iceberg) | Delta, Parquet, CSV, JSON, ... |
| Optimización predictiva, mejoras automáticas | ✅ Sí | ❌ No |
| Requisitos | Ninguno | Una **ubicación externa** (*external location*) con una **credencial de almacenamiento** |
| Recomendación de Databricks | ✅ Por defecto | Cuando otros sistemas necesitan acceder a los archivos por ruta, o datos que ya existen |

```sql
-- Gestionada: sin LOCATION
CREATE TABLE ventas.pedidos (id_pedido BIGINT, total DOUBLE);

-- Externa: con LOCATION dentro de una external location registrada en Unity Catalog
CREATE TABLE ventas.pedidos_ext (id_pedido BIGINT, total DOUBLE)
LOCATION 's3://mi-bucket/externo/pedidos';
```

> ℹ️ En **Free Edition** no puedes crear ubicaciones externas (no hay almacenamiento propio), así que las tablas
> externas se estudian en teoría. En local (Spark + Delta) sí podemos ver el comportamiento con `LOCATION`. La
> conversión entre ambos tipos (`ALTER TABLE ... SET MANAGED`) se trata en el Bloque 22{sup(3)}.
""" + refs([(3, "Managed versus external tables", DBX + "tables/managed")]))
nb.code('''
TG = f"{ESQ}.pedidos_gestionada"
spark.sql(f"CREATE OR REPLACE TABLE {TG} AS SELECT id_pedido, canal, estado FROM src_pedidos")
tipo = spark.sql(f"DESCRIBE EXTENDED {TG}").filter("col_name = 'Type'").first()["data_type"]
print(f"{TG} → tipo: {tipo}")

if EN_DATABRICKS:
    spark.sql(f"DROP TABLE {TG}")
    print("Tras DROP, ¿existe?", spark.catalog.tableExists(TG))
    try:
        spark.sql(f"UNDROP TABLE {TG}")            # solo tablas gestionadas, hasta 7 días
        print("Tras UNDROP, ¿existe?", spark.catalog.tableExists(TG), "| filas:", spark.table(TG).count())
    except Exception as e:
        print("UNDROP no disponible aquí:", str(e).splitlines()[0][:100])
else:
    import tempfile
    ruta_ext = str(Path(tempfile.gettempdir()) / "curso_de_externa" / "pedidos")
    shutil.rmtree(ruta_ext, ignore_errors=True)
    TE = f"{ESQ}.pedidos_externa"
    spark.sql(f"CREATE TABLE {TE} USING DELTA LOCATION '{ruta_ext}' AS SELECT id_pedido, canal FROM src_pedidos")
    print(TE, "→ tipo:", spark.sql(f"DESCRIBE EXTENDED {TE}").filter("col_name = 'Type'").first()["data_type"])
    spark.sql(f"DROP TABLE {TE}")
    print("Tras DROP de la externa, ¿siguen los archivos?", Path(ruta_ext, "_delta_log").exists())
''')

# 5
nb.md(f"""
## 5. Opciones al crear tablas

```sql
CREATE OR REPLACE TABLE pedidos_oro (
  id_pedido   BIGINT    NOT NULL COMMENT 'Identificador del pedido',
  fecha_hora  TIMESTAMP,
  dia         DATE      GENERATED ALWAYS AS (CAST(fecha_hora AS DATE)),   -- columna generada
  canal       STRING    DEFAULT 'tienda',                                  -- valor por defecto
  total       DECIMAL(12, 2),
  id_fila     BIGINT    GENERATED ALWAYS AS IDENTITY                       -- columna identidad (Databricks)
)
COMMENT 'Pedidos para el negocio'
CLUSTER BY (dia)
TBLPROPERTIES ('calidad' = 'oro');
```

| Opción | Para qué |
|---|---|
| `COMMENT` (tabla y columnas) | Documentación visible en Catalog Explorer y usada por la IA de Databricks (Genie, Assistant) |
| `NOT NULL`, `CHECK` | Calidad (Bloque 3) |
| `GENERATED ALWAYS AS (expr)` | Columna calculada automáticamente a partir de otras al escribir |
| `GENERATED ALWAYS AS IDENTITY` | Números únicos crecientes (claves sustitutas); no garantiza que sean consecutivos |
| `DEFAULT` | Valor si la escritura no da la columna (requiere la *feature* `allowColumnDefaults`) |
| `CLUSTER BY`, `PARTITIONED BY` | Distribución física (Bloque 3) |
| `TBLPROPERTIES` | Propiedades clave-valor (de Delta o propias) |

`INSERT INTO t (col1, col2) VALUES (...)` inserta valores literales; `INSERT INTO t SELECT ...` inserta el resultado
de una consulta. Si no indicas columnas, se asignan **por posición**; con `INSERT INTO t BY NAME SELECT ...`, **por
nombre**{sup(4)}.
""" + refs([(4, "INSERT", DBX + "sql/language-manual/sql-ref-syntax-dml-insert-into")]))
nb.code('''
TP = f"{ESQ}.pedidos_dia"
if EN_DATABRICKS:
    spark.sql(f"""
        CREATE OR REPLACE TABLE {TP} (
          id_pedido  BIGINT NOT NULL COMMENT 'Identificador del pedido',
          fecha_hora TIMESTAMP,
          dia        DATE GENERATED ALWAYS AS (CAST(fecha_hora AS DATE)),
          canal      STRING,
          estado     STRING
        )
        COMMENT 'Pedidos con columna generada (Bloque 4)'
    """)
else:
    # Delta de código abierto no acepta columnas generadas en el DDL SQL: usamos su API equivalente
    from delta import DeltaTable
    (DeltaTable.createOrReplace(spark).tableName(TP)
        .addColumn("id_pedido", "BIGINT", nullable=False, comment="Identificador del pedido")
        .addColumn("fecha_hora", "TIMESTAMP")
        .addColumn("dia", "DATE", generatedAlwaysAs="CAST(fecha_hora AS DATE)")
        .addColumn("canal", "STRING").addColumn("estado", "STRING")
        .comment("Pedidos con columna generada (Bloque 4)").execute())
# No damos 'dia': Delta la calcula
spark.sql(f"INSERT INTO {TP} (id_pedido, fecha_hora, canal, estado) SELECT id_pedido, fecha_hora, canal, estado FROM src_pedidos")
spark.sql(f"SELECT dia, COUNT(*) AS pedidos FROM {TP} GROUP BY dia ORDER BY dia").show(4)
''')

# 6
nb.md(f"""
## 6. Vistas: persistentes, temporales, globales y materializadas

Una **vista** es una consulta guardada con nombre: no almacena datos, se ejecuta cada vez que la consultas{sup(5)}.

| Tipo | Sintaxis | Vive en | Dura | Visible para |
|---|---|---|---|---|
| **Vista** (persistente) | `CREATE VIEW esquema.v AS ...` | Unity Catalog | Hasta que la borras | Quien tenga permisos |
| **Vista temporal** | `CREATE TEMP VIEW v AS ...` / `df.createOrReplaceTempView("v")` | La sesión de Spark | Lo que dure la sesión (notebook) | Solo esa sesión |
| **Vista temporal global** | `CREATE GLOBAL TEMP VIEW v` → se lee como `global_temp.v` | La aplicación Spark (cluster) | Hasta que se reinicia el cluster | Todas las sesiones del cluster (**no** en serverless) |
| **Vista materializada** | `CREATE MATERIALIZED VIEW esquema.mv AS ...` | Unity Catalog | Hasta que la borras | Quien tenga permisos |

Una **vista materializada**{sup(6)} sí **guarda** el resultado y se **actualiza** (de forma incremental cuando es
posible) con un pipeline gestionado por Databricks. Es ideal para la capa oro: consultas rápidas sobre agregados
costosos. La verás a fondo en los Bloques 11 y 14.

> 💡 **Para el examen:** vista = consulta guardada (sin datos, siempre fresca); vista materializada = resultado
> guardado y refrescado; vista temporal = solo en tu sesión; vista temporal global = base `global_temp`, compartida
> en el cluster.
""" + refs([(5, "What is a view?", DBX + "views/"),
            (6, "Materialized views", DBX + "views/materialized")]))
nb.code('''
# Vista persistente en el esquema de prueba
spark.sql(f"""
    CREATE OR REPLACE VIEW {ESQ}.v_ventas_canal
    COMMENT 'Pedidos completados por canal'
    AS SELECT canal, COUNT(*) AS pedidos FROM {TP} WHERE estado = 'completado' GROUP BY canal
""")
# Vista temporal (solo esta sesión)
spark.sql(f"CREATE OR REPLACE TEMP VIEW tv_cancelados AS SELECT * FROM {TP} WHERE estado = 'cancelado'")

spark.sql(f"SELECT * FROM {ESQ}.v_ventas_canal ORDER BY canal").show()
print("Cancelados (vista temporal):", spark.table("tv_cancelados").count())
spark.sql(f"SHOW TABLES IN {ESQ}").show()
spark.sql("SHOW VIEWS").filter("isTemporary").show()      # las vistas temporales no pertenecen a ningún esquema
''')
nb.md("""
Fíjate en la columna `isTemporary`: las vistas temporales aparecen sin esquema. Una vista persistente **sí** se ve en
Catalog Explorer y se puede compartir y dar permisos; una temporal desaparece al terminar la sesión.

Las vistas **siempre leen los datos actuales** de sus tablas: si insertamos un pedido completado nuevo, la vista lo
refleja sin hacer nada.
""")
nb.code('''
antes = spark.sql(f"SELECT SUM(pedidos) FROM {ESQ}.v_ventas_canal").first()[0]
spark.sql(f"INSERT INTO {TP} (id_pedido, fecha_hora, canal, estado) VALUES (999999, current_timestamp(), 'web', 'completado')")
despues = spark.sql(f"SELECT SUM(pedidos) FROM {ESQ}.v_ventas_canal").first()[0]
print(f"Pedidos completados según la vista: antes {antes}, después {despues}")
''')
nb.code('''
# Vistas temporales globales: solo en cómputo clásico o local (no en serverless)
try:
    spark.sql(f"CREATE OR REPLACE GLOBAL TEMP VIEW gv_canales AS SELECT DISTINCT canal FROM {TP}")
    print("Vista global creada. Se lee como global_temp.gv_canales:", spark.table("global_temp.gv_canales").count(), "filas")
except Exception as e:
    print("Vistas temporales globales no soportadas en este cómputo (serverless):", str(e).splitlines()[0][:90])
''')

# 7
nb.md(f"""
## 7. Spark SQL y la API de DataFrames: dos caras de lo mismo

En Databricks puedes escribir la misma transformación en **SQL** o con la **API de DataFrames** (PySpark). Ambas
generan el mismo plan y se ejecutan igual de rápido{sup(7)}.

| Operación | SQL | PySpark |
|---|---|---|
| Leer una tabla | `SELECT * FROM t` | `spark.table("t")` |
| Columnas | `SELECT a, b AS c` | `.select("a", F.col("b").alias("c"))` |
| Columna nueva | `SELECT *, x * 2 AS y` | `.withColumn("y", F.col("x") * 2)` |
| Renombrar / quitar | `SELECT * EXCEPT (x)` | `.withColumnRenamed("a", "b")`, `.drop("x")` |
| Filtrar | `WHERE canal = 'web'` | `.filter(F.col("canal") == "web")` o `.where("canal = 'web'")` |
| Agrupar | `GROUP BY canal` + `COUNT(*)` | `.groupBy("canal").agg(F.count("*"))` |
| Filtrar grupos | `HAVING COUNT(*) > 10` | `.filter(...)` después de `agg` |
| Ordenar / limitar | `ORDER BY x DESC LIMIT 5` | `.orderBy(F.desc("x")).limit(5)` |
| Unir | `JOIN ... ON ...` | `.join(otro, "clave", "left")` |
| Sin duplicados | `SELECT DISTINCT` | `.distinct()` / `.dropDuplicates([...])` |
| Pasar de uno a otro | `spark.sql("...")` devuelve un DataFrame | `df.createOrReplaceTempView("v")` lo hace visible en SQL |
""" + refs([(7, "Tutorial: Load and transform data using DataFrames", DBX + "getting-started/dataframes")]))
nb.md("**Pregunta:** ¿cuáles son las 3 categorías con más ingresos en pedidos completados? Primero en SQL:")
nb.code('''
top_sql = spark.sql("""
    SELECT p.categoria, ROUND(SUM(i.cantidad * i.precio_unitario), 2) AS ingresos
    FROM (SELECT estado, explode(items) AS i FROM src_pedidos) AS e
    JOIN src_productos AS p ON p.id_producto = e.i.id_producto
    WHERE e.estado = 'completado'
    GROUP BY p.categoria
    ORDER BY ingresos DESC
    LIMIT 3
""")
top_sql.show()
''')
nb.md("Y lo mismo con la API de DataFrames:")
nb.code('''
top_df = (spark.table("src_pedidos")
          .filter(F.col("estado") == "completado")
          .select(F.explode("items").alias("i"))
          .join(spark.table("src_productos"), F.col("i.id_producto") == F.col("id_producto"))
          .groupBy("categoria")
          .agg(F.round(F.sum(F.col("i.cantidad") * F.col("i.precio_unitario")), 2).alias("ingresos"))
          .orderBy(F.desc("ingresos"))
          .limit(3))
top_df.show()
print("¿Mismo resultado?", top_sql.collect() == top_df.collect())
''')

# 8
nb.md(f"""
## 8. Consultas parametrizadas y `IDENTIFIER`

**Nunca** construyas SQL pegando texto del usuario con `f"... WHERE canal = '{{canal}}'"`: es frágil y abre la puerta
a **inyección SQL**. Usa **marcadores de parámetros**{sup(8)}:

* Con nombre: `spark.sql("SELECT ... WHERE canal = :canal", args={{"canal": "web"}})`
* Para nombres de tablas o columnas, la cláusula **`IDENTIFIER(:nombre)`**.

En celdas `%sql` de un notebook también puedes usar parámetros con `:nombre` (aparecen como widgets) y variables de
sesión SQL (`DECLARE VARIABLE`, `SET VARIABLE`).
""" + refs([(8, "Parameter markers", DBX + "sql/language-manual/sql-ref-parameter-marker"),
            (9, "IDENTIFIER clause", DBX + "sql/language-manual/sql-ref-names-identifier-clause")]))
nb.code('''
def pedidos_por_canal(canal, desde):
    return spark.sql(
        "SELECT COUNT(*) AS n FROM IDENTIFIER(:tabla) WHERE canal = :canal AND fecha_hora >= :desde",
        args={"tabla": TP, "canal": canal, "desde": desde}).first()["n"]


for c in ["tienda", "web", "app", "web' OR '1'='1"]:      # el último sería una inyección: aquí es solo un texto
    print(f"{c!r:22} → {pedidos_por_canal(c, '2025-01-07')}")
''')

# 9
nb.md(f"""
## 9. Explorar metadatos: `SHOW`, `DESCRIBE` e `information_schema`

| Comando | Devuelve |
|---|---|
| `SHOW CATALOGS` / `SHOW SCHEMAS IN c` / `SHOW TABLES IN c.s` / `SHOW VIEWS IN c.s` | Listas de objetos |
| `DESCRIBE TABLE t` / `DESCRIBE EXTENDED t` | Columnas, tipos, comentarios; con `EXTENDED`, tipo (MANAGED/EXTERNAL/VIEW), propietario, ubicación |
| `DESCRIBE DETAIL t` | Metadatos de Delta (archivos, tamaño, clustering) |
| `SHOW CREATE TABLE t` | La sentencia `CREATE` equivalente |
| `SHOW TBLPROPERTIES t` | Propiedades |
| `catalogo.information_schema.tables`, `.columns`, `.views`... | Vistas estándar SQL sobre los metadatos del catálogo{sup(10)} |
""" + refs([(10, "Information schema", DBX + "sql/language-manual/sql-ref-information-schema")]))
nb.code('''
spark.sql(f"DESCRIBE TABLE {TP}").show(truncate=40)
if EN_DATABRICKS:
    print(spark.sql(f"SHOW CREATE TABLE {TP}").first()[0])   # Delta de código abierto no lo soporta
    spark.sql(f"""
        SELECT table_name, table_type, comment
        FROM {CATALOGO}.information_schema.tables
        WHERE table_schema = 'b04_demo' ORDER BY table_name
    """).show(truncate=50)
''')

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Nombres de **tres niveles** en código de producción; catálogos por entorno (`dev`, `prod`).
* Tablas **gestionadas** por defecto; externas solo cuando otros sistemas necesitan los archivos por ruta.
* **Comentarios** en tablas y columnas (documentan y mejoran la IA de Databricks).
* **Vistas** para exponer subconjuntos o lógica reutilizable; **vistas materializadas** para agregados costosos.
* Consultas **parametrizadas** (`:param`, `IDENTIFIER`) en lugar de concatenar texto.

### ❌ Malas prácticas

* `DROP TABLE` sobre una tabla gestionada "para recrearla" (pierdes historial y permisos): usa `CREATE OR REPLACE`.
* Depender de vistas temporales globales (no existen en serverless).
* Esquemas "cajón de sastre" con cientos de tablas sin convención de nombres.
* SQL construido con *f-strings* a partir de entradas de usuarios.

### 💡 Tips para el examen

* **Gestionada**: `DROP` borra datos (recuperable con `UNDROP` 7 días). **Externa**: `DROP` deja los archivos;
  requiere `LOCATION` en una *external location*.
* `SCHEMA` = `DATABASE`. `DROP SCHEMA ... CASCADE` borra su contenido.
* Vista = consulta guardada; vista materializada = resultado guardado; temporal = sesión; global temporal =
  `global_temp`, cluster.
* `DESCRIBE EXTENDED` → `Type`: MANAGED, EXTERNAL o VIEW.
* SQL y DataFrames producen el **mismo plan**: elige el que haga el código más claro.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · ¿Dónde estoy y qué hay?

Lista las tablas y vistas del esquema `ESQ` y muestra, para cada una, si es temporal.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`SHOW TABLES IN esquema` devuelve `database`, `tableName` e `isTemporary`. Las vistas persistentes aparecen como
tablas más (para saber si es vista, usa `DESCRIBE EXTENDED` o `information_schema.tables`).
</details>""")
nb.code('''
for fila in spark.sql(f"SHOW TABLES IN {ESQ}").collect():
    print(f"{fila['tableName']:20} temporal={fila['isTemporary']}")
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Una tabla de clientes bien documentada

Crea `ESQ.clientes` con columnas explícitas (`id_cliente INT NOT NULL`, `nombre STRING`, `email STRING`,
`segmento STRING`), un comentario en la tabla y en `email`, e insértale los datos de `src_clientes` con el email
normalizado (`lower(trim(email))`).
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Definir las columnas explícitamente da control sobre tipos, nulos y comentarios. `INSERT INTO ... SELECT` asigna
por posición, así que el orden del `SELECT` debe coincidir con el de la tabla.
</details>""")
nb.code('''
spark.sql(f"""
    CREATE OR REPLACE TABLE {ESQ}.clientes (
      id_cliente INT NOT NULL,
      nombre     STRING,
      email      STRING COMMENT 'Email normalizado: minúsculas y sin espacios',
      segmento   STRING
    ) COMMENT 'Clientes de TiendaDatos (plata)'
""")
spark.sql(f"""
    INSERT INTO {ESQ}.clientes
    SELECT CAST(id_cliente AS INT), nombre, lower(trim(email)), segmento FROM src_clientes
""")
spark.sql(f"DESCRIBE TABLE {ESQ}.clientes").show(truncate=50)
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Vista persistente sobre dos tablas

Crea la vista `ESQ.v_pedidos_clientes` que una `pedidos_dia` con `clientes` y devuelva, por `segmento`, el número de
pedidos completados. Después, actualiza un cliente a segmento `oro` y comprueba que la vista cambia sola.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La vista guarda la **consulta**, no el resultado: cada lectura vuelve a ejecutar el `JOIN` sobre los datos actuales.
Por eso el cambio en `clientes` aparece sin "refrescar" nada (a diferencia de una tabla creada con CTAS).

⚠️ Una vista **persistente** no puede depender de una vista **temporal** (`src_pedidos` desaparece con la sesión).
Por eso primero guardamos los pedidos con su cliente en una tabla y la vista se apoya en ella.
</details>""")
nb.code('''
spark.sql(f"CREATE OR REPLACE TABLE {ESQ}.pedidos_cliente AS SELECT id_pedido, id_cliente, estado FROM src_pedidos")
spark.sql(f"""
    CREATE OR REPLACE VIEW {ESQ}.v_pedidos_clientes AS
    SELECT c.segmento, COUNT(*) AS pedidos
    FROM {ESQ}.pedidos_cliente AS p JOIN {ESQ}.clientes AS c ON p.id_cliente = c.id_cliente
    WHERE p.estado = 'completado'
    GROUP BY c.segmento
""")
spark.sql(f"SELECT * FROM {ESQ}.v_pedidos_clientes ORDER BY segmento").show()
spark.sql(f"UPDATE {ESQ}.clientes SET segmento = 'oro' WHERE id_cliente = 140")
spark.sql(f"SELECT * FROM {ESQ}.v_pedidos_clientes ORDER BY segmento").show()
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Resúmenes por canal con nombres dinámicos

Escribe `crear_resumen(canal)` que cree (o reemplace) la tabla `ESQ.resumen_<canal>` con el número de pedidos y el
número de clientes distintos de ese canal, usando **solo** marcadores de parámetros (`:canal`) e `IDENTIFIER` (sin
meter el canal en el texto SQL). Devuelve la fila creada.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`IDENTIFIER(:t)` permite que el **nombre** de la tabla sea un parámetro, y `:canal` el **valor** del filtro. Así el
código es seguro y reutilizable. El nombre completo lo armamos en Python (es nuestro, no del usuario).
</details>""")
nb.code('''
def crear_resumen(canal):
    destino = f"{ESQ}.resumen_{canal}"
    spark.sql("""
        CREATE OR REPLACE TABLE IDENTIFIER(:destino) AS
        SELECT :canal AS canal, COUNT(*) AS pedidos, COUNT(DISTINCT id_cliente) AS clientes
        FROM src_pedidos WHERE canal = :canal
    """, args={"destino": destino, "canal": canal})
    return spark.table(destino).first()


for c in ["tienda", "web", "app"]:
    print(crear_resumen(c))
''')

nb.md("Limpieza: borramos el esquema de prueba con todo su contenido.")
nb.code('''
spark.sql(f"DROP SCHEMA IF EXISTS {ESQ} CASCADE")
print("🧹 Esquema", ESQ, "eliminado")
''')

nb.md("""
## 12. Resumen

* Unity Catalog: `catalogo.esquema.objeto`; `USE CATALOG`/`USE SCHEMA`; `SCHEMA` = `DATABASE`.
* **Gestionadas** (UC gestiona los archivos; `DROP` borra datos; `UNDROP` 7 días) frente a **externas**
  (`LOCATION` en una *external location*; `DROP` deja los archivos).
* Opciones de tabla: `COMMENT`, `NOT NULL`, `CHECK`, columnas **generadas**, **identidad**, `DEFAULT`,
  `CLUSTER BY`, `TBLPROPERTIES`.
* Vistas: persistentes (UC), temporales (sesión), temporales globales (`global_temp`, no serverless) y
  **materializadas** (resultado guardado y refrescado).
* SQL ⇄ DataFrames: mismo plan; `spark.sql`, `createOrReplaceTempView`; parámetros `:p` e `IDENTIFIER`.

**Siguiente:** `B04_guia_teorica.pdf` → `B04_ejercicios.ipynb` → `B04_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
