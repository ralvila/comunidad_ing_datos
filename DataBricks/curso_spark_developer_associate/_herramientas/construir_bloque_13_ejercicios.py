"""
Construye el notebook de ejercicios del Bloque 13 (caché, persistencia y variables compartidas): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_13_cache_persistencia" / "B13_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h(((True, True, False, False, 2), ["DISK_ONLY", "DISK_ONLY_2", "DISK_ONLY_3"])),
    "m2": h((4735.2, 2367.6, 3156.8, 819.2)),
    "m3": h((597, 8595, 13314)),
    "d1": h([("Deportes", 149924.81), ("Hogar", 144468.57), ("Libros", 0.0), ("Ropa", 71389.13),
             ("Tecnología", 956111.06)]),
    "d2": h((True, False, True)),
    "s1": h([("app", "2025-08"), ("tienda", "2024-05"), ("web", "2024-03")]),
    "s2": h((307.2, 480)),
}

nb = Notebook()
nb.md("""
# Bloque 13 · Cuaderno de ejercicios: caché, persistencia y variables compartidas

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B13_teoria_cache_persistencia`.

> ⚠️ Estos ejercicios funcionan en **Databricks Free Edition (serverless)**, donde no hay `cache()` ni
> `SparkContext`. El ejercicio D3 necesita un entorno local o un clúster clásico.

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


from pyspark import StorageLevel

ventas = spark.read.parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
IVA = {"Libros": 0.0, "Ropa": 0.12, "Hogar": 0.16, "Deportes": 0.16, "Tecnología": 0.19}
print("Listo: ventas (Parquet), productos y el diccionario IVA.")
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
ejercicio("m1", "🟡", "Anatomía de un StorageLevel",
          """
1. Obtén las cinco propiedades de `StorageLevel.MEMORY_AND_DISK_2` en este orden:
   `(useDisk, useMemory, useOffHeap, deserialized, replication)`.
2. De la lista `["MEMORY_ONLY", "MEMORY_AND_DISK", "DISK_ONLY", "DISK_ONLY_2", "DISK_ONLY_3", "MEMORY_ONLY_2", "OFF_HEAP"]`,
   devuelve **ordenados** los nombres de los niveles que **no usan memoria**.

Guarda `resultado_m1 = (tupla_propiedades, lista_nombres)`.
""",
          ["`getattr(StorageLevel, nombre)` devuelve el nivel a partir de su nombre.",
           "Cada nivel tiene los atributos `useDisk`, `useMemory`, `useOffHeap`, `deserialized` y `replication`.",
           "`sorted([...])` para la lista."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Calcular la memoria de un ejecutor",
          """
Un ejecutor tiene `spark.executor.memory = 8g` (8 192 MB) y las fracciones por defecto. Calcula, en MB y redondeado a
1 decimal:

1. La memoria de Spark (ejecución + almacenamiento).
2. La zona de almacenamiento protegida.
3. La memoria de usuario.
4. La memoria de overhead por defecto (`máx(384, 10 %)`).

Guarda `resultado_m2 = (spark, almacenamiento, usuario, overhead)`.
""",
          ["Resta primero los 300 MB reservados.",
           "`spark.memory.fraction = 0.6` y `spark.memory.storageFraction = 0.5`.",
           "El overhead se calcula sobre los 8 192 MB completos: `max(384, 0.1 * 8192)`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Contadores sin acumuladores",
          """
En **una sola acción** sobre `ventas`, cuenta: las ventas con `cantidad == 10`, las ventas **sin descuento**
(`descuento == 0`) y las ventas **sin tienda** (`id_tienda` nulo).

Guarda `resultado_m3 = (cantidad_10, sin_descuento, sin_tienda)` como enteros.
""",
          ["`F.sum(F.when(condicion, 1).otherwise(0))` cuenta las filas que cumplen la condición.",
           "Pon las tres agregaciones en el mismo `select` y llama a `.first()` una vez.",
           "`F.col(\"id_tienda\").isNull()`."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Un diccionario dentro del plan",
          """
Sin joins, sin UDF y sin `SparkContext`, convierte el diccionario `IVA` en una columna `map` con `F.create_map` y
calcula el **IVA total** por categoría (neto × tasa) de todas las ventas, redondeado a 2 decimales y ordenado por
categoría. (Sí necesitas un join con `productos` para conocer la categoría de cada venta).

Guarda `resultado_d1` como lista de tuplas `(categoria, iva_total)`.
""",
          ["`from itertools import chain` y `F.create_map(*[F.lit(x) for x in chain(*IVA.items())])`.",
           "Se accede al mapa con `mapa[F.col(\"categoria\")]`.",
           "neto = `cantidad * precio_unitario * (1 - descuento)`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Pistas de join y el plan",
          """
Une `ventas` con `productos` por `id_producto` de dos formas: con `F.broadcast(productos)` y con
`productos.hint("merge")`. Para cada una, comprueba si el texto del plan (`explain()`) contiene la palabra
`"Broadcast"`. Comprueba también que ambas uniones devuelven el mismo número de filas.

Guarda `resultado_d2 = (broadcast_en_plan_1, broadcast_en_plan_2, mismo_numero_de_filas)`.
""",
          ["Captura el plan con `io.StringIO()` y `contextlib.redirect_stdout`.",
           "La pista `merge` pide un sort-merge join aunque la tabla sea pequeña.",
           "Usa `in` sobre el texto del plan para buscar la palabra."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Experimento de caché (sin comprobación; local o clúster clásico)

1. Construye un DataFrame caro (join de ventas y productos + agregación por categoría y mes).
2. Mide el tiempo de dos `collect()` seguidos sin caché.
3. Haz `cache()`, después `show(1)`, y revisa en la Spark UI (pestaña *Storage*) qué fracción quedó en caché. Luego
   haz `count()` y vuelve a mirar. ¿Qué diferencia ves?
4. Libera la caché y explica en qué casos reales cachearías este DataFrame.
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Reutilizar sin caché",
          """
En serverless no puedes cachear, pero sí **materializar un resultado pequeño**. Calcula con Spark el neto por `canal`
y mes (`yyyy-MM`), tráelo al driver **una sola vez** y, en Python puro, encuentra el **mes con más neto** de cada
canal.

Guarda `resultado_s1` como lista de tuplas `(canal, mes)` ordenada por canal.
""",
          ["`F.date_format(F.to_timestamp(\"fecha_hora\"), \"yyyy-MM\")` da el mes.",
           "Son solo 72 filas: `collect()` o `toPandas()` es seguro aquí.",
           "En Python: un diccionario `canal -> (neto, mes)` que guarda el máximo."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Particiones contra el GC",
          """
Un trabajo procesa **60 GB** en **200** particiones y la Spark UI muestra un GC Time muy alto. Calcula:

1. El tamaño medio de cada partición en MB (1 GB = 1 024 MB), redondeado a 1 decimal.
2. El **número mínimo** de particiones para que cada una tenga **128 MB o menos**.

Guarda `resultado_s2 = (mb_por_particion, particiones_necesarias)`. Explica en Markdown por qué más particiones
pueden reducir el tiempo de GC.
""",
          ["60 × 1 024 / 200.",
           "`math.ceil(total_mb / 128)`.",
           "Cada tarea procesa una partición: particiones más pequeñas implican menos objetos vivos a la vez por tarea."],
          "resultado_s2", ESPERADO["s2"])
nb.md("✍️ **Tu explicación (S2):** ")

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B13_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
