"""
Construye el notebook de ejercicios del Bloque 15 (optimización de rendimiento): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_salidas import CODIGO_SALIDA
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_15_optimizacion" / "B15_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((5, 4004, 1)),
    "m2": h((40, 4, 7)),
    "m3": h((None, 13314, 66.6)),
    "d1": h((21, True, 1704)),
    "d2": h((3, 1)),
    "s1": h((6686, 20000, 13314, 369)),
    "s2": h((146000, 730)),
}

nb = Notebook()
nb.md("""
# Bloque 15 · Cuaderno de ejercicios: optimización de rendimiento

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B15_teoria_optimizacion`.

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('BLOQUE = "b15e"\n' + CODIGO_SALIDA.strip())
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
from contextlib import redirect_stdout

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
tiendas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/tiendas.csv")


def plan_texto(df, modo="simple"):
    b = io.StringIO()
    with redirect_stdout(b):
        df.explain(mode=modo)
    return b.getvalue()


print("Listo: ventas, productos, tiendas y plan_texto.")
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
ejercicio("m1", "🟡", "Poda de particiones",
          """
1. Escribe `ventas` en `f"{RUTA_SALIDA}/por_pago"` particionadas por `metodo_pago`, con **un archivo por carpeta**.
2. Cuenta cuántas carpetas `metodo_pago=...` se crearon.
3. Lee los datos, filtra `metodo_pago = 'efectivo'` y cuenta las filas y los **archivos distintos** leídos (columna
   oculta `_metadata.file_path`).

Guarda `resultado_m1 = (carpetas, filas_efectivo, archivos_leidos)`.
""",
          ["`repartition(\"metodo_pago\")` antes de `.write.partitionBy(\"metodo_pago\")`.",
           "`Path(ruta).iterdir()` y quédate con los nombres que empiezan por `metodo_pago=`.",
           "`df.select(\"_metadata.file_path\").distinct().count()`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Controlar el número de archivos",
          """
Escribe `ventas` en Parquet de tres formas y cuenta los archivos `.parquet` de cada carpeta con
`archivos_de_datos(ruta, ".parquet")`:

1. `repartition(40)`
2. `repartition(40)` y después `coalesce(4)`
3. `coalesce(1)` con la opción `maxRecordsPerFile = 3000`

Guarda `resultado_m2` como tupla de 3 enteros.
""",
          ["Usa `.mode(\"overwrite\")` para poder repetir el ejercicio.",
           "Cuidado: `ventas` se lee en **una** partición; `ventas.coalesce(4)` no puede subir a 4.",
           "`maxRecordsPerFile` corta un archivo cuando llega a ese número de filas."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Medir el sesgo",
          """
Encuentra la clave de `id_tienda` con **más ventas**, su número de filas y su porcentaje sobre el total (1 decimal).

Guarda `resultado_m3 = (clave, filas, porcentaje)`.
""",
          ["`groupBy(\"id_tienda\").count().orderBy(F.desc(\"count\")).first()`.",
           "Los nulos también forman un grupo en `groupBy`.",
           "`round(100 * filas / total, 1)`."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Agregación con sal",
          """
Calcula las unidades (`sum(cantidad)`) por `id_tienda` en dos fases con una sal `id_venta % 8`. Devuelve: el número
de filas del resultado final, si coincide exactamente con la agregación directa, y el tamaño (filas) del mayor grupo
`(id_tienda, sal)` de la fase 1.

Guarda `resultado_d1 = (filas_resultado, coincide, mayor_grupo_fase1)`.
""",
          ["Fase 1: `groupBy(\"id_tienda\", \"sal\")`; fase 2: `groupBy(\"id_tienda\")` sumando la fase 1.",
           "Compara con `exceptAll` en los dos sentidos.",
           "El mayor grupo: `groupBy(\"id_tienda\", \"sal\").count().agg(F.max(\"count\"))`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Quitar shuffles",
          """
Esta consulta calcula el neto por categoría:

```python
ingenuo = (ventas.repartition(50)
                 .join(productos.select("id_producto", "categoria").hint("merge"), "id_producto")
                 .groupBy("categoria").agg(F.sum(F.col("cantidad") * F.col("precio_unitario")).alias("bruto")))
```

Escribe una versión `mejorado` sin el `repartition` y con un broadcast join. Cuenta `hashpartitioning(` en el plan
de cada una.

Guarda `resultado_d2 = (hash_ingenuo, hash_mejorado)`.
""",
          ["`plan_texto(df).count(\"hashpartitioning(\")`.",
           "Un join con pista `merge` baraja los dos lados; el `groupBy` añade otro shuffle.",
           "`F.broadcast(productos.select(...))`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Investigar en la Spark UI (sin comprobación automática)

1. Ejecuta `ventas.join(tiendas, "id_tienda", "left").groupBy("id_tienda").count().collect()` con la pista
   `tiendas.hint("merge")`.
2. En la Spark UI, busca el stage del join: compara la duración y las filas de la tarea más lenta con la mediana.
   ¿Ves el efecto de la clave nula? ¿Hay *spill*?
3. ¿Qué cambiarías?
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Join con clave sesgada",
          """
1. Cuenta las filas de `ventas.join(tiendas, "id_tienda")` (inner) y de la versión `left`.
2. Calcula el tamaño del mayor grupo de `id_tienda` en `ventas` **antes** y **después** de quitar los nulos.

Guarda `resultado_s1 = (filas_inner, filas_left, mayor_antes, mayor_despues)`.
""",
          ["En un inner join, las claves nulas nunca coinciden.",
           "`filter(F.col(\"id_tienda\").isNotNull())`.",
           "El mayor grupo: `groupBy(\"id_tienda\").count().agg(F.max(\"count\")).first()[0]`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Estimar archivos al particionar",
          """
Vas a escribir 2 años de datos (730 días) con `partitionBy("fecha")` justo después de un `groupBy` (200 particiones
de shuffle, y cada partición contiene filas de todos los días).

1. ¿Cuántos archivos se pueden crear como máximo si escribes directamente?
2. ¿Cuántos si antes haces `repartition("fecha")` (un archivo por día)?

Guarda `resultado_s2 = (maximo_directo, con_repartition)`. Explica en Markdown cuál prefieres y por qué.
""",
          ["Cada tarea escribe un archivo por cada valor de `fecha` que contiene.",
           "Tareas × valores.",
           "Con `repartition(\"fecha\")`, cada día queda en una sola tarea."],
          "resultado_s2", ESPERADO["s2"])
nb.md("✍️ **Tu explicación (S2):** ")

nb.code('''
# 🧹 Limpieza: borra lo que escribiste en este cuaderno
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("Carpeta de salidas eliminada:", not Path(RUTA_SALIDA).exists())
''')

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B15_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
