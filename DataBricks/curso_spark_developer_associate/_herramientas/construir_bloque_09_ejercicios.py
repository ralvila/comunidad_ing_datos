"""
Construye el notebook de ejercicios del Bloque 9 (funciones de Spark SQL): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_09_funciones_sql" / "B09_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((["COL-0001", "CHI-0002", "CHI-0003"], 6)),
    "m2": h((5668, 637, 854)),
    "m3": h((7, 6, 3)),
    "d1": h((30, 29)),
    "d2": h((22, 64, 546)),
    "s1": h((321, 2258, '{"id_venta":1,"canal":"tienda","cantidad":1}')),
    "s2": h((249, 7, 887)),
}

nb = Notebook()
nb.md("""
# Bloque 9 · Cuaderno de ejercicios: Funciones de Spark SQL

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B09_teoria_funciones_sql`.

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
ventas = ventas.withColumn("ts", F.to_timestamp("fecha_hora"))
print("Listo: ventas (con la columna ts), clientes, tiendas y productos cargados.")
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
ejercicio("m1", "🟡", "Códigos de cliente",
          """
Crea la columna `codigo` con las 3 primeras letras del `pais` en mayúsculas, un guion y el `id_cliente` con
ceros a la izquierda hasta 4 dígitos (por ejemplo `COL-0001`).

Guarda `resultado_m1 = (primeros3, prefijos)`: la lista de `codigo` de los clientes 1, 2 y 3 (en ese orden) y el
número de prefijos distintos.
""",
          ["`F.substring(\"pais\", 1, 3)`: la posición empieza en 1.",
           "`F.lpad(F.col(\"id_cliente\").cast(\"string\"), 4, \"0\")`.",
           "Une las piezas con `F.concat` o `F.concat_ws(\"-\", ...)`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Calendario de ventas",
          """
Usa la columna `ts` (timestamp de la venta) para calcular:

1. Ventas hechas en **fin de semana** (sábado o domingo).
2. Ventas hechas el **último día del mes**.
3. Ventas de **diciembre de 2025**.

Guarda `resultado_m2 = (fin_de_semana, ultimo_dia, dic_2025)`.
""",
          ["`F.dayofweek`: 1 = domingo y 7 = sábado.",
           "Compara `F.to_date(\"ts\")` con `F.last_day(\"ts\")`.",
           "`F.year` y `F.month`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "round frente a bround",
          """
```python
valores = spark.createDataFrame([(v,) for v in ["0.5", "1.5", "2.5", "3.5", "-0.5", "-1.5"]], "x STRING") \\
               .select(F.col("x").cast("decimal(3,1)").alias("x"))
```

Redondea `x` a 0 decimales con `round` y con `bround`. Guarda
`resultado_m3 = (suma_round, suma_bround, filas_distintas)` con las sumas como `int` y el número de filas donde
los dos redondeos no coinciden.
""",
          ["`round` usa HALF_UP (aleja del cero); `bround` usa HALF_EVEN (al par más cercano).",
           "Usamos DECIMAL para evitar la imprecisión de los DOUBLE.",
           "`int(df.agg(F.sum(...)).first()[0])`."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Expresiones regulares en nombres",
          """
Con `productos`:

1. Cuenta los productos cuyo `nombre` **termina** en la palabra `Pro`.
2. Cuenta las **primeras palabras** distintas de los nombres (por ejemplo `Portátil`, `Mouse`).

Guarda `resultado_d1 = (terminan_en_pro, primeras_palabras)`.
""",
          ["`F.col(\"nombre\").rlike(\" Pro$\")`: `$` es el final del texto.",
           "`F.regexp_extract(\"nombre\", r\"^(\\S+)\", 1)` extrae la primera palabra.",
           "`distinct().count()`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Funciones de orden superior",
          """
Con la columna `etiquetas` de `productos` y **sin usar `explode`**, calcula:

1. Productos que tienen **alguna** etiqueta que empieza por `e`.
2. Total de etiquetas en todo el catálogo **sin contar** `popular`.
3. Suma, en todo el catálogo, de la **longitud** (número de caracteres) de todas las etiquetas.

Guarda `resultado_d2 = (n1, n2, n3)`.
""",
          ["`F.exists(\"etiquetas\", lambda e: e.startswith(\"e\"))`.",
           "`F.size(F.filter(\"etiquetas\", lambda e: e != \"popular\"))` y luego suma.",
           "`F.aggregate(\"etiquetas\", F.lit(0), lambda acc, e: acc + F.length(e))`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Fechas y zonas horarias (sin comprobación automática)

1. Ejecuta `spark.conf.get("spark.sql.session.timeZone")`. ¿Qué zona usa tu sesión?
2. Convierte `timestamp'2025-03-30 01:30:00'` (UTC) a `Europe/Madrid` con `from_utc_timestamp`. ¿Qué pasa ese día
   con el horario de verano?
3. ¿Por qué `date_format(ts, 'yyyy-mm-dd')` da resultados raros? Corrígelo.
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Ida y vuelta a JSON",
          """
1. Toma las ventas con `id_venta <= 1000` y crea una columna `j` con el JSON de `struct(id_venta, canal, cantidad)`.
2. Vuelve a convertir `j` en struct con `from_json` (esquema DDL) y cuenta las ventas del canal `web`.
3. Suma `cantidad` extrayéndola de `j` con `get_json_object` (recuerda que devuelve texto).
4. Guarda el JSON de la venta con `id_venta = 1`.

Guarda `resultado_s1 = (ventas_web, suma_cantidad, json_venta_1)`.
""",
          ["`F.to_json(F.struct(\"id_venta\", \"canal\", \"cantidad\"))`.",
           "`F.from_json(\"j\", \"id_venta INT, canal STRING, cantidad INT\")`.",
           "`F.get_json_object(\"j\", \"$.cantidad\").cast(\"int\")`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Mapa de unidades por canal",
          """
Construye, por cliente, un **map** `canal → unidades` (suma de `cantidad`). Después calcula:

1. Clientes con **más** unidades en `web` que en `tienda` (si falta un canal, cuenta como 0).
2. El cliente con más unidades en `app` (empate: el `id_cliente` menor) y esas unidades.

Guarda `resultado_s2 = (mas_web_que_tienda, id_top_app, unidades_top_app)`.
""",
          ["Agrupa por `(id_cliente, canal)`, luego por cliente con `F.map_from_entries(F.collect_list(F.struct(\"canal\", \"u\")))`.",
           "`F.element_at(\"m\", \"web\")` devuelve null si la clave no existe: usa `coalesce`.",
           "`orderBy(F.desc(\"app\"), \"id_cliente\").first()`."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B09_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
