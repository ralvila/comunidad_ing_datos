"""
Construye el notebook de ejercicios del Bloque 7 (joins): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_07_joins" / "B07_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((6686, 20000, 13314)),
    "m2": h((4, 6, 8, 2, 2, 5)),
    "m3": h((500, 14, 12)),
    "d1": h([("Argentina", 54), ("Chile", 45), ("Colombia", 49), ("España", 48), ("México", 41), ("Perú", 51)]),
    "d2": h([("económico", 3638, 275273.2), ("medio", 12278, 2743074.24), ("premium", 4084, 5104843.1)]),
    "s1": h((2493, "Arequipa", 351)),
    "s2": h(("TiendaDatos Guadalajara", 1.12, 8)),
}

nb = Notebook()
nb.md("""
# Bloque 7 · Cuaderno de ejercicios: Joins

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B07_teoria_joins`.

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
tiendas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/tiendas.csv")
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
ventas = ventas.withColumn("neto", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2))
print("Listo: ventas (con la columna neto), clientes, tiendas y productos cargados.")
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
ejercicio("m1", "🟡", "¿Dónde están las ventas que faltan?",
          """
Une `ventas` con `tiendas` por `id_tienda` y calcula:

1. Filas con un **inner** join.
2. Filas con un **left** join.
3. Ventas **sin** tienda que encuentre pareja (usa el tipo de join adecuado, no un filtro de nulos).

Guarda `resultado_m1 = (n_inner, n_left, n_sin_tienda)`.
""",
          ["La clave por nombre: `ventas.join(tiendas, \"id_tienda\", how)`.",
           "Para \"filas de la izquierda sin pareja\" existe un tipo de join específico.",
           "¿Qué canales no tienen tienda?"],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Predice los conteos",
          """
```python
a = spark.createDataFrame([(1, "a1"), (1, "a2"), (2, "a3"), (None, "a4")], "k INT, va STRING")
b = spark.createDataFrame([(1, "b1"), (1, "b2"), (3, "b3"), (None, "b4")], "k INT, vb STRING")
```

**Antes de ejecutar**, escribe en un comentario cuántas filas devuelve cada join por `k`: inner, left, full,
left_semi y left_anti. Añade un sexto número: el inner join con la condición `a.k.eqNullSafe(b.k)`.

Guarda `resultado_m2` como tupla de 6 enteros en ese orden.
""",
          ["La clave 1 aparece dos veces en cada lado: ¿cuántas parejas forma?",
           "`left_semi` no duplica filas aunque haya varias parejas.",
           "Las claves nulas no emparejan por igualdad; con `eqNullSafe` sí."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Columnas duplicadas",
          """
Une `clientes` con `tiendas` por país **y** ciudad de dos formas:

* `por_expresion`: con una expresión `(clientes.pais == tiendas.pais) & (clientes.ciudad == tiendas.ciudad)`.
* `por_nombre`: con la lista `["pais", "ciudad"]`.

Guarda `resultado_m3 = (filas, columnas_expresion, columnas_nombre)` con el número de filas (iguales en ambas) y el
número de columnas de cada resultado.
""",
          ["`len(df.columns)`.",
           "Con la expresión, `pais` y `ciudad` aparecen dos veces.",
           "Con la lista de nombres aparecen una sola vez."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Clientes ausentes por país",
          """
Cuenta, por `pais`, los clientes que **no** hicieron ninguna compra por la `app` en **diciembre de 2025**.
Ordena por `pais` y guarda `resultado_d1` como lista de tuplas `(pais, clientes)`.
""",
          ["Filtra las ventas con `F.year(F.to_timestamp(\"fecha_hora\")) == 2025`, el mes 12 y el canal.",
           "`left_anti` de clientes contra esas ventas.",
           "`groupBy(\"pais\").count()` y convierte cada `Row` con `tuple(r)`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Join por rangos",
          """
```python
rangos = spark.createDataFrame([(0.0, 50.0, "económico"), (50.0, 200.0, "medio"), (200.0, 1e9, "premium")],
                               "desde DOUBLE, hasta DOUBLE, gama STRING")
```

Asigna a cada venta su `gama` según su `precio_unitario` (`desde` incluido, `hasta` excluido) y calcula por gama
el número de ventas y el total neto. Ordena por `gama` y guarda `resultado_d2` como lista de tuplas
`(gama, ventas, total)` con `total` redondeado a 2 decimales.
""",
          ["La condición es una desigualdad: `(ventas.precio_unitario >= rangos.desde) & (... < rangos.hasta)`.",
           "`rangos` es diminuto: márcalo con `F.broadcast`.",
           "Comprueba que la suma de ventas por gama da 20.000."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Lee el plan (sin comprobación automática)

1. Ejecuta `ventas.join(tiendas, "id_tienda").explain()` y busca el tipo de join. ¿Spark eligió broadcast solo?
2. Repite con `ventas.join(tiendas.hint("merge"), "id_tienda").explain()`. ¿Qué cambia?
3. ¿Por qué en un `left` join no se puede hacer broadcast de `ventas` (la tabla izquierda)?
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Self join: vecinos del mismo segmento",
          """
Forma todas las **parejas** de clientes distintos que viven en la misma `ciudad` **y** pertenecen al mismo
`segmento`, contando cada pareja una sola vez. Después busca la ciudad con más parejas (en caso de empate, la
primera en orden alfabético).

Guarda `resultado_s1 = (parejas, ciudad_top, parejas_ciudad_top)`.
""",
          ["Alias: `x, y = clientes.alias(\"x\"), clientes.alias(\"y\")`.",
           "La condición `F.col(\"x.id_cliente\") < F.col(\"y.id_cliente\")` evita duplicados y parejas consigo mismo.",
           "Agrupa por `F.col(\"x.ciudad\")` y ordena por conteo descendente y ciudad."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "La tienda que más supera a su país",
          """
1. Calcula el total neto de cada tienda física (`round(sum(neto), 2)`).
2. Calcula el promedio de esos totales por país (`round(avg(total), 2)`).
3. Une ambos y calcula `indice = round(total / promedio_pais, 2)`.

Guarda `resultado_s2 = (tienda_top, indice_top, tiendas_sobre_media)`: la tienda con mayor índice (empate: la
primera por `nombre_tienda`), su índice y cuántas tiendas tienen índice mayor que 1.
""",
          ["Inner join `ventas`–`tiendas`: aquí solo interesan las ventas físicas.",
           "El agregado por país tiene 6 filas: perfecto para `F.broadcast`.",
           "Ordena con `orderBy(F.desc(\"indice\"), \"nombre_tienda\")`."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B07_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
