"""Construye el notebook de teoría del Bloque 19 · Pruebas de pipelines de datos."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B19
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 19
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Distinguir **pruebas unitarias**, **de integración** y **expectativas** de calidad.",
    "Escribir transformaciones **testeables**: funciones puras y `DataFrame.transform`.",
    "Comparar DataFrames y esquemas con `assertDataFrameEqual` y `assertSchemaEqual`.",
    "Organizar y ejecutar pruebas con **pytest** (fixtures, parametrize) en Databricks y desde el IDE.",
    "Depurar código de datos en notebooks.",
], [
    "Preparación del entorno",
    "Por qué y qué probar",
    "Código testeable",
    "assertDataFrameEqual",
    "assertSchemaEqual",
    "pytest: estructura, fixtures y parametrize",
    "Pruebas de integración",
    "Depuración en notebooks",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b19", PREP_B19, """
La preparación crea un **mini proyecto** en una carpeta temporal, como el de un repositorio:

* `transformaciones.py`: las funciones que vamos a probar (`limpiar_pedidos`, `total_por_ciudad`, `con_impuesto`).
* `conftest.py`: la *fixture* `spark` que comparten las pruebas.

`escribir(nombre, código)` añade archivos (por ejemplo `test_*.py`) y `ejecutar_pytest()` ejecuta pytest sobre la
carpeta y devuelve 0 si todo pasa o 1 si algo falla. Si pytest no está instalado, la preparación lo instala.
""")

# 2
nb.md(f"""
## 2. Por qué y qué probar

Un error en un pipeline no lanza una excepción: escribe **datos incorrectos** que alguien usa para decidir. Las
pruebas lo detectan **antes de desplegar**{sup(1)}.

| Tipo | Qué comprueba | Datos | Cuándo |
|---|---|---|---|
| **Unitaria** | Una función de transformación | Inventados, en memoria, pocas filas | En cada cambio (CI) |
| **Integración** | Que las piezas funcionan juntas: lee, transforma y escribe | Tablas pequeñas en un esquema de pruebas | Antes de desplegar (CI/CD) |
| **De extremo a extremo** | El job o pipeline completo en un entorno como producción | Copia o muestra realista | Antes de pasar a producción |
| **Expectativas** | La calidad de los datos reales en ejecución | Los de producción | Siempre, dentro del pipeline (Bloque 11) |

> 🎯 Pruebas = el **código** hace lo que debe. Expectativas = los **datos** que llegan son válidos. Se complementan.
""" + refs([(1, "Unit testing for notebooks", DBX + "notebooks/testing")]))
casos(nb, N, "tipo_prueba")

# 3
nb.md("""
## 3. Código testeable

Una función se prueba fácil si **recibe un DataFrame y devuelve otro**, sin leer ni escribir tablas:

* La lógica va en archivos `.py` (módulos), no mezclada con `spark.read` y `write` en un notebook.
* Los parámetros (fechas, tasas, umbrales) entran como argumentos, no como variables globales o widgets.
* `DataFrame.transform(f)` encadena funciones: `df.transform(limpiar).transform(con_impuesto(0.19))`.
* El notebook o la tarea del job **orquesta**: lee, llama a las funciones y escribe.
""")
nb.code('''
t = importar_transformaciones()
resultado = (pedidos_crudos()
             .transform(t.limpiar_pedidos)
             .transform(t.con_impuesto(0.19)))
resultado.orderBy("id_pedido").show()
''')
nb.md("""
De 6 filas quedan 3: se quitó el duplicado del pedido 1, el monto negativo (3) y el monto cero (5); los emails están en
minúsculas y sin espacios y las ciudades en formato título. Cada una de esas reglas es un caso de prueba.
""")
casos(nb, N, "que_probar")

# 4
nb.md(f"""
## 4. assertDataFrameEqual

`pyspark.testing.assertDataFrameEqual(actual, esperado)` compara esquema y filas y, si no coinciden, lanza
`PySparkAssertionError` con las diferencias{sup(2)}. Opciones:

| Parámetro | Por defecto | Para qué |
|---|---|---|
| `checkRowOrder` | `False` | `True` si el orden importa (pruebas de `orderBy`) |
| `rtol`, `atol` | `1e-5`, `1e-8` | Tolerancia para números de coma flotante |
| `ignoreNullable` | `True` | No comparar la nulabilidad del esquema |
| `ignoreColumnOrder`, `ignoreColumnName`, `ignoreColumnType` | `False` | Relajar la comparación del esquema (Spark 4.0+) |

El esperado puede ser un DataFrame, una lista de `Row` o un DataFrame de pandas.
""" + refs([(2, "pyspark.testing.assertDataFrameEqual", "https://spark.apache.org/docs/latest/api/python/reference/"
          "api/pyspark.testing.assertDataFrameEqual.html")]))
nb.code('''
esperado = spark.createDataFrame([("Bogotá", 120.0, 1), ("Cali", 40.25, 1), ("Medellín", 80.5, 1)],
                                 "ciudad STRING, total DOUBLE, pedidos BIGINT")
actual = t.total_por_ciudad(t.limpiar_pedidos(pedidos_crudos()))
assertDataFrameEqual(actual, esperado)          # sin importar el orden de las filas
print("✅ Iguales")
''')
nb.code('''
mal = spark.createDataFrame([("Bogotá", 120.0, 1), ("Cali", 45.25, 1), ("Medellín", 80.5, 1)],
                            "ciudad STRING, total DOUBLE, pedidos BIGINT")
try:
    assertDataFrameEqual(actual, mal)
except PySparkAssertionError as e:
    print(str(e)[:700])
''')
nb.code('''
casi = spark.createDataFrame([("Bogotá", 120.0000001, 1), ("Cali", 40.25, 1), ("Medellín", 80.5, 1)],
                             "ciudad STRING, total DOUBLE, pedidos BIGINT")
assertDataFrameEqual(actual, casi)             # dentro de la tolerancia rtol
print("✅ Iguales dentro de la tolerancia")
try:
    assertDataFrameEqual(actual.orderBy("ciudad"), esperado.orderBy(F.desc("ciudad")), checkRowOrder=True)
except PySparkAssertionError:
    print("❌ Con checkRowOrder=True el orden distinto falla")
''')
casos(nb, N, "comparar")

# 5
nb.md("""
## 5. assertSchemaEqual

`assertSchemaEqual(actual, esperado)` compara dos `StructType`: nombres, tipos y (si `ignoreNullable=False`)
nulabilidad. Sirve para comprobar el **contrato** de una tabla: que un cambio no renombró ni cambió el tipo de una
columna que consumen otros equipos.
""")
nb.code('''
contrato = Ty.StructType([Ty.StructField("ciudad", Ty.StringType()), Ty.StructField("total", Ty.DoubleType()),
                          Ty.StructField("pedidos", Ty.LongType())])
assertSchemaEqual(actual.schema, contrato)
print("✅ El esquema cumple el contrato")
try:
    assertSchemaEqual(actual.withColumn("pedidos", F.col("pedidos").cast("int")).schema, contrato)
except PySparkAssertionError as e:
    print("❌", str(e).splitlines()[0][:150])
''')

# 6
nb.md(f"""
## 6. pytest: estructura, fixtures y parametrize

Estructura típica de un repositorio (Bloque 20):

```
mi_proyecto/
├── src/mi_proyecto/transformaciones.py
├── tests/
│   ├── conftest.py          # fixtures compartidas (la sesión de Spark)
│   └── test_transformaciones.py
└── pyproject.toml
```

* pytest descubre archivos `test_*.py` y funciones `test_*`.
* Una **fixture** (`@pytest.fixture`) prepara algo que las pruebas reciben como argumento; `scope="session"` la crea
  una sola vez (crear una sesión de Spark por prueba es lentísimo).
* `@pytest.mark.parametrize` ejecuta la misma prueba con varios casos.
* En un notebook de Databricks: `pytest.main([carpeta, "-p", "no:cacheprovider"])` con `sys.dont_write_bytecode =
  True`{sup(3)}. Desde el IDE: **Databricks Connect** con `DatabricksSession` en la fixture.
""" + refs([(3, "Test Databricks notebooks / Run pytest", DBX + "notebooks/testing")]))
nb.code('''
escribir("test_transformaciones.py", """
import pytest
from pyspark.testing import assertDataFrameEqual
from transformaciones import limpiar_pedidos, con_impuesto


def test_quita_duplicados_y_montos_no_positivos(spark):
    df = spark.createDataFrame([(1, "a@x.com", "cali", 10.0), (1, "a@x.com", "cali", 10.0),
                                (2, "b@x.com", "cali", -1.0), (3, "c@x.com", "cali", 0.0)],
                               "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE")
    assert sorted(r.id_pedido for r in limpiar_pedidos(df).collect()) == [1]


@pytest.mark.parametrize("email, esperado", [(" A@X.COM ", "a@x.com"), ("b@x.com", "b@x.com")])
def test_normaliza_email(spark, email, esperado):
    df = spark.createDataFrame([(1, email, "cali", 1.0)], "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE")
    assert limpiar_pedidos(df).first().email == esperado


def test_impuesto(spark):
    df = spark.createDataFrame([(100.0,)], "monto DOUBLE")
    assertDataFrameEqual(df.transform(con_impuesto(0.19)).select("monto_con_impuesto"),
                         spark.createDataFrame([(119.0,)], "monto_con_impuesto DOUBLE"))
""")
codigo = ejecutar_pytest("-v")
print("Código de salida:", codigo)
''')
nb.md("""
Cuatro pruebas (la parametrizada cuenta dos) y todas pasan. Ahora introduzcamos un **error** en la función, como el
que alguien podría subir sin querer: filtrar `monto >= 0` en lugar de `> 0`.
""")
nb.code('''
escribir("transformaciones.py", TRANSFORMACIONES.replace('F.col("monto") > 0', 'F.col("monto") >= 0'))
codigo = ejecutar_pytest()
print("Código de salida:", codigo)
escribir("transformaciones.py", TRANSFORMACIONES)   # lo dejamos bien
''')
nb.md("""
La prueba `test_quita_duplicados_y_montos_no_positivos` falla y el código de salida es 1: en un CI (Bloque 21) eso
**bloquea el despliegue**. Sin la prueba, la tabla de producción habría empezado a contar pedidos de monto cero.
""")

# 7
nb.md("""
## 7. Pruebas de integración

Comprueban que lectura, transformación y escritura funcionan juntas, con tablas reales pero pequeñas:

1. Crear datos de entrada en un **esquema o catálogo de pruebas** (nunca en producción).
2. Ejecutar el pipeline o la tarea completa (en Databricks, un job de pruebas desplegado con bundles, Bloque 21).
3. Verificar las tablas de salida: esquema (`assertSchemaEqual`), contenido (`assertDataFrameEqual`), filas.
4. Limpiar.

Para pipelines declarativos: un pipeline de pruebas apuntando a datos de prueba, con las mismas expectativas, y
comprobar las tablas resultantes y el event log.
""")
nb.code('''
# Integración en pequeño: leer -> transformar -> escribir -> verificar la tabla
(pedidos_crudos().transform(t.limpiar_pedidos).transform(t.total_por_ciudad)
 .write.mode("overwrite").saveAsTable(TABLA_SALIDA))
escrita = spark.table(TABLA_SALIDA)
assertSchemaEqual(escrita.schema, contrato)
assertDataFrameEqual(escrita, esperado)
print("✅ La tabla escrita cumple el contrato y tiene los datos esperados")
''')

# 8
nb.md(f"""
## 8. Depuración en notebooks

* **Depurador interactivo** de los notebooks de Python: puntos de interrupción en el margen de la celda, ejecución paso
  a paso e inspección de variables{sup(4)}.
* **Explorador de variables** para ver DataFrames y variables de Python de la sesión.
* `display(df)` / `df.show()` sobre muestras pequeñas y `df.explain()` para el plan.
* Desde el IDE: Databricks Connect + el depurador de VS Code o PyCharm sobre el código local.
* `logging` en lugar de `print` en código de producción: los logs del driver quedan en el cluster (Bloque 18).
""" + refs([(4, "Debug notebooks", DBX + "notebooks/debugger")]))

# 9
nb.md("""
## 9. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Lógica en módulos `.py` con funciones DataFrame → DataFrame; el notebook solo orquesta.
* Datos de prueba pequeños e inventados con los casos límite (nulos, duplicados, vacíos).
* Fixture de Spark con `scope="session"`; `parametrize` para muchos casos.
* Pruebas en el CI antes de desplegar; integración en un esquema de pruebas.

**❌ Malas prácticas**

* Pruebas unitarias que leen tablas de producción.
* Comprobar solo `count()`.
* Una sesión de Spark por prueba.
* Confundir pruebas con expectativas (o tener solo una de las dos).

**🎯 Tips para el examen**

* `assertDataFrameEqual(actual, esperado)`: `checkRowOrder=False` por defecto; `rtol`/`atol` para decimales.
* `assertSchemaEqual(a.schema, b.schema)` compara `StructType`.
* `DataFrame.transform(f)` para encadenar funciones.
* pytest: `test_*.py`, `@pytest.fixture(scope="session")`, `@pytest.mark.parametrize`.
* En notebooks: `pytest.main([...,"-p","no:cacheprovider"])` y `sys.dont_write_bytecode = True`.
""")

# 10
nb.md("## 10. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Probar total_por_ciudad", """
Compara `total_por_ciudad` sobre dos pedidos de Cali (10.0 y 5.5) con el resultado esperado escrito como lista de `Row`.
""", """
El esperado puede ser una lista de `Row`; el tipo de `pedidos` es `BIGINT` porque viene de `count`.
""", '''
from pyspark.sql import Row
df = spark.createDataFrame([(1, "a@x.com", "Cali", 10.0), (2, "b@x.com", "Cali", 5.5)],
                           "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE")
assertDataFrameEqual(t.total_por_ciudad(df), [Row(ciudad="Cali", total=15.5, pedidos=2)])
print("✅")
''')
resuelto(nb, "🟡", 2, "Una prueba parametrizada nueva", """
Añade al proyecto `test_ciudad.py` con una prueba parametrizada que compruebe que `" bogotá "` → `"Bogotá"` y
`"MEDELLÍN"` → `"Medellín"`. Ejecuta pytest solo sobre ese archivo con `-k ciudad`.
""", """
`-k` filtra pruebas por nombre. `initcap` pone en mayúscula la primera letra de cada palabra.
""", '''
escribir("test_ciudad.py", """
import pytest
from transformaciones import limpiar_pedidos

@pytest.mark.parametrize("entrada, esperado", [(" bogotá ", "Bogotá"), ("MEDELLÍN", "Medellín")])
def test_ciudad(spark, entrada, esperado):
    df = spark.createDataFrame([(1, "a@x.com", entrada, 1.0)], "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE")
    assert limpiar_pedidos(df).first().ciudad == esperado
""")
print("Código de salida:", ejecutar_pytest("-k", "ciudad"))
''')
resuelto(nb, "🔴", 3, "Un DataFrame vacío", """
Comprueba que `total_por_ciudad` sobre un DataFrame vacío devuelve un DataFrame vacío con el esquema del contrato.
""", """
Los casos vacíos son de los más olvidados: `assertDataFrameEqual` con dos vacíos pasa y `assertSchemaEqual` asegura el
esquema.
""", '''
vacio = spark.createDataFrame([], "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE")
r = t.total_por_ciudad(vacio)
assertSchemaEqual(r.schema, contrato)
assertDataFrameEqual(r, spark.createDataFrame([], contrato))
print("✅ Vacío con el esquema correcto")
''')
resuelto(nb, "🟣", 4, "Detectar el error antes de desplegar", """
Escribe una función `puede_desplegar()` que ejecute pytest y devuelva `True` solo si todas las pruebas pasan.
Compruébala con el código bueno y con el código con el error de `>= 0`.
""", """
En un CI, el paso de pruebas devuelve un código distinto de 0 y el pipeline de despliegue se detiene. Aquí lo
imitamos con el código de salida de `pytest.main`.
""", '''
def puede_desplegar():
    return ejecutar_pytest() == 0

print("Código bueno →", puede_desplegar())
escribir("transformaciones.py", TRANSFORMACIONES.replace('F.col("monto") > 0', 'F.col("monto") >= 0'))
print("Código con error →", puede_desplegar())
escribir("transformaciones.py", TRANSFORMACIONES)
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Pruebas comprueban el código antes de desplegar; expectativas, los datos en ejecución.",
    "Funciones DataFrame → DataFrame en módulos .py, encadenadas con transform.",
    "assertDataFrameEqual (sin orden y con tolerancia por defecto) y assertSchemaEqual para el contrato.",
    "pytest con fixture de sesión, parametrize y código de salida que bloquea el despliegue.",
    "Integración en un esquema de pruebas; depurador interactivo y Databricks Connect para depurar.",
])
nb.guardar(notebook_teoria(N))
