"""
Construye el notebook de ejercicios del Bloque 21 (buenas prácticas de desarrollo): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_21_buenas_practicas" / "B21_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h(("id_venta", "fecha_hora", "precio_unitario", "metodo_de_pago", "total_usd", "ano_fiscal")),
    "m2": h((("importe", "mes", "es_grande"), 3233, 24)),
    "m3": h((("app", 3289, 1319250.15), ("tienda", 3262, 1280966.7), ("web", 3344, 1400061.22))),
    "d1": h((("INFO", "Filas leídas: 6"), ("WARNING", "Filas con cantidad o precio no positivos: 2"),
             ("ERROR", "Filas sin canal: 1"))),
    "d2": h((True, False)),
    "s1": h((("billetera_digital", 667, 1450), ("efectivo", 644, 1437), ("tarjeta_credito", 675, 1534),
             ("tarjeta_debito", 681, 1590), ("transferencia", 677, 1420))),
    "s2": h((("id_unico", 1), ("canal_informado", 1), ("cantidad_positiva", 1), ("precio_positivo", 1),
             ("descuento_valido", 2), ("fecha_legible", 2))),
}
SETUP = r'''
# 🧰 Datos de los ejercicios (no modificar)
import logging
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")

NOMBRES_SUCIOS = ["Id Venta", "FechaHora", "precio-unitario", "  Método de Pago ", "TOTAL$USD", "año_fiscal"]

SUCIOS = spark.createDataFrame(
    [(1, "web", 2, 10.0, 0.1, "2024-01-05 10:00:00"), (2, "tienda", 0, 5.0, 0.0, "2024-01-06 11:00:00"),
     (3, "app", 1, -3.0, 0.2, "2024/01/07"), (4, None, 5, 7.5, 0.9, "2024-01-08 09:30:00"),
     (5, "tienda", 3, 12.0, None, None), (5, "web", 1, 8.0, 0.0, "2024-01-09 18:45:00")],
    "id_venta int, canal string, cantidad int, precio_unitario double, descuento double, fecha_hora string")


def importe_correcto(df: DataFrame) -> DataFrame:
    return df.withColumn("importe", F.round(
        F.col("cantidad") * F.col("precio_unitario") * (1 - F.coalesce(F.col("descuento"), F.lit(0.0))), 2))


def importe_con_error(df: DataFrame) -> DataFrame:
    return df.withColumn("importe", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2))


CONFIG = {"filtros": ["canal = 'web'", "fecha_hora >= '2025-01'"], "agrupar_por": ["metodo_pago"],
          "metricas": {"ventas": "count(*)", "unidades": "sum(cantidad)"}, "orden": "metodo_pago"}
print("Listo: ventas, clientes, NOMBRES_SUCIOS, SUCIOS, importe_correcto, importe_con_error, CONFIG")
'''

nb = Notebook()
nb.md("""
# Bloque 21 · Cuaderno de ejercicios: buenas prácticas de desarrollo

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B21_teoria_buenas_practicas`.

> 💡 Además de pasar la comprobación, intenta que tu código sea **limpio**: nombres claros, funciones pequeñas,
> constantes y docstrings.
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
ejercicio("m1", "🟡", "Nombres en snake_case",
          """
Escribe `a_snake_case(nombre)` que convierta un nombre de columna a `snake_case`:

* quita tildes y eñes (`á → a`, `ñ → n`) y espacios al principio y al final;
* separa las palabras en *camelCase* (`FechaHora → fecha_hora`);
* cambia cualquier secuencia de caracteres que no sean letras o números por `_`, en minúsculas y sin `_` en los
  extremos.

Aplícala a `NOMBRES_SUCIOS` y guarda `resultado_m1` como tupla.
""",
          ["`unicodedata.normalize(\"NFKD\", s).encode(\"ascii\", \"ignore\").decode()` quita las tildes.",
           "`re.sub(r\"(?<=[a-z0-9])(?=[A-Z])\", \"_\", s)` inserta `_` antes de una mayúscula precedida de minúscula.",
           "Después `re.sub(r\"[^a-z0-9]+\", \"_\", s.lower()).strip(\"_\")`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Varias columnas de una vez",
          """
Sin bucles de `withColumn`, añade a `ventas` en **una sola llamada**:

* `importe`: `cantidad * precio_unitario * (1 - descuento)` redondeado a 2 decimales;
* `mes`: los 7 primeros caracteres de `fecha_hora`;
* `es_grande`: `True` si `cantidad >= 4`.

Guarda `resultado_m2 = (ultimas_3_columnas, ventas_grandes, meses_distintos)`.
""",
          ["`df.withColumns({\"importe\": ..., \"mes\": ..., \"es_grande\": ...})`.",
           "`tuple(r.columns[-3:])`.",
           "`r.select(\"mes\").distinct().count()`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Pipeline con transform",
          """
Escribe cuatro funciones y encadénalas con `transform`:

1. `limpiar(df)`: quita las filas con `id_cliente` nulo.
2. `con_importe(df)`: añade `importe` (sin redondear).
3. `solo_anio(anio)`: **fábrica** que devuelve una función que deja las ventas cuya `fecha_hora` empieza por ese año.
4. `resumir(df)`: por `canal`, número de ventas (`ventas`) e importe total redondeado a 2 (`total`), ordenado por
   canal.

Aplica el pipeline con el año 2025 y guarda `resultado_m3` como tupla de `(canal, ventas, total)`.
""",
          ["`ventas.transform(limpiar).transform(con_importe).transform(solo_anio(2025)).transform(resumir)`.",
           "Dentro de la fábrica, define y devuelve una función interna `_f(df)`.",
           "`F.col(\"fecha_hora\").startswith(str(anio))`."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Capturar el log",
          """
Crea un `logging.Handler` propio que guarde cada registro como `(levelname, mensaje)` en una lista. Configura el
logger `"b21.d1"` en nivel `INFO`, solo con tu manejador y sin propagar. Después, sobre `SUCIOS`:

1. `INFO`: `"Filas leídas: N"`.
2. Si hay filas con `cantidad <= 0` o `precio_unitario <= 0`, `WARNING`: `"Filas con cantidad o precio no positivos: N"`.
3. Un `DEBUG` cualquiera (no debe guardarse).
4. Si hay filas con `canal` nulo, `ERROR`: `"Filas sin canal: N"`.

Guarda `resultado_d1` como tupla de los registros guardados.
""",
          ["Hereda de `logging.Handler` y sobrescribe `emit(self, record)`; usa `record.getMessage()`.",
           "`log.handlers.clear()` evita manejadores repetidos si re-ejecutas la celda.",
           "Usa el formato perezoso: `log.info(\"Filas leídas: %d\", n)`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Una prueba que detecta el error",
          """
`importe_correcto` e `importe_con_error` deberían calcular `importe` (redondeado a 2) tratando un `descuento` nulo
como 0. Construye a mano el DataFrame `esperado` para la entrada `SUCIOS.select("cantidad", "precio_unitario",
"descuento")` y escribe `pasa(funcion)` que devuelva `True` si el resultado coincide **sin importar el orden**.

Guarda `resultado_d2 = (pasa(importe_correcto), pasa(importe_con_error))`.
""",
          ["El esperado tiene 4 columnas: las 3 de entrada y `importe` (double).",
           "Calcula a mano: `2 * 10.0 * (1 - 0.1) = 18.0`, y con descuento nulo `3 * 12.0 = 36.0`.",
           "`exceptAll` en los dos sentidos (o `assertDataFrameEqual` dentro de un `try`)."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Revisión de código (sin comprobación automática)

Señala al menos **cinco** problemas de este fragmento y escribe una versión corregida:

```python
from pyspark.sql.functions import *
def proceso():
    df = spark.read.csv("/Volumes/workspace/curso_spark/datos/csv/ventas.csv", header=True)
    for c in ["cantidad", "precio_unitario", "descuento"]:
        df = df.withColumn(c, df[c].cast("double"))
    print(df.count())
    total = 0
    for fila in df.collect():
        total += fila.cantidad * fila.precio_unitario
    try:
        df.write.saveAsTable("resumen")
    except:
        pass
    return total
```
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. \n5. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Pipeline guiado por configuración",
          """
Escribe `ejecutar(df, config)` que aplique un pipeline descrito en un diccionario como `CONFIG`:

* `filtros`: lista de condiciones SQL que se aplican en orden;
* `agrupar_por`: columnas de agrupación;
* `metricas`: `{nombre: expresion_sql}`;
* `orden`: columna para ordenar.

Aplícala a `ventas` con `CONFIG` y guarda `resultado_s1` como tupla de tuplas (una por fila, en el orden de las
columnas del resultado).
""",
          ["`F.expr(condicion)` convierte una cadena SQL en una columna.",
           "`[F.expr(e).alias(n) for n, e in config[\"metricas\"].items()]`.",
           "`tuple(tuple(fila) for fila in resultado.collect())`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Reglas de calidad en una sola pasada",
          """
Define estas reglas (deben **cumplirse**) y cuenta cuántas filas de `SUCIOS` las **incumplen**, con **una sola
acción**:

| Regla | Condición |
|---|---|
| `id_unico` | Filas menos `id_venta` distintos |
| `canal_informado` | `canal IS NOT NULL` |
| `cantidad_positiva` | `cantidad > 0` |
| `precio_positivo` | `precio_unitario > 0` |
| `descuento_valido` | `descuento BETWEEN 0 AND 0.5` |
| `fecha_legible` | `try_to_timestamp(fecha_hora, 'yyyy-MM-dd HH:mm:ss') IS NOT NULL` |

Una condición que da **nulo** cuenta como incumplida. Guarda `resultado_s2` como tupla de `(regla, filas)` en el orden
de la tabla.
""",
          ["`F.sum(F.when(~F.coalesce(F.expr(cond), F.lit(False)), 1).otherwise(0)).alias(nombre)`.",
           "`id_unico` no es una condición por fila: `F.count(\"*\") - F.countDistinct(\"id_venta\")`.",
           "Pon todas las expresiones en un único `select(...).first()`."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B21_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
