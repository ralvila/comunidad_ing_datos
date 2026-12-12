"""
Construye el notebook de ejercicios del Bloque 12 (UDF, Pandas UDF y Arrow): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_12_udf_pandas_udf" / "B12_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h([("fisica", 6686), ("online", 13314)]),
    "m2": h([("billetera_digital", 1525029.02), ("efectivo", 1567732.64), ("tarjeta_credito", 1632990.25),
             ("tarjeta_debito", 1735211.54), ("transferencia", 1662224.1)]),
    "m3": h(("string", 500)),
    "d1": h((8123187.56, 0)),
    "d2": h([("app", 0.0703), ("tienda", 0.0705), ("web", 0.0707)]),
    "s1": h([("Argentina", 7), ("Chile", 381), ("Colombia", 399), ("España", 253), ("México", 18), ("Perú", 75)]),
    "s2": h([("app", 14506), ("tienda", 14368), ("web", 14783)]),
}

nb = Notebook()
nb.md("""
# Bloque 12 · Cuaderno de ejercicios: UDF, Pandas UDF y Arrow

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B12_teoria_udf_pandas_udf`.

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


import pandas as pd
from pyspark.sql import types as T

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
ventas.createOrReplaceTempView("ventas")
print("Listo: ventas (Parquet), clientes y productos cargados; vista temporal ventas creada.")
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
ejercicio("m1", "🟡", "UDF con nulos",
          """
Crea una UDF de Python `tipo_venta(id_tienda)` que devuelva `"online"` si `id_tienda` es nulo y `"fisica"` en caso
contrario. Cuenta las ventas por tipo, ordenadas por tipo.

Guarda `resultado_m1` como lista de tuplas `(tipo, ventas)`.
""",
          ["Declara el tipo de retorno: `@F.udf(\"string\")`.",
           "Dentro de la UDF, un nulo llega como `None`: compara con `is None`.",
           "`[tuple(r) for r in df.groupBy(...).count().orderBy(...).collect()]`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Función SQL",
          """
Crea una función SQL **temporal** `neto(c, p, d)` que devuelva `c * p * (1 - d)` y úsala en `spark.sql` para calcular
el neto total por `metodo_pago`, redondeado a 2 decimales y ordenado por método.

Guarda `resultado_m2` como lista de tuplas `(metodo_pago, neto)`.
""",
          ["`CREATE OR REPLACE TEMPORARY FUNCTION neto(c BIGINT, p DOUBLE, d DOUBLE) RETURNS DOUBLE RETURN ...`.",
           "La vista temporal `ventas` ya existe.",
           "`ROUND(SUM(neto(cantidad, precio_unitario, descuento)), 2)`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Las trampas del tipo de retorno",
          """
Sobre `clientes`:

1. Crea una UDF **sin tipo de retorno** que devuelva `edad * 2` (o `None` si la edad es nula) y aplícala en una columna
   `a`. ¿De qué tipo es `a` según `df.dtypes`?
2. Crea una UDF declarada como `IntegerType` que devuelva `str(edad)` y aplícala en una columna `b`. ¿Cuántos nulos hay
   en `b`?

Guarda `resultado_m3 = (tipo_de_a, nulos_en_b)`.
""",
          ["`dict(df.dtypes)[\"a\"]` devuelve el nombre del tipo.",
           "Sin tipo de retorno, Spark asume un tipo concreto. ¿Cuál?",
           "Si el valor devuelto no coincide con el tipo declarado, Spark no da error."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Pandas UDF Series a Series",
          """
Escribe una Pandas UDF `neto_pd(cantidad, precio, descuento)` que calcule el neto de cada venta. Calcula:

1. El total de `neto_pd` en todas las ventas, redondeado a 2 decimales.
2. El número de ventas donde `neto_pd` y la expresión nativa difieren en más de `1e-9`.

Guarda `resultado_d1 = (total, diferencias)`.
""",
          ["`@F.pandas_udf(\"double\")` y anotaciones `pd.Series -> pd.Series`.",
           "Dentro, las operaciones con Series son vectorizadas: `cantidad * precio * (1 - descuento)`.",
           "`F.abs(col_pandas - col_nativa) > 1e-9`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Pandas UDF de agregación",
          """
Con una Pandas UDF de agregación, calcula por `canal` el **descuento medio ponderado por la cantidad**
(`sum(descuento * cantidad) / sum(cantidad)`), redondeado a 4 decimales y ordenado por canal.

Guarda `resultado_d2` como lista de tuplas `(canal, descuento_ponderado)`.
""",
          ["La anotación `-> float` convierte la Pandas UDF en una agregación.",
           "La UDF puede recibir dos columnas: `def f(d: pd.Series, c: pd.Series) -> float`.",
           "Puedes envolver la llamada en `F.round(..., 4)` dentro del `agg`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · La trampa de los lotes (sin comprobación automática)

1. Escribe una Pandas UDF escalar `z(v)` que devuelva `(v - v.mean()) / v.std()` y aplícala a `precio_unitario` de las
   ventas. Calcula la media y la desviación del resultado.
2. Si tu entorno lo permite, cambia `spark.sql.execution.arrow.maxRecordsPerBatch` a `1000` y repite. ¿Cambia el
   resultado? ¿Por qué?
3. ¿Cómo calcularías el z-score correcto sin UDF?
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "El mejor cliente de cada país con applyInPandas",
          """
1. Con Spark, calcula el gasto total (neto) de cada cliente y añade su `pais`.
2. Con `groupBy("pais").applyInPandas(...)`, devuelve para cada país el cliente con **mayor gasto**.

Guarda `resultado_s1` como lista de tuplas `(pais, id_cliente)` ordenada por país.
""",
          ["Agrega primero con Spark: a pandas solo deben llegar grupos pequeños.",
           "Dentro de la función: `pdf.nlargest(1, \"gasto\")` o `sort_values(...).head(1)`.",
           "El esquema de salida debe coincidir con las columnas que devuelves, por ejemplo `\"pais string, id_cliente long\"`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Agregación parcial con mapInPandas",
          """
Con `mapInPandas`, calcula en cada lote las unidades vendidas por `canal` (una fila por canal y lote). Después, con
Spark, suma esos parciales para obtener el total por canal, ordenado por canal.

Guarda `resultado_s2` como lista de tuplas `(canal, unidades)`. Explica en Markdown por qué hace falta el segundo paso.
""",
          ["Tu función recibe un iterador de `pd.DataFrame`: `for pdf in lotes: yield pdf.groupby(\"canal\", as_index=False)[\"cantidad\"].sum()`.",
           "El esquema de salida: `\"canal string, cantidad long\"`.",
           "Un mismo canal aparece en varios lotes: hay que volver a agrupar con `groupBy(\"canal\").agg(F.sum(...))`."],
          "resultado_s2", ESPERADO["s2"])
nb.md("✍️ **Tu explicación (S2):** ")

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B12_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
