"""
Construye el notebook de ejercicios del Bloque 18 (Spark Connect y modos de despliegue): niveles medio, difícil y
súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_18_spark_connect_despliegue" / "B18_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((("local[4]", "client"), ("yarn", "cluster"), ("k8s://https://k8s.empresa:443", "client"),
             ("spark://maestro:7077", "client"))),
    "m2": h((("spark.driver.memory", "2g"), ("spark.executor.cores", "4"), ("spark.executor.memory", "8g"),
             ("spark.sql.shuffle.partitions", "64"))),
    "m3": h(((40, 88.0), (6, 7.15), (100, 352.0))),
    "d1": h(((96, 4, 24), (400, 10, 0), (8, 1, 8))),
    "d2": h((("spark", 14), ("datos", 10), ("cluster", 3))),
    "s1": h((True, False, False, True, False, True, True, True)),
    "s2": h((("precio_unitaro", "precio_unitario"), ("Canal", "canal"), ("monto", None), ("descuentos", "descuento"))),
}
SETUP = r'''
# 🧰 Datos de los ejercicios (no modificar)
from pyspark.sql import functions as F

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")

COMANDOS = [
    "spark-submit --master local[4] etl.py",
    "spark-submit --master yarn --deploy-mode cluster etl.py",
    "spark-submit --deploy-mode client --master k8s://https://k8s.empresa:443 etl.py",
    "spark-submit --master spark://maestro:7077 --executor-memory 4g etl.py",
]
DEFAULTS = {"spark.executor.memory": "4g", "spark.sql.shuffle.partitions": "200",
            "spark.executor.cores": "2", "spark.driver.memory": "2g"}     # spark-defaults.conf
SUBMIT = {"spark.executor.memory": "8g", "spark.executor.cores": "4"}    # opciones de spark-submit
CODIGO = {"spark.sql.shuffle.partitions": "64"}                          # SparkSession.builder.config
CLUSTERES = [(10, 4, 8), (3, 2, 2), (20, 5, 16)]           # (ejecutores, núcleos, memoria GB por ejecutor)
TRABAJOS = [(12, 128, 6, 5), (50, 128, 10, 4), (1, 128, 2, 8)]   # (datos GB, partición MB, ejecutores, núcleos)
FRAGMENTOS = [
    'df.groupBy("canal").count()',
    "spark.sparkContext.parallelize([1, 2, 3])",
    "df.rdd.map(lambda r: r[0])",
    "spark.read.text(ruta)",
    "sc.broadcast(tabla)",
    "df.mapInPandas(f, schema)",
    'spark.addArtifacts("utils.py", pyfile=True)',
    'df.select(F.col("rdd_total"))',
]
PEDIDAS = ["id_venta", "precio_unitaro", "Canal", "monto", "descuentos", "canal"]
print("Listo: ventas, COMANDOS, DEFAULTS, SUBMIT, CODIGO, CLUSTERES, TRABAJOS, FRAGMENTOS, PEDIDAS")
'''

nb = Notebook()
nb.md("""
# Bloque 18 · Cuaderno de ejercicios: Spark Connect y modos de despliegue

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B18_teoria_spark_connect_despliegue`.

> 💡 Varios ejercicios son de **razonamiento con Python**: modelan decisiones de despliegue y recursos que el examen
> pregunta, aunque en Databricks Free Edition no puedas elegir el clúster.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(SETUP)
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")
''')


def ejercicio(codigo_id, nivel, titulo, enunciado, pistas, variable_check, esperado):
    nb.md(f"""
---
## {nivel} Ejercicio {codigo_id.upper()} · {titulo}

{enunciado.strip()}
""")
    nb.md("\n".join(
        f"<details><summary>💡 Pista {i}</summary>\n\n{p.strip()}\n\n</details>\n"
        for i, p in enumerate(pistas, 1)))
    nb.code("# ✍️ Tu solución\n\n")
    nb.code(f'# ✅ Comprobación\ncomprobar("{codigo_id.upper()}", {variable_check}, "{esperado}")')


nb.md("# 🟡 Nivel medio")
ejercicio("m1", "🟡", "Leer un spark-submit",
          """
Escribe `modo_despliegue(comando)` que devuelva `(master, deploy_mode)` de un comando `spark-submit`. Si el comando no
indica `--deploy-mode`, usa el valor por defecto de Spark. Aplícala a cada elemento de `COMANDOS`.

Guarda `resultado_m1` como tupla de tuplas, en el orden de `COMANDOS`.
""",
          ["`comando.split()` y busca la posición de `\"--master\"` con `.index()`.",
           "El valor está en la posición siguiente a la opción.",
           "El modo por defecto de `spark-submit` es `client`, también con `local[*]`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Configuración efectiva",
          """
`DEFAULTS` (spark-defaults.conf), `SUBMIT` (opciones de spark-submit) y `CODIGO` (configuración en el código) definen
propiedades. Calcula el valor **efectivo** de cada propiedad aplicando la prioridad de Spark.

Guarda `resultado_m2` como tupla de `(clave, valor)` ordenada por clave.
""",
          ["Prioridad: código > spark-submit > spark-defaults.conf.",
           "Al combinar diccionarios con `{**a, **b}`, gana el último.",
           "`tuple(sorted(d.items()))`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Recursos del clúster",
          """
Para cada `(ejecutores, núcleos, memoria_gb)` de `CLUSTERES`, calcula `(ranuras_de_tareas, memoria_total_gb)`, donde la
memoria total incluye el **overhead** por defecto de cada ejecutor. Redondea la memoria a 2 decimales.

Guarda `resultado_m3` como tupla de tuplas.
""",
          ["Ranuras = ejecutores × núcleos.",
           "Overhead = máx(384 MB, 10 % de la memoria del ejecutor). 384 MB = 0,384 GB en este ejercicio.",
           "`round(ejecutores * (memoria + overhead), 2)`."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Oleadas y ranuras ociosas",
          """
Para cada `(datos_gb, particion_mb, ejecutores, nucleos)` de `TRABAJOS`, calcula `(tareas, oleadas, ociosas)`:

* `tareas`: particiones de entrada (redondeo hacia arriba; 1 GB = 1024 MB);
* `oleadas`: rondas de tareas necesarias;
* `ociosas`: ranuras sin trabajo en la última oleada.

Guarda `resultado_d1` como tupla de tuplas.
""",
          ["`math.ceil`.",
           "Ranuras = ejecutores × núcleos; oleadas = ceil(tareas / ranuras).",
           "Ociosas = oleadas × ranuras − tareas."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Migrar un conteo de palabras",
          """
Este código no funciona en Spark Connect:

```python
(spark.sparkContext.textFile(ruta).flatMap(lambda l: re.split(r"[^a-záéíóúñü]+", l.lower()))
      .filter(lambda p: len(p) >= 5).map(lambda p: (p, 1)).reduceByKey(add)
      .sortBy(lambda t: (-t[1], t[0])).take(3))
```

Reescríbelo **solo con DataFrames** sobre `f"{RUTA_DATOS}/texto/spark_frases.txt"`. Guarda `resultado_d2` como tupla
de 3 tuplas `(palabra, conteo)`.
""",
          ["`spark.read.text(...)` da una columna `value`.",
           "`F.explode(F.split(F.lower(\"value\"), r\"[^a-záéíóúñü]+\"))` y `F.length(...) >= 5`.",
           "Ordena por conteo descendente y, en empate, por palabra ascendente."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. Un trabajo de 3 horas se lanza en modo `client` desde un portátil y a la hora la wifi se corta. ¿Qué ocurre? ¿Qué
   cambiarías?
2. ¿Por qué en Databricks serverless `spark.sparkContext` falla pero `spark.range(5).count()` funciona?
3. En Spark Connect, ¿en qué momento falla `df.select("columna_mal")`? ¿Por qué eso puede costar tiempo y dinero?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Detector de código incompatible",
          """
Escribe `compatible_connect(codigo)` que devuelva `False` si el fragmento usa `sparkContext`, `SparkContext`, la
propiedad `.rdd` o la variable `sc.`, y `True` en caso contrario. ¡Cuidado con los falsos positivos! Aplícala a
`FRAGMENTOS`.

Guarda `resultado_s1` como tupla de booleanos.
""",
          ["Usa `re.search` con alternativas `|`.",
           "`\\.rdd\\b` exige un punto antes y un límite de palabra después: así `rdd_total` no cuenta.",
           "`\\bsc\\.` evita que `misc.` o `desc.` cuenten como `sc.`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Columnas que faltan, con sugerencia",
          """
Escribe `columnas_faltantes(df, columnas)` que consulte el esquema **una sola vez** y devuelva una tupla de
`(columna_pedida, sugerencia)` solo para las columnas que **no** existen, en el orden pedido. La sugerencia es la
columna más parecida según `difflib.get_close_matches(..., n=1)` (con el umbral por defecto) o `None`.

Aplícala a `ventas` con `PEDIDAS` y guarda `resultado_s2`.
""",
          ["Guarda `df.columns` en una variable antes del bucle.",
           "`difflib.get_close_matches(c, existentes, n=1)` devuelve una lista (quizá vacía).",
           "Spark no distingue mayúsculas al resolver, pero `\"Canal\" in df.columns` es `False`: aquí cuenta como faltante."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B18_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
