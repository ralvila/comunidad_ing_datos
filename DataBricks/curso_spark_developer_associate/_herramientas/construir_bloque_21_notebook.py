"""Construye el notebook de teoría del Bloque 21 · Buenas prácticas de desarrollo."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_salidas import CODIGO_SALIDA
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_21_buenas_practicas" / "B21_teoria_buenas_practicas.ipynb"
PYAPI = "https://spark.apache.org/docs/latest/api/python/"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 21 · Buenas prácticas de desarrollo

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere los Bloques 5 a 16)
**Tiempo estimado:** 2,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Escribir código PySpark **limpio y legible**: nombres, funciones pequeñas, estilo encadenado.
2. **Organizar** un proyecto: módulos, notebooks, configuración y pruebas.
3. Construir transformaciones **modulares** y reutilizables con `DataFrame.transform`.
4. Registrar lo que pasa con **logging** sin penalizar el rendimiento.
5. Escribir **pruebas** de transformaciones y **documentar** el código.
6. Reconocer los **antipatrones** más frecuentes y aplicar convenciones de equipo.

Estas prácticas atraviesan todo el examen: muchas preguntas muestran código y piden elegir la versión correcta o más
eficiente.

## 📚 Contenido

1. Preparación del entorno
2. Código limpio en PySpark
3. Organización de un proyecto
4. Modularidad: funciones de DataFrame y `transform`
5. Logging
6. Pruebas
7. Documentación
8. Convenciones de desarrollo
9. Catálogo de antipatrones
10. Buenas prácticas, malas prácticas y tips
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('BLOQUE = "b21"\n' + CODIGO_SALIDA.strip())
nb.code('''
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql import types as T

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
print("Listo:", ventas.count(), "ventas y", clientes.count(), "clientes")
''')

nb.md(f"""
## 2. Código limpio en PySpark

El código se lee muchas más veces de las que se escribe. Reglas sencillas que marcan la diferencia{sup(1)}:

| Regla | ❌ Así no | ✅ Así sí |
|---|---|---|
| Importa `functions` con alias | `from pyspark.sql.functions import *` (tapa `sum`, `max`...) | `from pyspark.sql import functions as F` |
| Nombres que explican | `df2`, `tmp`, `x` | `ventas_web`, `clientes_activos` |
| Sin números mágicos | `.filter("descuento > 0.15")` | `DESCUENTO_ALTO = 0.15` y `.filter(F.col("descuento") > DESCUENTO_ALTO)` |
| Encadena con paréntesis | `df = df.filter(...)` repetido 10 veces | `(df.filter(...)\\n   .select(...)\\n   .groupBy(...))` |
| `F.col` en lugar de cadenas sueltas o `df.col` | `df.cantidad`, `df["cantidad"]` en cadenas largas | `F.col("cantidad")` (no depende de la variable) |
| Selecciona columnas explícitamente | `select("*")` y arrastrar 50 columnas | `select("id_venta", "canal", ...)` |

> 💡 Una función de PySpark limpia **lee como una frase**: "de las ventas, filtra las web, calcula el importe, agrupa
> por mes".
""" + refs([(1, "PySpark style guide (Palantir)", "https://github.com/palantir/pyspark-style-guide")]))
nb.code('''
# ❌ Difícil de leer
df = ventas
df = df.filter(df.canal == "web")
df = df.withColumn("x", df.cantidad * df.precio_unitario * (1 - df.descuento))
df = df.filter(df.x > 500)
df2 = df.groupBy(F.substring(df.fecha_hora, 1, 7)).agg(F.sum(df.x))

# ✅ Lo mismo, legible
IMPORTE_MINIMO = 500
importe = F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento"))

ventas_web_grandes_por_mes = (
    ventas
    .filter(F.col("canal") == "web")
    .withColumn("importe", importe)
    .filter(F.col("importe") > IMPORTE_MINIMO)
    .groupBy(F.substring("fecha_hora", 1, 7).alias("mes"))
    .agg(F.round(F.sum("importe"), 2).alias("importe_total"))
    .orderBy("mes")
)
ventas_web_grandes_por_mes.show(3)
''')

nb.md(f"""
## 3. Organización de un proyecto

Los notebooks son geniales para explorar, pero el código de producción vive mejor en **módulos de Python** que los
notebooks importan{sup(2)}:

```text
proyecto_ventas/
├── README.md                 ← qué hace, cómo se ejecuta
├── pyproject.toml            ← dependencias y herramientas (ruff, pytest)
├── conf/
│   └── config.yaml           ← rutas, tablas, umbrales (nada fijo en el código)
├── src/ventas/
│   ├── __init__.py
│   ├── lectura.py            ← funciones que leen fuentes
│   ├── transformaciones.py   ← funciones DataFrame → DataFrame (sin efectos secundarios)
│   └── escritura.py          ← funciones que escriben tablas
├── notebooks/
│   ├── 01_exploracion.ipynb
│   └── 02_job_diario.ipynb   ← orquesta: lee config, llama funciones, escribe
├── tests/
│   └── test_transformaciones.py
└── databricks.yml            ← bundle: Jobs y entornos (dev, prod)
```

Principios: **separa** lectura, transformación y escritura; las transformaciones son **funciones puras**
(DataFrame → DataFrame); la **configuración** va fuera del código; cada pieza tiene su **prueba**.
""" + refs([(2, "Databricks: Software engineering best practices for notebooks",
             "https://docs.databricks.com/aws/en/notebooks/best-practices")]))
nb.code('''
# Creamos un módulo de verdad (en un Git folder sería src/ventas/transformaciones.py) y lo importamos
import importlib.util

MODULO = Path(RUTA_SALIDA, "transformaciones_ventas.py")
MODULO.write_text(\'\'\'
"""Transformaciones reutilizables de ventas."""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def con_importe(df: DataFrame) -> DataFrame:
    """Añade la columna importe = cantidad * precio_unitario * (1 - descuento), redondeada a 2 decimales."""
    return df.withColumn(
        "importe", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2))


def solo_canal(canal: str):
    """Devuelve una transformación que deja solo las ventas del canal indicado."""
    def _filtrar(df: DataFrame) -> DataFrame:
        return df.filter(F.col("canal") == canal)
    return _filtrar
\'\'\')

spec = importlib.util.spec_from_file_location("transformaciones_ventas", MODULO)
tv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tv)
print("Funciones del módulo:", [n for n in dir(tv) if not n.startswith("_") and n not in ("DataFrame", "F")])
''')

nb.md(f"""
## 4. Modularidad: funciones de DataFrame y `transform`

`DataFrame.transform(funcion, *args)`{sup(3)} aplica una función que recibe y devuelve un DataFrame. Permite
**encadenar** pasos propios igual que los métodos de Spark:

```python
resultado = (ventas
             .transform(limpiar)
             .transform(con_importe)
             .transform(solo_canal("web")))
```

Patrones útiles:

* **Funciones puras**: no leen ni escriben tablas, no dependen de variables globales: fáciles de probar.
* **Fábricas de transformaciones** (*closures*): `solo_canal("web")` devuelve una función ya configurada.
* `transform` acepta argumentos extra desde Spark 3.3: `df.transform(filtrar_por, "canal", "web")`.
* `withColumns({{...}})` (Spark 3.3+) añade varias columnas a la vez, en vez de un bucle de `withColumn`.
""" + refs([(3, "DataFrame.transform", PYAPI + "reference/pyspark.sql/api/pyspark.sql.DataFrame.transform.html")]))
nb.code('''
def limpiar(df: DataFrame) -> DataFrame:
    """Quita filas sin cliente y normaliza el texto del canal."""
    return df.filter(F.col("id_cliente").isNotNull()).withColumn("canal", F.lower(F.trim("canal")))


def resumir_por(df: DataFrame, columna: str) -> DataFrame:
    """Número de ventas e importe total por la columna indicada."""
    return (df.groupBy(columna)
              .agg(F.count("*").alias("ventas"), F.round(F.sum("importe"), 2).alias("importe_total"))
              .orderBy(columna))


resumen = (ventas
           .transform(limpiar)
           .transform(tv.con_importe)
           .transform(tv.solo_canal("app"))
           .transform(resumir_por, "metodo_pago"))
resumen.show()
''')
nb.code('''
# ❌ Bucle de withColumn: cada llamada añade una proyección al plan
lento = ventas
for i in range(5):
    lento = lento.withColumn(f"col_{i}", F.lit(i))

# ✅ Una sola llamada
rapido = ventas.withColumns({f"col_{i}": F.lit(i) for i in range(5)})
print(lento.columns[-5:] == rapido.columns[-5:])
''')

nb.md(f"""
## 5. Logging

En lugar de `print`, usa el módulo `logging`{sup(4)}: niveles (`DEBUG`, `INFO`, `WARNING`, `ERROR`), marca de
tiempo, nombre del módulo y salida configurable (consola, archivo, sistema de monitoreo).

> ⚠️ **Cuidado con el coste:** `logger.info(f"filas: {{df.count()}}")` ejecuta un **job completo** solo para el
> mensaje. Registra conteos solo en puntos clave o cuando el nivel `DEBUG` esté activo
> (`if logger.isEnabledFor(logging.DEBUG): ...`).
""" + refs([(4, "Python logging HOWTO", "https://docs.python.org/3/howto/logging.html")]))
nb.code('''
import logging


def crear_logger(nombre: str, nivel: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(nombre)
    logger.setLevel(nivel)
    if not logger.handlers:                      # evita duplicar mensajes al re-ejecutar la celda
        manejador = logging.StreamHandler()
        manejador.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"))
        logger.addHandler(manejador)
    logger.propagate = False
    return logger


log = crear_logger("ventas.job_diario")
log.info("Inicio del job | canal=%s", "web")
sin_tienda = ventas.filter(F.col("id_tienda").isNull() & (F.col("canal") == "tienda")).count()
if sin_tienda:
    log.warning("Hay %d ventas de tienda sin id_tienda", sin_tienda)
else:
    log.info("Validación de tiendas correcta")
log.debug("Este mensaje no aparece: el nivel es INFO")
''')

nb.md(f"""
## 6. Pruebas

Una transformación pura se prueba con **pocos datos creados a mano**, incluyendo los **casos límite** (nulos,
vacíos, duplicados){sup(5)}:

```python
# tests/test_transformaciones.py  (se ejecuta con pytest)
from pyspark.testing import assertDataFrameEqual

def test_con_importe(spark):
    entrada = spark.createDataFrame([(2, 10.0, 0.5)], "cantidad int, precio_unitario double, descuento double")
    esperado = spark.createDataFrame([(2, 10.0, 0.5, 10.0)],
                                     "cantidad int, precio_unitario double, descuento double, importe double")
    assertDataFrameEqual(con_importe(entrada), esperado)
```

* `pyspark.testing.assertDataFrameEqual` y `assertSchemaEqual` (Spark 3.5+).
* Un *fixture* de `pytest` crea la `SparkSession` una vez para todas las pruebas.
* Prueba también lo que **no** debe pasar: que un filtro elimina nulos, que un join no duplica filas.
""" + refs([(5, "Testing PySpark", PYAPI + "getting_started/testing_pyspark.html")]))
nb.code('''
def iguales(a: DataFrame, b: DataFrame) -> bool:
    """Compara esquema y filas sin importar el orden (respaldo si pyspark.testing no está disponible)."""
    try:
        from pyspark.testing import assertDataFrameEqual
        assertDataFrameEqual(a, b)
        return True
    except ImportError:
        return a.schema == b.schema and a.exceptAll(b).count() == 0 and b.exceptAll(a).count() == 0
    except AssertionError:
        return False


esquema = "cantidad int, precio_unitario double, descuento double"
entrada = spark.createDataFrame([(2, 10.0, 0.5), (1, 3.333, 0.0), (3, 1.0, None)], esquema)
esperado = spark.createDataFrame([(2, 10.0, 0.5, 10.0), (1, 3.333, 0.0, 3.33), (3, 1.0, None, None)],
                                 esquema + ", importe double")
print("con_importe pasa la prueba:", iguales(tv.con_importe(entrada), esperado))
''')

nb.md(f"""
## 7. Documentación

* **Docstrings** en cada función pública: qué hace, parámetros, qué devuelve, columnas que espera y que añade.
* **Anotaciones de tipo** (`df: DataFrame -> DataFrame`): ayudan al editor y a quien lee.
* **Comentarios** que explican el **porqué** ("filtramos antes del join porque la tabla es enorme"), no el qué.
* En notebooks: celdas Markdown con el objetivo, las entradas y las salidas.
* Un **README** con cómo instalar, configurar, ejecutar y probar.

```python
def ventas_por_cliente(ventas: DataFrame, minimo: int = 1) -> DataFrame:
    '''Cuenta las ventas de cada cliente.

    Args:
        ventas: DataFrame con al menos la columna ``id_cliente``.
        minimo: número mínimo de ventas para incluir al cliente.

    Returns:
        DataFrame con ``id_cliente`` y ``ventas``, ordenado por ``ventas`` descendente.
    '''
```
""")

nb.md(f"""
## 8. Convenciones de desarrollo

| Ámbito | Convención |
|---|---|
| Estilo de Python | PEP 8{sup(6)}; formateador y *linter* automáticos (`ruff`, `black`) |
| Columnas y tablas | `snake_case`, sin espacios ni tildes; prefijos o capas claras (`bronce_`, `plata_`, `oro_`) |
| Funciones | Verbo + objeto: `leer_ventas`, `calcular_importe`, `escribir_resumen` |
| Constantes | `MAYUSCULAS`: `UMBRAL_DESCUENTO`, `TABLA_DESTINO` |
| Git | Ramas por cambio, *commits* pequeños con mensajes claros, *pull requests* con revisión |
| Configuración | Rutas, tablas y umbrales en un archivo o en parámetros del Job, nunca fijos en el código |
| Secretos | `dbutils.secrets`, variables de entorno; jamás en el repositorio |
""" + refs([(6, "PEP 8 – Style Guide for Python Code", "https://peps.python.org/pep-0008/")]))
nb.code('''
import re
import unicodedata


def a_snake_case(nombre: str) -> str:
    """'Método de Pago' → 'metodo_de_pago'."""
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", sin_tildes.strip().lower()).strip("_")


sucio = spark.createDataFrame([(1, "web", 2.5)], ["Id Venta", "Canal de Venta", "Precio Unitario (USD)"])
limpio = sucio.toDF(*[a_snake_case(c) for c in sucio.columns])
print(sucio.columns, "→", limpio.columns)
''')

nb.md("""
## 9. Catálogo de antipatrones

| Antipatrón | Por qué es malo | Alternativa |
|---|---|---|
| `for fila in df.collect(): ...` | Trae todo al driver, procesa en serie | Transformaciones de DataFrame |
| Bucle de `withColumn` | Plan enorme, análisis lento | `withColumns` o un solo `select` |
| UDF de Python para algo que existe en `F` | Serialización a Python, sin optimizar | Funciones integradas |
| `df.count()` en cada paso "para ver" | Un job completo cada vez | Contar solo en puntos clave |
| Rutas y fechas fijas en el código | Imposible de reutilizar | Configuración y parámetros |
| `except: pass` | Oculta errores de datos | Capturar excepciones concretas y registrarlas |
| `toPandas()` de tablas grandes | OOM en el driver | Agregar antes o escribir a tabla |
| Un notebook gigante sin funciones | Imposible de probar | Módulos con funciones puras |
""")
nb.code('''
# ❌ UDF de Python para algo que ya existe
from pyspark.sql.functions import udf

mayusculas_udf = udf(lambda s: s.upper() if s else None, T.StringType())
con_udf = ventas.select(mayusculas_udf("canal").alias("canal"))

# ✅ Función integrada: Catalyst la optimiza y no sale de la JVM
integrada = ventas.select(F.upper("canal").alias("canal"))
print("Mismo resultado:", con_udf.distinct().orderBy("canal").collect() == integrada.distinct().orderBy("canal").collect())
''')

nb.md("""
## 10. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Funciones pequeñas y puras, encadenadas con `transform`.
* Configuración fuera del código; secretos fuera del repositorio.
* `logging` con niveles; conteos solo donde aportan.
* Pruebas con datos pequeños y casos límite; `assertDataFrameEqual`.
* Docstrings, tipos y un README; estilo automático con `ruff`.

### ❌ Malas prácticas

* `import *` de `pyspark.sql.functions`.
* Reasignar `df` en cada línea con nombres sin significado.
* Copiar y pegar el mismo bloque en varios notebooks.
* Mezclar lectura, lógica y escritura en una sola función.

### 💡 Tips para el examen

* Preguntas tipo "¿qué código es correcto/eficiente?": prefiere funciones integradas, `withColumns`/`select`,
  filtrar y seleccionar pronto, evitar `collect` y UDF innecesarias.
* `DataFrame.transform(f)` encadena funciones DataFrame → DataFrame.
* `pyspark.testing.assertDataFrameEqual` para pruebas.
""")

nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Limpia este código

Reescribe de forma limpia (alias `F`, nombres claros, sin números mágicos, encadenado):

```python
from pyspark.sql.functions import *
d = ventas.filter(ventas.cantidad > 2)
d = d.withColumn("t", d.cantidad * d.precio_unitario)
d = d.groupBy("canal").agg(sum("t"))
```
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El `import *` sustituye la función `sum` de Python por la de Spark (fuente clásica de errores). Damos nombre a la
constante y a las columnas, y encadenamos con paréntesis.
</details>""")
nb.code('''
CANTIDAD_MINIMA = 2
importe_bruto_por_canal = (
    ventas
    .filter(F.col("cantidad") > CANTIDAD_MINIMA)
    .withColumn("importe_bruto", F.col("cantidad") * F.col("precio_unitario"))
    .groupBy("canal")
    .agg(F.round(F.sum("importe_bruto"), 2).alias("importe_bruto_total"))
    .orderBy("canal")
)
importe_bruto_por_canal.show()
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Una fábrica de transformaciones

Escribe `con_rango(columna, minimo, maximo)` que devuelva una transformación que deje las filas con `columna` entre
`minimo` y `maximo` (incluidos). Úsala con `transform` para contar las ventas con `descuento` entre 0.1 y 0.2.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

La función externa recibe la configuración y devuelve una función interna que recibe el DataFrame. Así la
transformación se puede reutilizar con distintos parámetros y probar por separado.
</details>""")
nb.code('''
def con_rango(columna: str, minimo: float, maximo: float):
    def _aplicar(df: DataFrame) -> DataFrame:
        return df.filter(F.col(columna).between(minimo, maximo))
    return _aplicar


print("Ventas con descuento entre 0.1 y 0.2:", ventas.transform(con_rango("descuento", 0.1, 0.2)).count())
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Prueba que encuentra un error

Esta función debería devolver **una fila por cliente** con su país, pero tiene un fallo. Escribe una prueba con datos
pequeños que lo detecte y corrige la función.

```python
def ventas_con_pais(ventas, clientes):
    return ventas.join(clientes.select("id_cliente", "pais"), "id_cliente", "left").groupBy("id_cliente", "pais").count()
```
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Si la tabla de clientes tiene un `id_cliente` **duplicado** con dos países, el join multiplica filas y el cliente
aparece dos veces. La prueba usa un caso límite con un duplicado. La corrección elimina duplicados de la dimensión
antes del join.
</details>""")
nb.code('''
def ventas_con_pais(ventas_df, clientes_df):
    return (ventas_df.join(clientes_df.select("id_cliente", "pais"), "id_cliente", "left")
                     .groupBy("id_cliente", "pais").count())


def ventas_con_pais_corregida(ventas_df, clientes_df):
    dim = clientes_df.select("id_cliente", "pais").dropDuplicates(["id_cliente"])
    return ventas_df.join(dim, "id_cliente", "left").groupBy("id_cliente", "pais").count()


v = spark.createDataFrame([(1,), (1,), (2,)], "id_cliente int")
c = spark.createDataFrame([(1, "Chile"), (2, "Perú"), (2, "Perú ")], "id_cliente int, pais string")
for f in (ventas_con_pais, ventas_con_pais_corregida):
    filas = f(v, c)
    print(f"{f.__name__:28} → una fila por cliente: {filas.count() == filas.select('id_cliente').distinct().count()}")
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Reglas de calidad configurables

Escribe `validar(df, reglas)` donde `reglas` es un diccionario `{nombre: condicion_sql_que_debe_cumplirse}`. Debe
devolver, en **una sola acción**, cuántas filas incumplen cada regla. Pruébala con `ventas`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Cada regla se convierte en `sum(CASE WHEN NOT (condición) THEN 1 ELSE 0 END)`; todas van en un único `select`, así
Spark recorre los datos una sola vez. Las reglas viven fuera del código: se pueden leer de un archivo de
configuración. `coalesce(..., false)` hace que un nulo cuente como incumplimiento.
</details>""")
nb.code('''
def validar(df: DataFrame, reglas: dict) -> dict:
    expresiones = [F.sum(F.when(~F.coalesce(F.expr(cond), F.lit(False)), 1).otherwise(0)).alias(nombre)
                   for nombre, cond in reglas.items()]
    return df.select(*expresiones).first().asDict()


REGLAS = {
    "cantidad_positiva": "cantidad > 0",
    "descuento_valido": "descuento BETWEEN 0 AND 0.5",
    "tienda_si_canal_tienda": "canal <> 'tienda' OR id_tienda IS NOT NULL",
    "fecha_legible": "try_to_timestamp(fecha_hora) IS NOT NULL",
    "metodo_pago_tradicional": "metodo_pago IN ('efectivo', 'tarjeta_credito', 'tarjeta_debito', 'transferencia')",
}
print(validar(ventas, REGLAS))
''')

nb.md("Limpieza:")
nb.code('''
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("Carpeta de salidas eliminada:", not Path(RUTA_SALIDA).exists())
''')

nb.md("""
## 12. Resumen

* Código limpio: `F` con alias, nombres claros, constantes, estilo encadenado, columnas explícitas.
* Proyecto: módulos (lectura, transformación, escritura), notebooks que orquestan, configuración y pruebas aparte.
* Modularidad: funciones puras DataFrame → DataFrame, fábricas de transformaciones, `transform`, `withColumns`.
* Logging con niveles; cuidado con `count()` en los mensajes.
* Pruebas con datos pequeños y casos límite; `assertDataFrameEqual`.
* Documentación: docstrings, tipos, comentarios del porqué, README. Convenciones: PEP 8, `ruff`, `snake_case`, Git.

**Siguiente:** `B21_ejercicios.ipynb`, `B21_guia_teorica.pdf` y `B21_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
