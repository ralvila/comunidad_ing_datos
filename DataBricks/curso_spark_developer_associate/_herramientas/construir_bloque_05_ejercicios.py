"""
Construye el notebook de ejercicios del Bloque 5 (transformaciones básicas): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_05_transformaciones_basicas" / "B05_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h(["id_venta", "fecha_hora", "id_cliente", "id_producto", "id_tienda", "canal_venta", "cantidad",
             "precio_unitario", "metodo_pago", "neto"]),
    "m2": h((3841, 100, 4292)),
    "m3": h((460, 499, 481, 22)),
    "d1": h((34, 3)),
    "d2": h(([57, 62, 67, 80, 109], [497, 496, 475], [12, 44])),
    "s1": h((458, 45.67)),
    "s2": h((64.43, 192.47, 2389, 11.95)),
}

nb = Notebook()
nb.md("""
# Bloque 5 · Cuaderno de ejercicios: Transformaciones básicas

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B05_teoria_transformaciones_basicas`.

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
print("Listo: ventas y clientes cargados.")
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
ejercicio("m1", "🟡", "Predice las columnas",
          """
Aplica a `ventas`, **en este orden**:

1. Renombra `canal` a `canal_venta`.
2. Renombra `canal` a `x` (sí, otra vez `canal`).
3. Elimina las columnas `no_existe` y `descuento`.
4. Reemplaza `cantidad` por su versión convertida a `long`.
5. Agrega la columna `neto` con el valor constante `0`.

**Antes de ejecutar**, escribe en un comentario qué columnas esperas. Luego guarda
`resultado_m1 = df_final.columns`.
""",
          ["¿Qué hace `withColumnRenamed` si la columna ya no existe? ¿Y `drop`?",
           "`withColumn` con un nombre existente reemplaza la columna en su misma posición.",
           "Una columna nueva se agrega al final. Usa `F.lit(0)`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Tres filtros",
          """
Calcula tres conteos:

* `a`: ventas con `descuento > 0` **y** canal `"tienda"`.
* `b`: clientes con `edad` nula **o** mayor que 70.
* `c`: ventas cuyo `metodo_pago` **no** es `"efectivo"` ni `"transferencia"` y cuyo `precio_unitario` está entre
  100 y 500 (ambos incluidos).

Guarda `resultado_m2 = (a, b, c)`.
""",
          ["Combina condiciones con `&` y `|`, cada una entre paréntesis.",
           "Para la `b`, recuerda que `edad > 70` es `null` cuando la edad es nula: necesitas `isNull()` explícito.",
           "Para la `c`, usa `~F.col(\"metodo_pago\").isin(...)` y `between`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "dropna y fillna",
          """
Con `clientes`, calcula:

1. Filas que quedan con `dropna()`.
2. Filas que quedan con `dropna(thresh=8)`.
3. Filas que quedan con `dropna(subset=["edad"])`.
4. Cuántos `email` nulos quedan después de `fillna(0)`.

Guarda `resultado_m3 = (n1, n2, n3, n4)`. Antes de ejecutar, intenta predecir cada número.
""",
          ["`thresh=8` conserva las filas con al menos 8 valores **no nulos** (de 9 columnas).",
           "¿Hay algún cliente con email **y** edad nulos a la vez?",
           "`fillna(0)` solo afecta a columnas numéricas."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Datos sucios con try_cast",
          """
Crea este DataFrame:

```python
sucio = spark.createDataFrame([(x,) for x in ["10", "20", "x", "3.5", "-4", None, "abc", "8"]], "valor STRING")
```

1. Convierte `valor` a entero **sin que falle** (en modo ANSI un `cast` normal lanzaría error).
2. Suma los valores que se pudieron convertir.
3. Cuenta cuántos valores **no nulos** en el origen no se pudieron convertir.

Guarda `resultado_d1 = (suma, invalidos)`.
""",
          ["`F.expr(\"try_cast(valor AS INT)\")` devuelve `null` cuando la conversión no es posible.",
           "`\"3.5\"` no es un entero válido: `try_cast` también lo convierte en `null`.",
           "Inválidos = filas con `valor` no nulo **y** resultado nulo."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Ordenar con nulos y empates",
          """
Con `clientes`:

1. `top5`: los `id_cliente` de los 5 clientes de **mayor edad**; en caso de empate, el `id_cliente` menor primero.
2. `jovenes`: los `id_cliente` de los 3 clientes de **menor edad**, con los nulos al final; en caso de empate,
   el `id_cliente` **mayor** primero.
3. `por_defecto`: los `id_cliente` de las 2 primeras filas de `orderBy("edad", "id_cliente")`.

Guarda `resultado_d2 = (top5, jovenes, por_defecto)` con tres listas de enteros.
""",
          ["`F.desc(\"edad\")` y luego `\"id_cliente\"` como segundo criterio.",
           "`F.col(\"edad\").asc_nulls_last()` y `F.desc(\"id_cliente\")`.",
           "En orden ascendente, ¿dónde quedan los nulos por defecto?"],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · ¿Qué fila conserva dropDuplicates? (sin comprobación automática)

1. Ejecuta `clientes.dropDuplicates(["pais"]).select("pais", "id_cliente").orderBy("pais").show()` varias veces,
   también después de `clientes.repartition(7)`. ¿Siempre aparecen los mismos `id_cliente`?
2. ¿Qué harías para conservar, por cada país, el cliente con el `id_cliente` **menor** de forma garantizada?
   (Pista: `groupBy` + `min`, o una función de ventana del Bloque 10.)

Responde en Markdown.
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Pipeline de limpieza",
          """
Construye `clientes_limpios` aplicando a `clientes`, en este orden:

1. `email` nulo → `"sin_email"`.
2. `edad` nula → la **mediana** de la edad, calculada con `approxQuantile(..., [0.5], 0.0)` y convertida a `int`.
3. Elimina los clientes con `edad > 75`.
4. Elimina duplicados por `nombre`, `apellido`, `pais` y `edad`.

Guarda `resultado_s1 = (filas, edad_promedio)` con `edad_promedio` redondeada a 2 decimales con `round()` de Python.
""",
          ["`approxQuantile` devuelve una lista: toma `[0]` y conviértelo a `int` (si fuera float, `fillna` no rellenaría "
           "una columna entera).",
           "`fillna({\"email\": \"sin_email\", \"edad\": mediana})` en un solo paso.",
           "Para el promedio: `df.agg(F.avg(\"edad\")).first()[0]`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Detectar valores atípicos (IQR)",
          """
Usa el método del **rango intercuartílico** sobre `precio_unitario` de `ventas`:

1. Calcula Q1 y Q3 **exactos** con `approxQuantile` (error 0.0).
2. IQR = Q3 - Q1. Un valor es atípico alto si es mayor que `Q3 + 1.5 * IQR`.
3. Cuenta las ventas atípicas y su porcentaje sobre el total (redondeado a 2 decimales).

Guarda `resultado_s2 = (q1, q3, atipicos, porcentaje)`.

Después explica en Markdown por qué hay tantos "atípicos" en estos datos (pista: mira las categorías de productos).
""",
          ["`ventas.approxQuantile(\"precio_unitario\", [0.25, 0.75], 0.0)` devuelve `[q1, q3]`.",
           "El límite es un número de Python: úsalo dentro de `filter(F.col(...) > limite)`.",
           "Porcentaje = `round(100 * atipicos / ventas.count(), 2)`."],
          "resultado_s2", ESPERADO["s2"])
nb.md("✍️ **Tu explicación (S2):** ")

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B05_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
