"""
Construye el notebook de ejercicios del Bloque 6 (transformaciones avanzadas): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_06_transformaciones_avanzadas" / "B06_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h([("app", 6632, 2689280.04), ("tienda", 6686, 2610761.65), ("web", 6682, 2823145.87)]),
    "m2": h([("billetera_digital", 2286, 58.2), ("efectivo", 2329, 58.2), ("tarjeta_credito", 2228, 55.8),
             ("tarjeta_debito", 2297, 56.7), ("transferencia", 2265, 56.3)]),
    "m3": h((4, 2, 4, 3)),
    "d1": h((6, 2839, 3009)),
    "d2": h((31, 6, 500, 35)),
    "s1": h((17, 458, 494)),
    "s2": h([("Deportes", 31, 224155.09), ("Hogar", 20, 153051.13), ("Libros", 46, 134235.01),
             ("Ropa", 56, 137445.18), ("Tecnología", 2, 1124370.32)]),
}

nb = Notebook()
nb.md("""
# Bloque 6 · Cuaderno de ejercicios: Transformaciones avanzadas

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B06_teoria_transformaciones_avanzadas`.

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


ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
clientes = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/clientes.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
ventas = ventas.withColumn("neto", F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")))
print("Listo: ventas (con la columna neto), clientes y productos cargados.")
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
ejercicio("m1", "🟡", "Resumen por canal",
          """
Agrupa `ventas` por `canal` y calcula el número de ventas y la suma de `neto`. Ordena por `canal`.

Guarda `resultado_m1` como una lista de tuplas `(canal, ventas, total)` con `total` redondeado a 2 decimales
con `round()` de Python.
""",
          ["`groupBy(\"canal\").agg(F.count(\"*\"), F.sum(\"neto\"))` y después `orderBy(\"canal\")`.",
           "`collect()` devuelve objetos `Row`: conviértelos con `(r[0], r[1], round(r[2], 2))`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Agregación condicional",
          """
Por cada `metodo_pago` calcula, **en un único `agg`**:

* `con_descuento`: cuántas ventas tienen `descuento > 0`.
* `pct`: qué porcentaje del total de ventas de ese método representan (0 a 100), redondeado a 1 decimal.

Ordena por `metodo_pago` y guarda `resultado_m2` como lista de tuplas `(metodo_pago, con_descuento, pct)`.
""",
          ["`F.count(F.when(cond, 1))` cuenta solo las filas que cumplen: `when` sin `otherwise` deja null en las demás.",
           "El promedio de una columna que vale 1 o 0 es una proporción: `F.avg(F.when(cond, 1).otherwise(0))`.",
           "Redondea en Python al final: `round(100 * proporcion, 1)`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "unionByName con columnas faltantes",
          """
```python
a = spark.createDataFrame([(1, "Ana", 30), (2, "Luis", 25)], "id INT, nombre STRING, edad INT")
b = spark.createDataFrame([("Eva", 3), ("Luis", 2)], "nombre STRING, id INT")
```

Combina `a` y `b` **por nombre de columna**, permitiendo columnas faltantes, y calcula:

1. Total de filas.
2. Filas con `edad` nula.
3. Filas distintas (todas las columnas).
4. Combinaciones distintas de `(id, nombre)`.

Guarda `resultado_m3 = (n1, n2, n3, n4)`. Predice antes de ejecutar. ¿Qué pasaría con `a.union(b)`?
""",
          ["`a.unionByName(b, allowMissingColumns=True)`.",
           "La columna que falta en `b` se rellena con null.",
           "Luis aparece dos veces, pero ¿son filas idénticas?"],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Tabla dinámica",
          """
Construye una tabla con una fila por `canal` y una columna por cada `metodo_pago`, con la suma de `cantidad`.

Guarda `resultado_d1 = (columnas, web_efectivo, web_credito)`:

* `columnas`: número de columnas de la tabla (incluida `canal`).
* `web_efectivo` y `web_credito`: los valores de la fila `web` para `efectivo` y `tarjeta_credito`.
""",
          ["`groupBy(\"canal\").pivot(\"metodo_pago\").agg(F.sum(\"cantidad\"))`.",
           "Pasar la lista de valores a `pivot` ahorra un job; aquí puedes probar con y sin ella.",
           "`fila = tabla.filter(\"canal = 'web'\").first()` y luego `fila[\"efectivo\"]`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Subtotales con rollup y cube",
          """
Con `clientes`, haz `rollup("pais", "segmento")` contando clientes y usando `F.grouping` para identificar
las filas de subtotal. Calcula:

1. `filas`: filas totales del resultado del rollup.
2. `subtotales_pais`: filas que son subtotal de un país (segmento agregado, país no agregado).
3. `gran_total`: el conteo de la fila del total general.
4. `filas_cube`: filas que tendría el mismo cálculo con `cube`.

Guarda `resultado_d2 = (filas, subtotales_pais, gran_total, filas_cube)`.
""",
          ["`clientes.rollup(\"pais\", \"segmento\").agg(F.count(\"*\").alias(\"n\"), F.grouping(\"segmento\").alias(\"gs\"), "
           "F.grouping(\"pais\").alias(\"gp\"))`.",
           "Subtotal de país: `gs = 1` y `gp = 0`. Total general: `gp = 1`.",
           "`cube` añade además los subtotales por segmento (país agregado)."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · union que no falla (sin comprobación automática)

1. Crea `x = clientes.select("nombre", "apellido")` e `y = clientes.select("apellido", "nombre")`.
2. Ejecuta `x.union(y).filter("nombre = 'Moreno'").count()`. ¿Por qué aparecen "Moreno" como nombre?
3. Repite con `unionByName` y compara. Explica qué tipo de errores puede ocultar `union` en un pipeline real.
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Clientes que dejaron de comprar",
          """
Une `ventas` con `productos` para obtener la `categoria` y el año de la venta (`F.year(F.to_timestamp("fecha_hora"))`).
Quédate con la categoría **Libros** y, para cada año, con la columna `id_cliente`. Calcula:

1. `perdidos`: clientes **distintos** que compraron libros en 2024 y no en 2025.
2. `fieles`: clientes distintos que compraron libros en ambos años.
3. `sobrantes`: filas que deja `exceptAll` entre las compras de 2024 y las de 2025 (con repeticiones).

Guarda `resultado_s1 = (perdidos, fieles, sobrantes)`.
""",
          ["`subtract` e `intersect` eliminan duplicados; `exceptAll` los conserva.",
           "`exceptAll` quita una aparición de cada fila de la derecha por cada aparición en la izquierda.",
           "Usa solo la columna `id_cliente` en los dos DataFrames."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Producto estrella por categoría con transform",
          """
Escribe dos funciones y encadénalas con `DataFrame.transform`:

* `con_categoria(df)`: une con `productos` para añadir `categoria`.
* `estrella(df)`: calcula el neto total de cada `(categoria, id_producto)` y, por categoría, devuelve el
  `id_producto` con mayor neto total y ese total.

Ordena por `categoria` y guarda `resultado_s2` como lista de tuplas `(categoria, id_producto, total)` con
`total` redondeado a 2 decimales.
""",
          ["Dos `groupBy` seguidos: primero por `(categoria, id_producto)` y luego por `categoria`.",
           "`F.max_by(\"id_producto\", \"total\")` devuelve el producto de la fila con el total máximo.",
           "`ventas.transform(con_categoria).transform(estrella)`."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B06_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
