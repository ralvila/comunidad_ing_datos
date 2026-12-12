"""
Construye el notebook de ejercicios del Bloque 17 (Structured Streaming): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_salidas import CODIGO_SALIDA
from codigo_streaming import CODIGO_STREAMING
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_17_structured_streaming" / "B17_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((3, 2562, (("app", 848), ("tienda", 832), ("web", 882)))),
    "m2": h((True, True, False, False, True, True)),
    "m3": h((334, 181, 0, 515)),
    "d1": h((97, 217)),
    "d2": h((790, 24)),
    "s1": h((4, 3452, 2562)),
    "s2": h(((0, 882), (1, 790), (2, 890))),
}

nb = Notebook()
nb.md("""
# Bloque 17 · Cuaderno de ejercicios: Structured Streaming

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B17_teoria_structured_streaming`.

> 💡 Usa siempre `trigger(availableNow=True)`, un `checkpointLocation` **propio** para cada consulta (dentro de
> `RUTA_SALIDA`) y `q.awaitTermination()` antes de leer el resultado. Si te equivocas y quieres empezar de cero un
> ejercicio, vuelve a ejecutar tu celda completa: `nueva_carpeta()` vacía la carpeta de entrada, pero **borra también
> el checkpoint** con `shutil.rmtree(ruta, ignore_errors=True)`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('BLOQUE = "b17_ejercicios"\n' + CODIGO_SALIDA.strip())
nb.code(CODIGO_STREAMING)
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
ejercicio("m1", "🟡", "Tu primer flujo",
          """
1. Crea la carpeta `E1 = nueva_carpeta("m1")` y haz llegar los meses 1, 2 y 3.
2. Lee el flujo con el esquema `ESQUEMA_VENTAS` y `maxFilesPerTrigger = 1`.
3. Cuenta las ventas por `canal` en modo `complete`, en un sink `memory` llamado `m1`.

Guarda `resultado_m1 = (micro_lotes, filas_leidas, filas)`, donde `micro_lotes` es `len(q.recentProgress)`,
`filas_leidas` la suma de `numInputRows` y `filas` una tupla de `(canal, conteo)` ordenada por canal.
""",
          ["`spark.readStream.schema(...).option(\"maxFilesPerTrigger\", 1).json(E1)`.",
           "`.writeStream.format(\"memory\").queryName(\"m1\").outputMode(\"complete\")`.",
           "Lee el resultado con `spark.table(\"m1\")` después de `q.awaitTermination()`."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "¿Qué modo de salida es válido?",
          """
Con una carpeta `m2` que contenga el mes 1, prepara dos flujos: `sin = flujo.select("id_venta", "canal")` y
`con = flujo.groupBy("canal").count()`. Intenta iniciar, con sink `memory`, estas 6 combinaciones en este orden:

`(sin, append)`, `(sin, update)`, `(sin, complete)`, `(con, append)`, `(con, update)`, `(con, complete)`.

Guarda `resultado_m2` como tupla de 6 booleanos: `True` si la consulta se inició y terminó sin error.
""",
          ["Usa un `queryName` y un checkpoint distintos para cada intento.",
           "Envuelve `start()` y `awaitTermination()` en `try/except Exception`.",
           "`complete` exige agregación; `append` con agregación exige watermark."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Proceso incremental",
          """
Crea la carpeta `m3` y un flujo con las ventas pagadas en `efectivo`, escrito en formato `parquet` en
`f"{RUTA_SALIDA}/m3_salida"` con un checkpoint fijo. Luego:

1. Haz llegar los meses 1 y 2 y ejecuta la consulta → `a` = filas **nuevas en la salida**.
2. Haz llegar el mes 3 y ejecútala otra vez → `b` = filas nuevas en la salida.
3. Ejecútala una tercera vez sin datos nuevos → `c` = filas **leídas** de la fuente (`numInputRows`).

Guarda `resultado_m3 = (a, b, c, filas_en_la_salida)`.
""",
          ["Mete `writeStream ... start(ruta)` y `awaitTermination()` en una función y llámala tres veces.",
           "Filas nuevas = conteo de la carpeta de salida después − antes. Filas leídas = `sum(p[\"numInputRows\"] for p in q.recentProgress)` (cuenta las filas leídas de la fuente, antes del filtro).",
           "El filtro es una transformación sin estado: el sink de archivos solo admite `append`, que es el modo por defecto."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Ventanas deslizantes",
          """
Con una carpeta `d1` que contenga los meses 1, 2 y 3, cuenta las ventas en **ventanas de 7 días que se deslizan cada
día**, usando `fecha_hora` convertida a timestamp. Modo `complete`, sink `memory` llamado `d1`.

Guarda `resultado_d1 = (numero_de_ventanas, maximo_de_ventas_en_una_ventana)`.
""",
          ["`F.window(\"ts\", \"7 days\", \"1 day\")`.",
           "Las ventanas de los bordes (que empiezan antes del 1 de enero o terminan después del 31 de marzo) también cuentan.",
           "`spark.table(\"d1\").agg(F.count(\"*\"), F.max(\"count\")).first()`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Datos atrasados",
          """
1. Crea la carpeta `d2` y haz llegar **solo** el mes 3.
2. Define un conteo por ventanas de 1 día con `withWatermark("ts", "35 days")`, escrito con `format("noop")` en modo
   `update` y un checkpoint fijo. Ejecútalo.
3. Haz llegar el mes 2 (datos atrasados) y ejecuta la consulta otra vez.

Del micro-lote que leyó febrero, guarda `resultado_d2 = (numInputRows, numRowsDroppedByWatermark)`.
""",
          ["El sink `noop` no escribe nada, pero las métricas sí se calculan.",
           "Busca en `q.recentProgress` el progreso con `numInputRows > 0`.",
           "`p[\"stateOperators\"][0][\"numRowsDroppedByWatermark\"]`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. En D2, ¿por qué no se descartaron **todas** las ventas de febrero? ¿Qué valor tenía el watermark?
2. ¿Qué pasaría en D2 si usaras modo `complete`? ¿Y `append` con un sink `parquet`?
3. Borras el checkpoint de M3 y vuelves a ejecutar la consulta sin borrar la carpeta de salida. ¿Qué ocurre con los
   datos?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Archivos reenviados",
          """
Crea la carpeta `s1`, haz llegar los meses 1, 2 y 3 y después **otra vez** el mes 3 con el nombre
`lote_2024_03_reenvio.json`. Escribe en parquet (`f"{RUTA_SALIDA}/s1_salida"`) el flujo **sin `id_venta` repetidos**,
con `maxFilesPerTrigger = 1`.

Guarda `resultado_s1 = (micro_lotes, filas_leidas, filas_escritas)`.
""",
          ["`dropDuplicates([\"id_venta\"])` es una operación con estado: recuerda las claves de lotes anteriores.",
           "Spark considera el reenvío un archivo nuevo porque tiene otro nombre.",
           "`dropDuplicates` sin agregación se puede escribir en modo `append`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "foreachBatch y el id del lote",
          """
Crea la carpeta `s2`. Con `foreachBatch`, escribe para **cada** micro-lote una fila `(filas, id_lote)` en parquet
(modo `append`) en `f"{RUTA_SALIDA}/s2_resumen"`. Usa `maxFilesPerTrigger = 1` y el mismo checkpoint siempre:

1. Haz llegar los meses 1 y 2 y ejecuta la consulta.
2. Haz llegar el mes 3 y ejecútala otra vez.

Guarda `resultado_s2` como tupla de `(id_lote, filas)` ordenada por `id_lote`.
""",
          ["La función recibe `(df_lote, id_lote)`; `df_lote.agg(F.count(\"*\").alias(\"filas\"))`.",
           "Añade el id con `F.lit(id_lote)`.",
           "Con el mismo checkpoint, la numeración de lotes continúa en la segunda ejecución."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Ejecuta la limpieza y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B17_evaluacion.pdf`).
""")
nb.code('''
detener_todo()
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("Carpeta de salidas eliminada:", not Path(RUTA_SALIDA).exists())
''')

nb.guardar(DESTINO)
