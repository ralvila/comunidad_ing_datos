"""
Construye el notebook de ejercicios del Bloque 1: niveles medio, difícil y súper difícil,
con pistas progresivas y celdas de comprobación automática, SIN soluciones.

Las comprobaciones comparan un hash (SHA-256) de la respuesta del estudiante con el hash de la
respuesta esperada, para no revelar la solución dentro del notebook.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_01_fundamentos_big_data_spark" / "B01_ejercicios.ipynb"


def h(valor) -> str:
    """Debe coincidir exactamente con _huella() del notebook."""
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


# Respuestas esperadas (solo viven en este script, no en el notebook)
ESPERADO = {
    "m1": h([("tienda", 6686), ("web", 6682), ("app", 6632)]),
    "m2": h((7, 3)),
    "m3": h({"select": "T", "count": "A", "filter": "T", "show": "A", "groupBy": "T",
             "collect": "A", "withColumn": "T", "take": "A", "orderBy": "T", "toPandas": "A"}),
    "d1": h(([("datos", 10), ("cluster", 3), ("databricks", 3), ("permite", 3), ("sobre", 3)], 153)),
    "d2": h([("México", 11), ("Colombia", 8), ("Argentina", 7), ("Chile", 7), ("España", 4), ("Perú", 3)]),
    "s1": h((7, 6.1)),
    "s2": h(([("Perú", "2025-08"), ("Perú", "2025-07"), ("Argentina", "2025-06")], 144)),
}

nb = Notebook()
nb.md("""
# Bloque 1 · Cuaderno de ejercicios

Este cuaderno es **solo para practicar**: trae ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y
🟣 **súper difícil**, con **pistas**, pero **sin soluciones**.

## Cómo trabajar

1. Ejecuta la celda de configuración y la celda de utilidades.
2. Lee el enunciado y escribe tu código en la celda **✍️ Tu solución**.
3. Si te atascas, abre las pistas **una por una** (están ordenadas de la más general a la más concreta).
4. Ejecuta la celda **✅ Comprobación**: te dirá si tu resultado es correcto, sin revelar la respuesta.
5. Si no logras resolver un ejercicio, vuelve al notebook de teoría (`B01_teoria_fundamentos`):
   los ejercicios resueltos de allí usan las mismas técnicas.

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado (nombres de variables,
> orden y tipo de dato). Léelo con atención: igual que en el examen, los detalles importan.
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


# Datos que usaremos
ventas = (spark.read.option("header", True).option("inferSchema", True)
          .csv(f"{RUTA_DATOS}/csv/ventas.csv"))
clientes = (spark.read.option("header", True).option("inferSchema", True)
            .csv(f"{RUTA_DATOS}/csv/clientes.csv"))
print("ventas:", ventas.columns)
print("clientes:", clientes.columns)
''')


def ejercicio(codigo_id, nivel, titulo, enunciado, pistas, variable_check, esperado,
              nota_check=None):
    nb.md(f"""
---
## {nivel} Ejercicio {codigo_id.upper()} · {titulo}

{enunciado.strip()}
""")
    texto_pistas = "\n".join(
        f"<details><summary>💡 Pista {i}</summary>\n\n{p.strip()}\n\n</details>\n"
        for i, p in enumerate(pistas, 1))
    nb.md(texto_pistas)
    nb.code("# ✍️ Tu solución\n\n")
    check = f'# ✅ Comprobación\ncomprobar("{codigo_id.upper()}", {variable_check}, "{esperado}")'
    if nota_check:
        check = f"# {nota_check}\n" + check
    nb.code(check)


# ─────────────────────────────── MEDIO ───────────────────────────────
nb.md("# 🟡 Nivel medio")
ejercicio("m1", "🟡", "Ventas por canal",
          """
Calcula cuántas ventas hubo por cada `canal` y ordénalas de **mayor a menor**.

Guarda el resultado en la variable `resultado_m1` como una **lista de tuplas de Python**
`(canal, cantidad)`, por ejemplo `[("web", 100), ("app", 90), ...]`.
""",
          ["Necesitas agrupar por una columna y contar filas. ¿Qué método de DataFrame agrupa?",
           "`groupBy(...).count()` crea una columna llamada `count`. Para ordenar de mayor a menor usa `F.desc`.",
           "Para pasar de DataFrame a lista de Python necesitas una **acción** que traiga las filas al driver "
           "(el resultado es pequeño, así que es seguro). Cada `Row` se puede convertir en tupla con `tuple(row)`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Particiones y rondas",
          """
1. Crea un DataFrame con `spark.range(1000)` y reparticiónalo en **7** particiones.
2. Calcula, **con Spark**, cuántas particiones distintas tienen datos (usa `F.spark_partition_id()`).
3. Si el cluster tuviera **3 cores** en total, ¿cuántas rondas (*waves*) de tareas se necesitarían?

Guarda el resultado como una tupla de enteros: `resultado_m2 = (numero_de_particiones, rondas)`.
""",
          ["`repartition(n)` define el número de particiones. Agrega una columna con el id de partición.",
           "Cuenta los valores **distintos** de esa columna: `select(...).distinct().count()`.",
           "Rondas = particiones ÷ cores, **redondeando hacia arriba**. En Python: `math.ceil(a / b)`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "¿Transformación o acción?",
          """
Clasifica cada operación como transformación (`"T"`) o acción (`"A"`). Completa el diccionario
`resultado_m3` con **exactamente** estas claves y en este orden:

```python
resultado_m3 = {"select": "?", "count": "?", "filter": "?", "show": "?", "groupBy": "?",
                "collect": "?", "withColumn": "?", "take": "?", "orderBy": "?", "toPandas": "?"}
```

Antes de comprobar, **demuéstralo con código**: mide con `time.time()` cuánto tarda una
transformación y cuánto una acción sobre `ventas`.
""",
          ["Pregúntate: ¿la operación devuelve un **DataFrame** (transformación) o un **valor de Python / "
           "imprime algo** (acción)?",
           "`groupBy` devuelve un objeto `GroupedData`; aún no se ha calculado nada.",
           "`toPandas()` devuelve un DataFrame de **pandas** (no de Spark): para construirlo hay que traer los datos."],
          "resultado_m3", ESPERADO["m3"])

# ─────────────────────────────── DIFÍCIL ───────────────────────────────
nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Word count avanzado",
          """
Con el archivo `f"{RUTA_DATOS}/texto/spark_frases.txt"`:

1. Obtén las **5 palabras más frecuentes** que tengan **5 letras o más**, **excluyendo** la palabra `spark`.
   Normaliza a minúsculas y separa por cualquier carácter que no sea una letra (incluye letras con tilde y la ñ).
   En caso de empate, ordena alfabéticamente.
2. Calcula cuántas **palabras distintas** (de cualquier longitud, sin cadenas vacías) tiene el texto.

Guarda: `resultado_d1 = (lista_top5, total_distintas)`, donde `lista_top5` es una lista de tuplas
`(palabra, conteo)`.
""",
          ["Lee con `spark.read.text`. La columna se llama `value`.",
           "`F.split(F.lower(...), r\"[^a-záéíóúñü]+\")` devuelve un array; `F.explode` lo convierte en filas.",
           "Para el top 5 ordena por dos criterios: conteo descendente y palabra ascendente. "
           "Para las distintas, filtra las cadenas vacías (`F.length(...) > 0`) y usa `distinct().count()`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Calidad de datos de clientes",
          """
El área de calidad necesita saber cuántos clientes tienen **email nulo o edad nula** en cada país.

Guarda en `resultado_d2` una lista de tuplas `(pais, cantidad)` ordenada por cantidad **descendente**
y, en caso de empate, por país **ascendente**. Incluye solo países con al menos un cliente con problemas.
""",
          ["Un valor nulo no se compara con `== None`. Busca el método de columna que pregunta si es nulo.",
           "Para combinar condiciones en PySpark se usa `|` (o) y `&` (y), con cada condición entre paréntesis.",
           "Filtra, agrupa por `pais`, cuenta y ordena con `orderBy(F.desc(\"count\"), \"pais\")`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Detective de planes (sin comprobación automática)

Lee los productos (`f"{RUTA_DATOS}/json/productos.json"`), únelos con `ventas` por `id_producto` y
calcula el total vendido por `categoria` (`cantidad * precio_unitario * (1 - descuento)`, usando el
precio de la tabla de ventas). Ejecuta `explain()` sobre el resultado **antes** de cualquier acción.

Responde en una celda de Markdown:

1. ¿Qué tipo de join eligió Spark (`BroadcastHashJoin` o `SortMergeJoin`)? ¿Por qué crees que lo eligió?
2. ¿Cuántos nodos `Exchange` aparecen y qué operación causa cada uno?
3. ¿Qué columnas lee realmente Spark del CSV de ventas (busca `ReadSchema`)? ¿Cómo se llama esa optimización?
4. Repite el `explain()` después de `spark.conf.set("spark.sql.autoBroadcastJoinThreshold", -1)`.
   ¿Qué cambió? (Al terminar, vuelve a dejar el valor por defecto con `spark.conf.unset(...)`.)

> En serverless la configuración `autoBroadcastJoinThreshold` puede no estar permitida; si da error,
> responde la pregunta 4 con lo aprendido en la teoría.
""")
nb.md("""<details><summary>💡 Pista 1</summary>

`spark.read.json(...)` lee JSON Lines sin opciones adicionales. Ambas tablas tienen una columna
`precio_unitario`: selecciona solo las columnas que necesitas de productos para evitar ambigüedad.

</details>

<details><summary>💡 Pista 2</summary>

Lee el plan **de abajo hacia arriba**. `BroadcastExchange` copia una tabla pequeña a todos los
executors; `Exchange hashpartitioning(...)` es un shuffle por clave.

</details>
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

# ─────────────────────────────── SÚPER DIFÍCIL ───────────────────────────────
nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Cazando el sesgo (data skew)",
          """
Sospechamos que un cliente concentra una parte desproporcionada de las ventas, lo que podría causar
*data skew* al agrupar o unir por `id_cliente`.

1. Encuentra el `id_cliente` con **más ventas** (filas).
2. Calcula qué **porcentaje** del total de ventas representa, redondeado a **1 decimal**.
3. (Sin comprobación) Calcula la razón entre las ventas de ese cliente y el **promedio** de ventas por
   cliente. ¿Cuántas veces más grande sería su partición si se agrupara por `id_cliente`?
4. (Sin comprobación) Explica en Markdown por qué ese cliente haría que **una tarea** tardara más que
   las demás, y qué parte de la Spark UI usarías para detectarlo (lo verás a fondo en los Bloques 15 y 16).

Guarda: `resultado_s1 = (id_cliente, porcentaje)` con `id_cliente` entero y `porcentaje` float.
""",
          ["Agrupa por `id_cliente`, cuenta y ordena descendente. `first()` devuelve la primera fila.",
           "El total de ventas lo da `ventas.count()`. Porcentaje = 100 × ventas_cliente / total.",
           "Usa `round(valor, 1)` de **Python** sobre el número ya traído al driver "
           "(ojo: si importaste `from pyspark.sql.functions import *`, `round` sería el de Spark)."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Top país-mes sin salir del cluster",
          """
Calcula el total vendido (`cantidad * precio_unitario * (1 - descuento)`) por **país del cliente** y
**mes** (`"yyyy-MM"`, a partir de `fecha_hora`). Reglas:

* Todo el cálculo debe hacerse con Spark (prohibido `toPandas()` sobre datos sin agregar).
* Solo puedes traer al driver el resultado final.
* Verifica que la **suma de todos los grupos** coincide (±0,05) con el total general calculado de otra forma.

Guarda: `resultado_s2 = (top3, numero_de_grupos)`, donde `top3` es una lista de tuplas `(pais, mes)` de
los 3 grupos con mayor total, en orden descendente, y `numero_de_grupos` es cuántas combinaciones
país-mes existen.
""",
          ["Necesitas un `join` entre `ventas` y `clientes` por `id_cliente` para obtener el país.",
           "`F.date_format(\"fecha_hora\", \"yyyy-MM\")` extrae el mes como texto.",
           "Agrupa por dos columnas, suma, ordena descendente y usa `limit(3)`. Para el número de grupos, "
           "`count()` sobre el DataFrame agrupado. Para la verificación, compara `F.sum` de los grupos con "
           "`F.sum` de la columna total antes de agrupar."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

* Si todas las comprobaciones dieron ✅, estás listo para la **evaluación** del bloque (`B01_evaluacion.pdf`).
* Si algún ejercicio no salió, revisa la sección correspondiente del notebook de teoría y vuelve a intentarlo.
* Comparte tus respuestas del D3 y del S1 con tu instructor para recibir retroalimentación.
""")

nb.guardar(DESTINO)
