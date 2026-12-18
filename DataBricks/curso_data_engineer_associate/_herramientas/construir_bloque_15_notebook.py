"""Construye el notebook de teoría del Bloque 15 · Calidad de datos."""
from pathlib import Path

from codigo_bloques import PREP_B15
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_15_calidad_datos" / "B15_teoria_calidad_datos.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 15 · Calidad de datos: reglas, cuarentena, restricciones y expectativas

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio (requiere los Bloques 10 y 14)
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Reconocer las **dimensiones** de la calidad de datos y **perfilar** una tabla.
2. Escribir reglas de calidad como expresiones SQL, medirlas y separar los datos malos en **cuarentena**.
3. Usar las **restricciones de Delta** (`NOT NULL`, `CHECK`) y las claves informativas de Unity Catalog.
4. Entender el **schema enforcement** y la evolución de esquema como defensa de calidad.
5. Dominar las **expectativas** de los pipelines: *warn*, `DROP ROW`, `FAIL UPDATE`, varias a la vez y cuarentena.
6. Conocer el **monitoreo de calidad** de Databricks.

## 🧭 Relación con el examen

* Sección **3 · Data Transformation and Modeling (22 %)**: objetivo 3.7 (calidad de datos) y 3.1 (limpieza en
  plata).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. Dimensiones de la calidad y perfilado
3. Reglas de calidad medibles
4. Patrón de cuarentena
5. Integridad referencial
6. Restricciones de Delta
7. Schema enforcement y evolución
8. Expectativas en pipelines declarativos
9. Monitoreo de calidad
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("La preparación crea tres tablas bronce con los datos tal como llegan: clientes (`CB`), pedidos (`PB`) y pagos "
      "(`PGB`), y define los nombres de las tablas que crearemos (`CP`, `CQ`, `PP`).")
nb.code('PREFIJO = "b15"')
nb.code(PREP_B15)

# 2
nb.md(f"""
## 2. Dimensiones de la calidad y perfilado

| Dimensión | Pregunta | Ejemplo en nuestros datos |
|---|---|---|
| **Completitud** | ¿Faltan valores? | Clientes sin email, pedidos sin cliente |
| **Validez** | ¿Cumple formato y rango? | Emails con mayúsculas o espacios, fechas en dos formatos |
| **Unicidad** | ¿Hay duplicados? | Clientes y pedidos repetidos |
| **Consistencia** | ¿Coincide entre sistemas? | `canal` en mayúsculas y minúsculas |
| **Integridad referencial** | ¿Existe lo referenciado? | Pagos de pedidos que no existen |
| **Actualidad** | ¿Llega a tiempo? | Retraso de la última carga |

Antes de escribir reglas, **perfila** los datos: nulos, distintos, mínimos y máximos. En Databricks, `display(df)`
tiene la pestaña **Data profile** y `dbutils.data.summarize(df)` hace lo mismo con código{sup(1)}.
""" + refs([(1, "Data profiles in notebooks", DBX + "notebooks/notebook-outputs#data-profiles")]))
nb.code('''
c = spark.table(CB)
nulos = c.select([F.sum(F.col(x).isNull().cast("int")).alias(x) for x in c.columns])
display(nulos)
print("Filas:", c.count(), "| ids distintos:", c.select("id_cliente").distinct().count())
''')
nb.code('''
display(c.select("email", "edad", "fecha_registro").summary("count", "min", "max"))
print("Emails con mayúsculas o espacios:", c.filter("email <> lower(trim(email))").count())
print("Fechas con formato dd/MM/yyyy:", c.filter("fecha_registro LIKE '__/__/____'").count())
''')

# 3
nb.md("""
## 3. Reglas de calidad medibles

Una **regla** es una expresión SQL booleana que una fila buena cumple. Guardarlas en un diccionario permite medirlas,
documentarlas y reutilizarlas (igual que las expectativas de un pipeline).

Primero **limpiamos** lo que se puede corregir sin perder información (duplicados exactos, mayúsculas y espacios del
email, dos formatos de fecha) y después **validamos** lo que no se puede corregir.
""")
nb.code('''
clientes = (spark.table(CB).drop("_archivo").dropDuplicates()
            .select(F.col("id_cliente").cast("bigint").alias("id_cliente"), "nombre",
                    F.lower(F.trim("email")).alias("email"),
                    F.expr("try_cast(edad AS INT)").alias("edad"), "ciudad", "codigo_pais",
                    F.coalesce(F.to_date(F.try_to_timestamp("fecha_registro", F.lit("yyyy-MM-dd"))),
                               F.to_date(F.try_to_timestamp("fecha_registro", F.lit("dd/MM/yyyy"))))
                    .alias("fecha_registro"),
                    "segmento"))

REGLAS_CRITICAS = {                       # si fallan, la fila va a cuarentena
    "id_informado": "id_cliente IS NOT NULL",
    "email_informado": "email IS NOT NULL",
    "email_formato": "email RLIKE '^[a-z0-9._-]+@[a-z0-9.-]+[.][a-z]+$'",
    "fecha_valida": "fecha_registro IS NOT NULL",
    "segmento_valido": "segmento IN ('estandar', 'plata', 'oro')",
}
REGLAS_AVISO = {                          # solo se miden (como una expectativa "warn")
    "edad_informada": "edad IS NOT NULL",
    "edad_rango": "edad BETWEEN 18 AND 100",
}


def evaluar(df, reglas):
    """Filas que cumplen y que fallan cada regla. Un resultado NULL cuenta como fallo."""
    total = df.count()
    filas = []
    for nombre, expr in reglas.items():
        ok = df.filter(F.coalesce(F.expr(expr), F.lit(False))).count()
        filas.append((nombre, expr, ok, total - ok))
    return spark.createDataFrame(filas, "regla STRING, expresion STRING, correctas BIGINT, fallidas BIGINT")


display(evaluar(clientes, {**REGLAS_CRITICAS, **REGLAS_AVISO}))
''')
nb.md("""
> ⚠️ **NULL** en una regla: `edad BETWEEN 18 AND 100` da `NULL` si la edad es nula. Decide siempre qué significa
> (aquí, fallo) y escríbelo explícito con `coalesce` o con `IS NOT NULL AND ...`.
""")

# 4
nb.md(f"""
## 4. Patrón de cuarentena

En vez de borrar las filas malas, se guardan en una tabla de **cuarentena** con el motivo{sup(2)}. Así:

* plata solo recibe datos buenos;
* nadie pierde información (se puede corregir el origen y reprocesar);
* se puede medir la calidad en el tiempo.

Creamos plata con su esquema explícito (con `id_cliente NOT NULL`, lo usaremos en la sección 6) y le añadimos las
filas buenas.
""" + refs([(2, "Quarantine invalid records", DBX + "ldp/expectation-patterns#quarantine-invalid-records")]))
nb.code('''
fallos = F.filter(F.array(*[F.when(~F.coalesce(F.expr(e), F.lit(False)), F.lit(n))
                            for n, e in REGLAS_CRITICAS.items()]), lambda x: x.isNotNull())
evaluado = clientes.withColumn("reglas_fallidas", fallos)

spark.sql(f"""CREATE OR REPLACE TABLE {CP} (
    id_cliente BIGINT NOT NULL, nombre STRING, email STRING, edad INT, ciudad STRING, codigo_pais STRING,
    fecha_registro DATE, segmento STRING) COMMENT 'Clientes limpios y validados'""")
evaluado.filter(F.size("reglas_fallidas") == 0).drop("reglas_fallidas").write.mode("append").saveAsTable(CP)
guardar(evaluado.filter(F.size("reglas_fallidas") > 0).withColumn("_cuarentena", F.current_timestamp()), CQ)
print("Plata:", spark.table(CP).count(), "| cuarentena:", spark.table(CQ).count())
display(spark.table(CQ).groupBy("reglas_fallidas").count())
''')
nb.md("Una regla de **aviso** no separa filas, pero conviene vigilarla. En plata quedan clientes sin edad:")
nb.code('''
display(evaluar(spark.table(CP), REGLAS_AVISO))
''')

# 5
nb.md("""
## 5. Integridad referencial

Una clave foránea debe apuntar a algo que existe. Con un **anti join** se encuentran los huérfanos: pagos cuyo
pedido no está en los pedidos.
""")
nb.code('''
pedidos_ids = spark.table(PB).select(F.col("id_pedido").cast("string").alias("id_pedido")).distinct()
huerfanos = spark.table(PGB).join(pedidos_ids, "id_pedido", "left_anti")
print("Pagos sin pedido:", huerfanos.count(), "de", spark.table(PGB).count())
display(huerfanos.limit(5))
''')
nb.md("""
¿Qué hacer con ellos? Depende del negocio: cuarentena, esperar a que llegue el pedido (datos que llegan tarde) o
crear un "miembro desconocido" en la dimensión. Lo importante es **medirlo** y decidirlo, no ignorarlo.
""")

# 6
nb.md(f"""
## 6. Restricciones de Delta

Delta valida reglas **en cada escritura**: si una fila no las cumple, **la transacción entera falla** y no se
escribe nada{sup(3)}.

| Restricción | Cómo | Se aplica |
|---|---|---|
| `NOT NULL` | `ALTER TABLE t ALTER COLUMN c SET NOT NULL` | Sí |
| `CHECK` | `ALTER TABLE t ADD CONSTRAINT nombre CHECK (expr)` | Sí |
| `PRIMARY KEY` / `FOREIGN KEY` | `ALTER TABLE t ADD CONSTRAINT pk PRIMARY KEY (c)` | **No**: son informativas (Unity Catalog) |

Al añadir un `CHECK` (o un `NOT NULL`), Delta comprueba las filas que ya existen: si alguna no cumple, el
`ALTER TABLE` falla. Nuestra tabla plata ya tiene `id_cliente NOT NULL` desde su creación.
""" + refs([(3, "Constraints on Databricks", DBX + "tables/constraints")]))
nb.code('''
if EN_DATABRICKS:   # en Databricks también se puede añadir NOT NULL a una columna existente
    spark.sql(f"ALTER TABLE {CP} ALTER COLUMN email SET NOT NULL")
spark.sql(f"ALTER TABLE {CP} ADD CONSTRAINT segmento_valido CHECK (segmento IN ('estandar', 'plata', 'oro'))")
spark.sql(f"ALTER TABLE {CP} ADD CONSTRAINT email_con_arroba CHECK (email LIKE '%@%')")
display(spark.sql(f"SHOW TBLPROPERTIES {CP}").filter("key LIKE 'delta.constraints%'"))
''')
nb.code('''
import re


def intentar(sql):
    """Ejecuta una sentencia y muestra si funcionó o la clase de error."""
    try:
        spark.sql(sql)
        print("✅ Correcto")
    except Exception as e:
        clase = re.search(r"\\[([A-Z_]+)\\]", str(e))
        print("❌", clase.group(1) if clase else type(e).__name__)


intentar(f"""INSERT INTO {CP} VALUES (9001, 'Prueba', 'prueba@correo.example', 30, 'Lima', 'PE',
             DATE'2025-01-01', 'diamante')""")                                 # segmento inválido
intentar(f"""INSERT INTO {CP} VALUES (NULL, 'Prueba', 'prueba@correo.example', 30, 'Lima', 'PE',
             DATE'2025-01-01', 'oro')""")                                      # id nulo
intentar(f"ALTER TABLE {CP} ADD CONSTRAINT edad_adulta CHECK (edad >= 18)")   # hay edades nulas
print("Filas en plata (sin cambios):", spark.table(CP).count())
''')
nb.md("""
El último `ALTER TABLE` falla porque hay clientes con edad **nula**: en un `CHECK` de Delta, una fila cuya expresión
da `NULL` **no cumple**. Si las edades nulas son aceptables, la regla correcta es `edad IS NULL OR edad >= 18`.

En Unity Catalog también puedes declarar claves **informativas** (`PRIMARY KEY`, `FOREIGN KEY`): documentan el
modelo y ayudan al optimizador y a las herramientas de BI, pero **no impiden** duplicados.
""")
nb.code('''
intentar(f"ALTER TABLE {CP} ADD CONSTRAINT edad_adulta CHECK (edad IS NULL OR edad >= 18)")
if EN_DATABRICKS:   # las claves informativas son de Unity Catalog
    intentar(f"ALTER TABLE {CP} ADD CONSTRAINT pk_clientes PRIMARY KEY (id_cliente)")
    display(spark.sql(f"DESCRIBE TABLE EXTENDED {CP}").filter("col_name LIKE '%pk_%' OR data_type LIKE '%PRIMARY%'"))
spark.sql(f"ALTER TABLE {CP} DROP CONSTRAINT IF EXISTS email_con_arroba")
''')

# 7
nb.md(f"""
## 7. Schema enforcement y evolución

Delta rechaza escrituras cuyo esquema no coincide con el de la tabla (**schema enforcement**): columnas que no
existen o tipos incompatibles. Es una defensa de calidad: un cambio inesperado en el origen no "ensucia" la tabla en
silencio{sup(4)}.

* `option("mergeSchema", "true")` (o `ALTER TABLE ... ADD COLUMN`) permite **añadir** columnas nuevas a propósito.
* En la ingesta, Auto Loader y `read_files` guardan lo que no encaja en **`_rescued_data`** (Bloque 7).
""" + refs([(4, "Schema enforcement", DBX + "tables/schema-enforcement")]))
nb.code('''
nuevo = spark.table(CP).limit(1).withColumn("telefono", F.lit("+57 300 000 0000"))
try:
    nuevo.write.mode("append").saveAsTable(CP)
except Exception as e:
    print("❌ Rechazado:", type(e).__name__, "|", str(e).splitlines()[0][:140])

nuevo.write.mode("append").option("mergeSchema", "true").saveAsTable(CP)
print("Columnas ahora:", spark.table(CP).columns[-2:])
spark.sql(f"DELETE FROM {CP} WHERE telefono IS NOT NULL")   # quitamos la fila de prueba
''')

# 8
nb.md(f"""
## 8. Expectativas en pipelines declarativos

En un pipeline (Bloque 14), las reglas se declaran como **expectativas** y sus métricas quedan en el event log{sup(5)}:

| Acción | SQL | Python | Qué pasa con la fila mala |
|---|---|---|---|
| Aviso (por defecto) | `EXPECT (expr)` | `@dp.expect` | Se escribe; se cuenta |
| Descartar | `EXPECT (expr) ON VIOLATION DROP ROW` | `@dp.expect_or_drop` | No se escribe; se cuenta |
| Fallar | `EXPECT (expr) ON VIOLATION FAIL UPDATE` | `@dp.expect_or_fail` | La actualización falla (sin escribir el lote) |

Varias a la vez en Python, con un diccionario como el nuestro:

```python
@dp.table
@dp.expect_all(REGLAS_AVISO)                  # aviso
@dp.expect_all_or_drop(REGLAS_CRITICAS)       # descarta si falla cualquiera
def clientes_plata():
    return spark.readStream.table("clientes_bronce")
```

**Cuarentena en un pipeline**: una tabla con las filas que cumplen todas las reglas y otra con las que no (invirtiendo
la condición), o una sola tabla con una columna `es_valido` que luego se filtra:

```sql
CREATE OR REFRESH STREAMING TABLE clientes_cuarentena AS
SELECT * FROM STREAM(clientes_bronce)
WHERE NOT (email IS NOT NULL AND segmento IN ('estandar', 'plata', 'oro'));
```

Diferencias con las restricciones de Delta: una expectativa puede **dejar pasar** o **descartar** filas y siempre
**mide**; un `CHECK` de Delta solo puede **rechazar toda la escritura**.
""" + refs([(5, "Manage data quality with pipeline expectations", DBX + "ldp/expectations")]))

# 9
nb.md(f"""
## 9. Monitoreo de calidad

Databricks ofrece **Data quality monitoring** sobre tablas de Unity Catalog{sup(6)}:

* **Detección de anomalías** a nivel de esquema: vigila la **actualidad** (*freshness*: ¿se actualizó cuando
  debía?) y la **completitud** (¿llegó el volumen esperado?) de las tablas, sin configurar reglas.
* **Perfilado de datos** (*data profiling*, antes *Lakehouse Monitoring*): calcula estadísticas por columna en el
  tiempo y **deriva** (*drift*) en tablas de métricas, con un dashboard y alertas.

Se activan desde **Catalog Explorer** (pestaña *Quality*) y sus resultados son tablas que se pueden consultar con SQL
o usar en alertas.
""" + refs([(6, "Data quality monitoring", DBX + "data-quality-monitoring/")]))

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Perfilar antes de escribir reglas; reglas como expresiones SQL guardadas en un solo lugar.
* Limpiar lo corregible (formato) y poner en cuarentena lo que no; medir siempre.
* `CHECK` y `NOT NULL` en tablas plata y oro para lo que **nunca** debe pasar.
* Decidir explícitamente qué hacer con los `NULL` en cada regla.

### ❌ Malas prácticas

* Borrar filas malas sin dejar rastro.
* Usar `FAIL UPDATE` para reglas que fallan a menudo (el pipeline se detiene cada vez).
* Confiar en `PRIMARY KEY` para evitar duplicados (es informativa).
* Activar `mergeSchema` siempre "por si acaso" (se cuelan columnas no deseadas).

### 💡 Tips para el examen

* Expectativas: *warn* (por defecto, escribe y cuenta), `DROP ROW` (descarta y cuenta), `FAIL UPDATE` (falla).
* Métricas de expectativas: **event log** del pipeline.
* `CHECK` de Delta: si una fila no cumple, falla **toda** la transacción; al añadirlo se validan las filas existentes.
* PK/FK en Unity Catalog: informativas, no se aplican. `NOT NULL` y `CHECK`: sí se aplican.
* Schema enforcement rechaza columnas nuevas; `mergeSchema` las permite.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Duplicados de pedidos

¿Cuántas filas de `PB` son repeticiones de un pedido ya visto? ¿Son duplicados exactos?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Se compara el total de filas con los `id_pedido` distintos y con las filas distintas (sin la columna `_archivo`,
que cambia entre archivos). Si coinciden, los repetidos son exactos y basta `dropDuplicates()`.
</details>""")
nb.code('''
p = spark.table(PB)
print("Filas:", p.count(), "| ids distintos:", p.select("id_pedido").distinct().count(),
      "| filas distintas:", p.drop("_archivo").distinct().count())
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Reglas para pedidos

Escribe reglas para los pedidos y mídelas: cliente informado, todas las cantidades positivas, descuento entre 0 y
0,5 y canal válido después de normalizarlo.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`forall(items, x -> x.cantidad > 0)` comprueba todos los elementos de un array. Reutilizamos `evaluar()`.
</details>""")
nb.code('''
REGLAS_PEDIDOS = {
    "cliente_informado": "id_cliente IS NOT NULL",
    "cantidades_positivas": "forall(items, x -> x.cantidad > 0)",
    "descuento_valido": "descuento BETWEEN 0 AND 0.5",
    "canal_valido": "lower(trim(canal)) IN ('app', 'tienda', 'web')",
}
display(evaluar(spark.table(PB).dropDuplicates(["id_pedido"]), REGLAS_PEDIDOS))
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Plata de pedidos con restricciones

Crea `PP` con los pedidos sin duplicados que cumplen `cliente_informado` y añade un `CHECK` para que ningún pedido
nuevo llegue sin cliente. Prueba que la restricción funciona.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El filtro garantiza que el `ALTER TABLE ... ADD CONSTRAINT` no falle con las filas existentes; desde entonces Delta
rechaza cualquier escritura que lo incumpla.
</details>""")
nb.code('''
guardar(spark.table(PB).dropDuplicates(["id_pedido"]).filter("id_cliente IS NOT NULL").drop("items"), PP)
spark.sql(f"ALTER TABLE {PP} ADD CONSTRAINT cliente_informado CHECK (id_cliente IS NOT NULL)")
intentar(f"INSERT INTO {PP} SELECT * FROM {PP} LIMIT 1")                                     # cumple
intentar(f"INSERT INTO {PP} SELECT id_pedido, fecha_hora, NULL, canal, id_tienda, estado, metodo_pago, "
         f"descuento, _archivo FROM {PP} LIMIT 1")                                           # no cumple
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Informe de calidad

Construye un informe con una fila por tabla y regla (`tabla`, `regla`, `fallidas`, `porcentaje`) para clientes
(reglas críticas y de aviso) y pedidos, ordenado de peor a mejor.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Se reutiliza `evaluar()` y se unen los resultados. Guardado cada día (con la fecha), este informe muestra la
evolución de la calidad: es la idea de las tablas de métricas del monitoreo de calidad.
</details>""")
nb.code('''
informe = (evaluar(clientes, {**REGLAS_CRITICAS, **REGLAS_AVISO}).withColumn("tabla", F.lit("clientes"))
           .unionByName(evaluar(spark.table(PB).dropDuplicates(["id_pedido"]), REGLAS_PEDIDOS)
                        .withColumn("tabla", F.lit("pedidos")))
           .withColumn("porcentaje", F.round(100 * F.col("fallidas") / (F.col("correctas") + F.col("fallidas")), 2))
           .select("tabla", "regla", "fallidas", "porcentaje").orderBy(F.desc("porcentaje")))
display(informe)
''')

nb.md("Limpieza: borramos las tablas del bloque.")
nb.code('''
for t in [CB, PB, PGB, CP, CQ, PP]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas del Bloque 15 eliminadas")
''')

nb.md("""
## 12. Resumen

* Dimensiones: completitud, validez, unicidad, consistencia, integridad referencial y actualidad. Perfilar primero.
* Reglas = expresiones SQL medibles; limpiar lo corregible y poner en **cuarentena** el resto, con el motivo.
* Delta: `NOT NULL` y `CHECK` se aplican (falla toda la escritura); PK/FK son informativas.
* Schema enforcement rechaza esquemas distintos; `mergeSchema` añade columnas a propósito.
* Expectativas: *warn*, `DROP ROW`, `FAIL UPDATE`; métricas en el event log. Monitoreo: anomalías y perfilado.

**Siguiente:** `B15_guia_teorica.pdf` → `B15_ejercicios.ipynb` → `B15_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
