"""
Construye el notebook de ejercicios del Bloque 10 (window functions): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_10_window_functions" / "B10_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h(([1, 2, 2, 2, 5], [1, 2, 2, 2, 3], [0.0, 0.25, 0.25, 0.25, 1.0])),
    "m2": h([("Deportes", 33, 804), ("Hogar", 20, 837), ("Libros", 48, 759), ("Ropa", 52, 829), ("Tecnología", 4, 875)]),
    "m3": h((656, 294)),
    "d1": h((17.7, 1103, 500)),
    "d2": h((13102.86, "2025-10-11", 16846.05)),
    "s1": h((170, 500, "2025-08-15")),
    "s2": h((4, 9.11, 3)),
}

nb = Notebook()
nb.md("""
# Bloque 10 · Cuaderno de ejercicios: Window functions

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B10_teoria_window_functions`.

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib
from pyspark.sql import functions as F
from pyspark.sql.window import Window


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
ventas = (ventas.withColumn("ts", F.to_timestamp("fecha_hora"))
                .withColumn("neto", F.round(F.col("cantidad") * F.col("precio_unitario") * (1 - F.col("descuento")), 2)))
notas = spark.createDataFrame([
    ("A", "Ana", 90), ("A", "Luis", 85), ("A", "Eva", 85), ("A", "Juan", 70),
    ("B", "Sara", 95), ("B", "Tomás", 80), ("B", "Rita", 80), ("B", "Pablo", 80), ("B", "Inés", 60)],
    "grupo STRING, alumno STRING, nota INT")
print("Listo: ventas (con ts y neto), clientes, tiendas, productos y notas cargados.")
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
ejercicio("m1", "🟡", "rank, dense_rank y percent_rank",
          """
Con la tabla `notas`, calcula para el **grupo B** (orden por `nota` descendente) `rank`, `dense_rank` y
`percent_rank` (redondeado a 2 decimales). Ordena el resultado por `nota` descendente y `alumno`.

Guarda `resultado_m1 = (ranks, dense_ranks, percent_ranks)` como tres listas. **Predice antes de ejecutar.**
""",
          ["`w = Window.partitionBy(\"grupo\").orderBy(F.desc(\"nota\"))`.",
           "Tres alumnos empatan con 80: ¿qué puesto recibe Inés con `rank` y con `dense_rank`?",
           "`percent_rank = (rank - 1) / (filas - 1)`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "El producto estrella de cada categoría",
          """
Calcula las unidades vendidas (`sum(cantidad)`) por `categoria` e `id_producto` y quédate, con `row_number`, con el
producto de más unidades de cada categoría (empate: el `id_producto` menor).

Guarda `resultado_m2` como lista de tuplas `(categoria, id_producto, unidades)` ordenada por categoría.
""",
          ["Une `ventas` con `productos` para obtener la categoría.",
           "`Window.partitionBy(\"categoria\").orderBy(F.desc(\"unidades\"), \"id_producto\")`.",
           "Filtra `rn == 1`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Acumulados de enero",
          """
Con las ventas de **enero de 2025**, agrupa por día (`to_date(ts)`) sumando `cantidad` y contando ventas. Calcula
los acumulados de ambos valores desde el 1 de enero.

Guarda `resultado_m3 = (cantidad_acumulada, ventas_acumuladas)` tal como quedan el **10 de enero**.
""",
          ["`Window.orderBy(\"dia\").rowsBetween(Window.unboundedPreceding, Window.currentRow)`.",
           "Aquí no hace falta `partitionBy`: son solo 31 filas.",
           "Filtra `dia == '2025-01-10'` después de calcular los acumulados."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Tiempo entre compras",
          """
Para cada venta calcula los días transcurridos desde la compra **anterior del mismo cliente** (orden por `ts` y
`id_venta`). Calcula:

1. El promedio de días entre compras (redondeado a 1 decimal).
2. Cuántas compras se hicieron el **mismo día** que la anterior.
3. Cuántas compras no tienen anterior.

Guarda `resultado_d1 = (promedio, mismo_dia, sin_anterior)`.
""",
          ["`F.datediff(\"ts\", F.lag(\"ts\").over(w))`.",
           "`avg` ignora los nulos de la primera compra de cada cliente.",
           "Sin anterior = valor nulo."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Media móvil de 7 días",
          """
Con las ventas de 2025, calcula el total neto diario (`round(sum(neto), 2)`) y su media móvil de **7 días de
calendario** (el día y los 6 anteriores) usando `rangeBetween`, redondeada a 2 decimales.

Guarda `resultado_d2 = (media_15_marzo, dia_max, media_max)`: la media del 15 de marzo, el día (texto
`yyyy-MM-dd`) con la media más alta (empate: el primero) y esa media.
""",
          ["`rangeBetween` necesita una columna numérica: `F.datediff(\"dia\", F.lit(\"2025-01-01\"))`.",
           "`Window.orderBy(dia_num).rangeBetween(-6, 0)`.",
           "`str(fila[\"dia\"])` convierte la fecha en texto."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · La trampa de last (sin comprobación automática)

1. Con `notas`, calcula `F.last("alumno").over(Window.partitionBy("grupo").orderBy("nota"))`. ¿Por qué no devuelve
   siempre al alumno con la nota más alta?
2. Corrígelo con el marco adecuado.
3. ¿Qué devuelve `F.sum("nota")` sobre la misma ventana para Tomás, Rita y Pablo? ¿Y con `rowsBetween` en lugar del
   marco por defecto?
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "La última compra de cada cliente",
          """
Quédate con la **última** compra de cada cliente (orden por `ts` descendente y, en empate, `id_venta`
descendente). Calcula:

1. Cuántos clientes hicieron su última compra por la `app`.
2. Cuántas de esas últimas compras ocurrieron en 2025.
3. La fecha (texto `yyyy-MM-dd`) de la última compra **más antigua** entre todos los clientes.

Guarda `resultado_s1 = (en_app, en_2025, fecha_mas_antigua)`.
""",
          ["`row_number` sobre `Window.partitionBy(\"id_cliente\").orderBy(F.desc(\"ts\"), F.desc(\"id_venta\"))`.",
           "Filtra `rn == 1`: queda una fila por cliente.",
           "`str(df.agg(F.min(\"ts\")).first()[0].date())`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Rachas de meses consecutivos",
          """
Calcula, para cada cliente, la racha más larga de **meses consecutivos** con al menos una compra (técnica *gaps and
islands*). Después:

1. Cuántos clientes tienen una racha de 24 meses (todos los meses del periodo).
2. El promedio de la racha máxima (redondeado a 2 decimales).
3. La racha máxima más corta.

Guarda `resultado_s2 = (con_24, promedio, minima)`.
""",
          ["Una fila por cliente y mes: `(year(ts) * 12 + month(ts))` con `distinct()`.",
           "`isla = n_mes - row_number()`: es constante dentro de una racha.",
           "Agrupa por `(id_cliente, isla)`, cuenta, y luego toma el máximo por cliente."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B10_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
