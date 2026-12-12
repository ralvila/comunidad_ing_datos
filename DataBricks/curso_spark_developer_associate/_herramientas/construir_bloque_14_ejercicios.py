"""
Construye el notebook de ejercicios del Bloque 14 (arquitectura de ejecución): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_14_arquitectura_ejecucion" / "B14_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((False, True, True, False, True)),
    "m2": h((8, 3, 8)),
    "m3": h((2, 1, True)),
    "d1": h((80, 200, 48)),
    "d2": h((True, False, True)),
    "s1": h((3, 1, 1)),
    "s2": h(([4], 19)),
}

nb = Notebook()
nb.md("""
# Bloque 14 · Cuaderno de ejercicios: arquitectura de ejecución

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B14_teoria_arquitectura_ejecucion`.

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib
from pyspark.sql import functions as F


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")


import io
import re
from contextlib import redirect_stdout

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")


def plan_texto(df, modo="extended"):
    b = io.StringIO()
    with redirect_stdout(b):
        df.explain(mode=modo)
    return b.getvalue()


def seccion(texto, nombre):
    m = re.search(rf"== {nombre} ==\\n(.*?)(?=\\n== |\\Z)", texto, re.S)
    return m.group(1).strip() if m else ""


def particiones(df):
    return df.select(F.spark_partition_id().alias("p")).distinct().count()


print("Listo: ventas, clientes y las utilidades plan_texto, seccion y particiones.")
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
ejercicio("m1", "🟡", "¿Dónde hay shuffle?",
          """
Para cada consulta, comprueba si su plan físico (`plan_texto(df, "simple")`) contiene la palabra `Exchange`:

1. `ventas.filter("cantidad > 2").select("canal", "cantidad")`
2. `ventas.groupBy("metodo_pago").count()`
3. `ventas.orderBy("precio_unitario")`
4. `ventas.filter("canal = 'app'").union(ventas.filter("canal = 'tienda'"))`
5. `ventas.select("metodo_pago").distinct()`

Guarda `resultado_m1` como tupla de 5 booleanos, en ese orden.
""",
          ["`\"Exchange\" in plan_texto(df, \"simple\")`.",
           "Las transformaciones estrechas no necesitan mover datos entre particiones.",
           "`union` solo concatena particiones; `distinct` necesita reunir valores iguales."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "repartition y coalesce",
          """
Con la utilidad `particiones(df)`, calcula el número de particiones con datos de:

1. `ventas.repartition(8)`
2. `ventas.repartition(8).coalesce(3)`
3. `ventas.repartition(8).coalesce(16)`

Guarda `resultado_m2` como tupla de 3 enteros.
""",
          ["`repartition(n)` reparte en round-robin: todas las particiones reciben filas.",
           "`coalesce` solo puede **reducir** el número de particiones.",
           "Si pides a `coalesce` más particiones de las que hay, se queda igual."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Catalyst en acción",
          """
Para la consulta

```python
q = (ventas.withColumn("x", F.lit(2) * F.lit(3))
           .filter("cantidad > 1").filter("canal = 'web'").select("id_venta", "x"))
```

obtén del plan `extended`: el número de nodos `Filter` en el plan **analizado**, el número en el plan **optimizado**
y si el plan optimizado contiene el texto `"6 AS x"`.

Guarda `resultado_m3 = (filter_analizado, filter_optimizado, constante_plegada)`.
""",
          ["`seccion(plan_texto(q), \"Analyzed Logical Plan\")` y `\"Optimized Logical Plan\"`.",
           "Cuenta con `len(re.findall(r\"\\bFilter\\b\", texto))`.",
           "Catalyst combina filtros consecutivos y calcula las constantes al planificar."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Calcular particiones",
          """
Un trabajo lee **10 GB** de Parquet (1 GB = 1 024 MB), agrupa por cliente y el shuffle mueve **3 GB**. Con las
configuraciones por defecto, calcula:

1. Cuántas particiones de lectura habrá (archivos grandes, divisibles).
2. Cuántas particiones de shuffle se planifican antes de que actúe AQE.
3. Cuántas particiones dejará AQE si las fusiona al tamaño aconsejado por defecto.

Guarda `resultado_d1` como tupla de 3 enteros.
""",
          ["`spark.sql.files.maxPartitionBytes` = 128 MB.",
           "`spark.sql.shuffle.partitions` = 200.",
           "`spark.sql.adaptive.advisoryPartitionSizeInBytes` = 64 MB; usa `math.ceil`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "La fase de análisis",
          """
Escribe una función `es_valida(construir)` que reciba una función sin argumentos que construye un DataFrame,
intente construirlo y **forzar su análisis** (por ejemplo, pidiendo `df.columns`), y devuelva `True` si no hay error y
`False` si se lanza una excepción. Pruébala con:

1. `lambda: ventas.select("canal")`
2. `lambda: ventas.select("pais")`
3. `lambda: ventas.filter("cantidad > 0")`

Guarda `resultado_d2` como tupla de 3 booleanos.
""",
          ["Envuelve construcción y `df.columns` en el mismo `try`.",
           "En Spark clásico el error salta al construir; en Spark Connect, al pedir el esquema. Por eso hacen falta los dos pasos dentro del `try`.",
           "`ventas` no tiene la columna `pais`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · AQE en la Spark UI (sin comprobación automática)

1. Ejecuta `ventas.join(clientes.hint("merge"), "id_cliente").groupBy("pais").count().collect()`.
2. En la Spark UI (en Databricks: *Ver* → *Spark UI* del cómputo o el enlace del trabajo), abre la pestaña **SQL /
   DataFrame** y localiza la consulta. ¿Cuántas particiones tiene el shuffle después de AQE?
3. ¿Qué diferencia hay entre el plan inicial y el final?
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Contar shuffles de un join",
          """
Para `ventas.join(clientes.hint("merge"), "id_cliente").groupBy("pais").count().orderBy(F.desc("count"))`, cuenta en
el plan físico **inicial** (sin ejecutar antes la consulta) cuántas veces aparece `hashpartitioning(` y cuántas
`rangepartitioning(`. Después, cambia `clientes.hint("merge")` por `F.broadcast(clientes)` y cuenta otra vez los
`hashpartitioning(`.

Guarda `resultado_s1 = (hash_merge, rango_merge, hash_broadcast)`.
""",
          ["`plan_texto(df, \"simple\").count(\"hashpartitioning(\")`.",
           "Un join con shuffle baraja **los dos** lados por la clave.",
           "Con broadcast, la tabla pequeña se copia y la grande no se baraja para el join."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "¿Qué partición está sesgada?",
          """
Tras un shuffle, las particiones miden (MB): `[50, 60, 55, 70, 1200, 65, 58, 300, 62, 61]`. Con la regla de AQE
(mayor que `skewedPartitionFactor` × la **mediana** y mayor que `skewedPartitionThresholdInBytes`, con los valores por
defecto), encuentra los **índices** de las particiones sesgadas. Después calcula en cuántos trozos dividiría AQE la
mayor si los corta al tamaño aconsejado (64 MB).

Guarda `resultado_s2 = (lista_de_indices, trozos)`.
""",
          ["Factor = 5; umbral = 256 MB; `statistics.median`.",
           "Las dos condiciones deben cumplirse a la vez: ¿300 MB supera 5 × la mediana?",
           "`math.ceil(1200 / 64)`."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B14_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
