"""
Construye el notebook de ejercicios del Bloque 16 (depuración y resolución de problemas): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_16_depuracion" / "B16_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h(("UNRESOLVED_COLUMN", "DIVIDE_BY_ZERO", "CAST_INVALID_INPUT")),
    "m2": h(("42", "22", "22")),
    "m3": h((2, 3, 1)),
    "d1": h((8595, "DIVIDE_BY_ZERO")),
    "d2": h((3, "UNRESOLVED_COLUMN", 2, "CAST_INVALID_INPUT")),
    "s1": h((13314, 6686, 0, 0)),
    "s2": h((True, False, False)),
}

nb = Notebook()
nb.md("""
# Bloque 16 · Cuaderno de ejercicios: depuración y resolución de problemas

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B16_teoria_depuracion`.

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


from pyspark.errors import PySparkException

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
sucios = spark.createDataFrame([("10",), ("x",), ("7.5",), (None,), ("-3",), ("1e3",)], "valor string")

# Dos pipelines con un paso roto cada uno (para el ejercicio D2)
PASOS_A = [
    lambda df: df.filter(F.col("canal") == "web"),
    lambda df: df.withColumn("neto", F.col("cantidad") * F.col("precio_unitario")),
    lambda df: df.withColumn("dia", F.to_date("fecha_hora")),
    lambda df: df.withColumn("iva", F.col("importe") * 0.19),
    lambda df: df.groupBy("dia").agg(F.sum("neto")),
]
PASOS_B = [
    lambda df: df.select("id_venta", "metodo_pago", "cantidad"),
    lambda df: df.filter(F.col("cantidad") > 1),
    lambda df: df.withColumn("codigo_pago", F.col("metodo_pago").cast("int")),
    lambda df: df.groupBy("codigo_pago").count(),
]
print("Listo: ventas, sucios, PASOS_A y PASOS_B.")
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
ejercicio("m1", "🟡", "Clase de error",
          """
Ejecuta cada operación dentro de un `try` y guarda la **clase de error** (solo la parte antes del primer punto, por
ejemplo `UNRESOLVED_COLUMN` de `UNRESOLVED_COLUMN.WITH_SUGGESTION`):

1. `ventas.select("monto").collect()`
2. `ventas.select(F.col("cantidad") / F.lit(0)).collect()`
3. `ventas.select(F.col("metodo_pago").cast("int")).collect()`

Guarda `resultado_m1` como tupla de 3 textos.
""",
          ["`except PySparkException as e:` y `e.getErrorClass()`.",
           "`texto.split(\".\")[0]` se queda con la parte antes del punto.",
           "Escribe una función auxiliar que reciba un `lambda` y devuelva la clase."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Familia del SQLSTATE",
          """
Para las mismas tres operaciones, obtén los **dos primeros caracteres** del SQLSTATE.

Guarda `resultado_m2` como tupla de 3 textos.
""",
          ["`e.getSqlState()` devuelve 5 caracteres.",
           "`[:2]`.",
           "`42` = análisis; `22` = datos."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Datos sucios con try_cast",
          """
Con el DataFrame `sucios` (columna `valor`), cuenta los valores **válidos** como entero, los **inválidos** (no nulos
que no se pueden convertir) y los **nulos** originales.

Guarda `resultado_m3 = (validos, invalidos, nulos)`.
""",
          ["`F.expr(\"try_cast(valor AS INT)\")`.",
           "Inválido: `valor IS NOT NULL AND try_cast(...) IS NULL`.",
           "Con ANSI, `'7.5'` y `'1e3'` no son enteros válidos."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "try_divide frente a la división",
          """
1. Cuenta cuántas filas de `ventas` dan `null` en `try_divide(precio_unitario, descuento)`.
2. Ejecuta la división normal (`F.col("precio_unitario") / F.col("descuento")`) con una acción y captura la clase de
   error.

Guarda `resultado_d1 = (nulos_try_divide, clase_error)`.
""",
          ["`F.try_divide(\"precio_unitario\", \"descuento\")`.",
           "Los nulos vienen de los descuentos iguales a 0.",
           "La división normal falla al ejecutar una acción, no al definirla."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "El primer paso roto",
          """
Escribe `primer_paso_roto(df, pasos)` que aplique los pasos uno a uno y, tras cada uno, fuerce la ejecución con
`limit(1).collect()`. Debe devolver `(indice, clase)` del primer paso que falla (índice desde 0 y clase antes del
primer punto), o `None` si ninguno falla. Aplícala a `PASOS_A` y `PASOS_B` sobre `ventas`.

Guarda `resultado_d2 = (indice_a, clase_a, indice_b, clase_b)`.
""",
          ["Pon `paso(df)` y `limit(1).collect()` dentro del mismo `try`.",
           "En `PASOS_A` falla un nombre de columna; en `PASOS_B`, un dato.",
           "Aplica los pasos de forma acumulada: `df = paso(df)`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Logs y Spark UI (sin comprobación automática)

1. Configura un `logging.Logger` con formato `%(asctime)s | %(levelname)s | %(message)s` y registra el número de
   ventas y el porcentaje sin tienda.
2. Provoca un `PythonException` con una UDF que divida por `descuento`. Localiza en el mensaje la línea de tu función.
3. En la Spark UI, busca el job fallido: ¿en qué stage falló? ¿cuántas veces se reintentó la tarea?
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Validar supuestos de los datos",
          """
Escribe una función `validar(df)` que devuelva, en **una sola acción**:

1. Ventas que **no** son de canal `tienda` y no tienen `id_tienda` (esperable: online).
2. Ventas de canal `tienda` **con** `id_tienda`.
3. Fechas (`fecha_hora`) que no se pueden convertir con `try_to_timestamp`.
4. `id_venta` duplicados (filas menos valores distintos).

Guarda `resultado_s1 = validar(ventas)` como tupla de 4 enteros.
""",
          ["Usa `F.sum(F.when(condicion, 1).otherwise(0))` para cada conteo.",
           "`F.count(\"*\") - F.countDistinct(\"id_venta\")` para los duplicados.",
           "Convierte cada valor con `int(...)`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Comparar DataFrames",
          """
Escribe `iguales(a, b)`: `True` si tienen el mismo esquema (nombres y tipos, en orden) y las mismas filas sin
importar el orden (con duplicados). Aplícala a:

1. `ventas` y `ventas.orderBy(F.desc("id_venta"))`
2. `ventas` y `ventas.limit(19999)`
3. `ventas` y `ventas.withColumn("cantidad", F.col("cantidad").cast("double"))`

Guarda `resultado_s2` como tupla de 3 booleanos.
""",
          ["Compara `[(f.name, f.dataType) for f in df.schema]`.",
           "`exceptAll` respeta duplicados; `subtract` no.",
           "Comprueba en los dos sentidos."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B16_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
