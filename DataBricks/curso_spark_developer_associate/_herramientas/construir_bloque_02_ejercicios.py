"""
Construye el notebook de ejercicios del Bloque 2 (Arquitectura de Apache Spark): niveles medio,
difícil y súper difícil, con pistas progresivas y comprobación automática, SIN soluciones.

Las respuestas esperadas se guardan como huella SHA-256 para no revelar la solución.
Las comprobaciones evitan depender del texto del plan físico, porque en Databricks serverless
(Photon) los nombres de los operadores cambian; se comprueban conceptos y resultados de datos.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_02_arquitectura_spark" / "B02_ejercicios.ipynb"


def h(valor) -> str:
    """Debe coincidir exactamente con _huella() del notebook."""
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h({"select": "N", "filter": "N", "groupBy_agg": "W", "union": "N", "orderBy": "W",
             "distinct": "W", "withColumn": "N", "repartition": "W", "coalesce": "N", "join_sortmerge": "W"}),
    "m2": h((40, 16, 3)),
    "m3": h({"construye_dag": "D", "ejecuta_tareas": "E", "asigna_recursos": "CM", "guarda_cache": "E",
             "crea_sparksession": "D", "lanza_executors": "CM", "divide_en_stages": "D",
             "escribe_shuffle": "E"}),
    "d1": h((2, 3, "tarjeta_debito")),
    "d2": h((3, 3933, 1.57)),
    "s1": h([("Tecnología", 1789551), ("Hogar", 307995), ("Deportes", 304446), ("Libros", 221642),
             ("Ropa", 199512)]),
    "s2": h((5.5, 5.0)),
}

nb = Notebook()
nb.md("""
# Bloque 2 · Cuaderno de ejercicios: Arquitectura de Apache Spark

Este cuaderno es **solo para practicar**: trae ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y
🟣 **súper difícil**, con **pistas**, pero **sin soluciones**.

## Cómo trabajar

1. Ejecuta la celda de configuración y la celda de utilidades.
2. Lee el enunciado y escribe tu código en la celda **✍️ Tu solución**.
3. Si te atascas, abre las pistas **una por una** (van de la más general a la más concreta).
4. Ejecuta la celda **✅ Comprobación**: te dirá si tu resultado es correcto, sin revelar la respuesta.
5. Si no logras resolver un ejercicio, vuelve al notebook de teoría (`B02_teoria_arquitectura`) o a la
   guía en PDF (`B02_guia_teorica.pdf`).

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado (nombres de variables,
> orden y tipo de dato). Igual que en el examen, los detalles importan.

> ℹ️ En Databricks serverless el plan físico usa operadores de **Photon** (por ejemplo
> `PhotonShuffleExchangeSink`) en lugar de `Exchange`. Por eso las comprobaciones no dependen del texto
> exacto del plan: dependen de que entiendas qué operaciones provocan un shuffle.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib
import io
from contextlib import redirect_stdout
from pyspark.sql import functions as F


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")


def plan_fisico(df):
    """Devuelve el plan físico como texto (útil para buscar shuffles)."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        df.explain()
    return buffer.getvalue()


# Datos que usaremos
ventas = (spark.read.option("header", True).option("inferSchema", True)
          .csv(f"{RUTA_DATOS}/csv/ventas.csv"))
productos = spark.read.json(f"{RUTA_DATOS}/json/productos.json")
print("ventas:", ventas.columns)
print("productos:", productos.columns)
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


# ─────────────────────────────── MEDIO ───────────────────────────────
nb.md("# 🟡 Nivel medio")
ejercicio("m1", "🟡", "¿Narrow o wide?",
          """
Clasifica cada operación como **narrow** (`"N"`, sin shuffle) o **wide** (`"W"`, con shuffle).
Completa el diccionario con **exactamente** estas claves y en este orden:

```python
resultado_m1 = {"select": "?", "filter": "?", "groupBy_agg": "?", "union": "?", "orderBy": "?",
                "distinct": "?", "withColumn": "?", "repartition": "?", "coalesce": "?",
                "join_sortmerge": "?"}
```

`join_sortmerge` es un join entre dos tablas grandes, donde Spark **no** puede usar broadcast.

Antes de comprobar, **demuéstralo** con al menos tres operaciones: imprime `plan_fisico(df)` y busca
los operadores de intercambio (`Exchange` en Spark clásico; `ShuffleExchange` en Photon).
""",
          ["Pregúntate: para calcular una fila del resultado, ¿necesito datos que están en **otras** particiones?",
           "Ordenar globalmente, eliminar duplicados y agrupar exigen juntar filas iguales: eso mueve datos.",
           "`coalesce` solo **une** particiones vecinas sin redistribuir; `repartition` siempre redistribuye. "
           "`union` solo pone una lista de particiones detrás de la otra."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Tareas, slots y rondas",
          """
Un cluster tiene **4 executors** con **4 cores** cada uno.

1. Reparticiona `ventas` en **40** particiones y calcula **con Spark** cuántas particiones tienen datos
   (usa `F.spark_partition_id()`). Ese es el número de **tareas** del stage que procesa esos datos.
2. Calcula cuántos **slots** (tareas simultáneas) tiene el cluster.
3. Calcula cuántas **rondas** (*waves*) de tareas se necesitan.

Guarda una tupla de enteros: `resultado_m2 = (tareas, slots, rondas)`.
""",
          ["`df.rdd.getNumPartitions()` no funciona en Spark Connect ni en serverless: usa "
           "`select(F.spark_partition_id())` y cuenta los valores distintos.",
           "Slots = executors × cores por executor.",
           "Rondas = tareas ÷ slots, **redondeando hacia arriba** (`math.ceil`)."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "¿Quién hace qué?",
          """
Indica qué componente realiza cada responsabilidad: `"D"` (driver), `"E"` (executor) o `"CM"`
(cluster manager). Usa **exactamente** estas claves y este orden:

```python
resultado_m3 = {"construye_dag": "?", "ejecuta_tareas": "?", "asigna_recursos": "?",
                "guarda_cache": "?", "crea_sparksession": "?", "lanza_executors": "?",
                "divide_en_stages": "?", "escribe_shuffle": "?"}
```
""",
          ["El driver **planifica**; los executors **trabajan**; el cluster manager **reparte máquinas**.",
           "La caché y los archivos de shuffle son datos: ¿en qué procesos viven los datos?",
           "El cluster manager no sabe nada de tu código: solo arranca procesos y asigna CPU y memoria."],
          "resultado_m3", ESPERADO["m3"])

# ─────────────────────────────── DIFÍCIL ───────────────────────────────
nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Predice los stages",
          """
Observa esta consulta **sin ejecutarla todavía**:

```python
consulta = (ventas
            .filter(F.col("cantidad") > 2)
            .withColumn("canal_mayus", F.upper("canal"))
            .groupBy("metodo_pago")
            .agg(F.sum("cantidad").alias("unidades"))
            .orderBy(F.desc("unidades")))
```

1. Predice cuántos **shuffles** provoca y cuántos **stages** tendrá su job principal.
2. Verifica tu predicción con `plan_fisico(consulta)`.
3. Ejecuta una acción y obtén el `metodo_pago` con más unidades.

Guarda: `resultado_d1 = (shuffles, stages, metodo_pago_top)` con dos enteros y un texto.
""",
          ["Recorre la consulta y marca cada operación como narrow o wide.",
           "`filter` y `withColumn` se ejecutan juntas en el primer stage (pipelining). Cada operación wide abre "
           "un stage nuevo: stages = shuffles + 1.",
           "`orderBy` es wide porque necesita un **muestreo de rangos** y redistribuir los datos. Para el texto, "
           "`consulta.first()[\"metodo_pago\"]`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Simula un shuffle a mano",
          """
Cuando Spark agrupa por una clave, decide la partición de destino de cada fila con
`hash(clave) mod número_de_particiones`. Puedes **simularlo** sin shuffle real con la función
`F.pmod(F.hash("id_cliente"), 8)`.

1. Calcula, para cada una de las 8 particiones simuladas, cuántas filas de `ventas` recibiría.
2. Encuentra la partición con **más** filas (si hay empate, la de número menor).
3. Calcula la razón entre esa partición y el **promedio** de filas por partición, redondeada a 2 decimales.

Guarda: `resultado_d2 = (particion, filas, razon)` con dos enteros y un float.

Después responde en Markdown: ¿qué tarea tardaría más en la Spark UI y por qué?
""",
          ["Agrega una columna con `F.pmod(F.hash(\"id_cliente\"), 8)` y agrupa por ella.",
           "Ordena por conteo descendente y número de partición ascendente; `first()` te da la mayor.",
           "Promedio = total de filas ÷ 8. Usa `round()` de **Python** sobre números ya traídos al driver."],
          "resultado_d2", ESPERADO["d2"])
nb.md("✍️ **Tu respuesta (D2):** ")

nb.md("""
---
## 🔴 Ejercicio D3 · Explora la Spark UI o el Query profile (sin comprobación automática)

Ejecuta esta consulta y abre la herramienta de monitoreo de tu entorno (Spark UI en Spark local o en
un cluster clásico; **Query profile** en serverless, desde el enlace que aparece bajo la celda):

```python
(ventas.join(productos.select("id_producto", "categoria"), "id_producto")
       .groupBy("categoria").count()
       .orderBy("categoria")
       .show())
```

Responde en Markdown:

1. ¿Cuántos jobs aparecieron? ¿Alguno no fue causado por `show()`? (Pista: `inferSchema`.)
2. ¿Qué estrategia de join se usó? ¿Hubo un intercambio de tipo broadcast?
3. ¿Cuántos bytes o filas se escribieron en el shuffle de la agregación?
4. ¿Cuántas tareas tuvo el stage posterior al shuffle? ¿Coincide con `spark.sql.shuffle.partitions`?
   Si no coincide, ¿qué mecanismo lo cambió?
""")
nb.md("""<details><summary>💡 Pista 1</summary>

En la Spark UI, la pestaña **SQL / DataFrame** muestra el grafo de la consulta con métricas por
operador; la pestaña **Stages** muestra cuántas tareas tuvo cada stage.

</details>

<details><summary>💡 Pista 2</summary>

Con AQE activado, el número de particiones tras el shuffle se ajusta en tiempo de ejecución
(`AQEShuffleRead` / *coalesced*).

</details>
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

# ─────────────────────────────── SÚPER DIFÍCIL ───────────────────────────────
nb.md("# 🟣 Nivel súper difícil")
nb.md("""
---
## 🟣 Ejercicio S1 · Optimiza la consulta del practicante

Un practicante escribió esta consulta para calcular las ventas del canal web por categoría:

```python
mala = (ventas
        .repartition(50)
        .orderBy("fecha_hora")
        .join(productos, "id_producto")
        .withColumn("total", F.col("cantidad") * ventas["precio_unitario"] * (1 - F.col("descuento")))
        .distinct()
        .filter(F.col("canal") == "web")
        .groupBy("categoria")
        .agg(F.sum("total").alias("total"))
        .orderBy(F.desc("total")))
```

1. Identifica **todas** las operaciones wide innecesarias y explica en Markdown por qué sobran.
2. Escribe una versión optimizada que devuelva **el mismo resultado** con el menor número de
   shuffles posible (usa solo las columnas que necesitas de `productos`).
3. Compara los planes de ambas versiones.

Guarda: `resultado_s1` como lista de tuplas `(categoria, total_redondeado)`, ordenada de mayor a menor,
donde `total_redondeado` es el total redondeado al **entero más cercano** (`int(round(x))`).
""")
nb.md("""<details><summary>💡 Pista 1</summary>

Ni `repartition(50)` ni el `orderBy("fecha_hora")` intermedio cambian el resultado final: el orden se
pierde al agrupar.

</details>

<details><summary>💡 Pista 2</summary>

`distinct()` no elimina filas aquí porque `id_venta` es único. Además, `filter` debería ir lo antes
posible (aunque Catalyst suele empujarlo solo).

</details>

<details><summary>💡 Pista 3</summary>

Al unir con `productos` completo aparecen **dos** columnas `precio_unitario`; la consulta usa la de
`ventas`. Selecciona `id_producto` y `categoria` de productos para evitar ambigüedades. Una tabla de 60
filas se puede enviar por broadcast: sin shuffle para el join.

</details>
""")
nb.code("# ✍️ Tu solución\n\n")
nb.code(f'# ✅ Comprobación\ncomprobar("S1", resultado_s1, "{ESPERADO["s1"]}")')
nb.md("✍️ **Tus respuestas (S1):** ")

ejercicio("s2", "🟣", "Simula el planificador de tareas con sesgo",
          """
Vamos a estimar cuánto tardaría un stage de **16 tareas** en un cluster con **4 slots**.

* La tarea `i` (de 0 a 15) procesa las filas cuyo `F.pmod(F.hash("id_cliente"), 16)` es `i`.
* Cada fila cuesta **1 milisegundo**.
* El planificador asigna las tareas **en orden** (0, 1, 2, …) al slot que quede libre **primero**
  (si varios están libres a la vez, al de número menor).

Calcula:

1. El tiempo total del stage en segundos (*makespan*): el momento en que termina el último slot.
2. El tiempo **ideal** en segundos si el trabajo se repartiera perfectamente: total de filas ÷ 4 slots.

Guarda: `resultado_s2 = (makespan, ideal)`, ambos redondeados a 1 decimal con `round()`.

Después explica en Markdown qué tarea causa la diferencia y qué haría AQE (*skew join* o
*coalesce partitions*) o una técnica como **salting** en un caso real.
""",
          ["Solo necesitas traer al driver 16 números (filas por tarea): es seguro usar `collect()`.",
           "Mantén una lista `slots = [0.0] * 4` con el momento en que cada slot queda libre. Para cada tarea, "
           "elige el índice del mínimo (`min(range(4), key=lambda k: (slots[k], k))`) y súmale su duración.",
           "Duración de una tarea en segundos = filas ÷ 1000. El makespan es `max(slots)`."],
          "resultado_s2", ESPERADO["s2"])
nb.md("✍️ **Tu respuesta (S2):** ")

nb.md("""
---
## 🏁 ¿Terminaste?

* Si todas las comprobaciones dieron ✅, estás listo para la **evaluación** del bloque (`B02_evaluacion.pdf`).
* Si algún ejercicio no salió, revisa la sección correspondiente del notebook de teoría y vuelve a intentarlo.
* Comparte tus respuestas de D2, D3, S1 y S2 con tu instructor para recibir retroalimentación.
""")

nb.guardar(DESTINO)
