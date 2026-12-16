"""
Construye el cuaderno de ejercicios del Bloque 6 (Structured Streaming): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B06
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_06_structured_streaming" / "B06_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b06.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (3, 367),
    'm2': (388, 755),
    'm3': (True, False, 0),
    'd1': (665, ('app', 'tienda', 'web')),
    'd2': (('billetera', 103), ('efectivo', 88), ('tarjeta_credito', 194), ('tarjeta_debito', 185),
 ('transferencia', 95)),
    's1': (1733, 1707),
    's2': (('estandar', 1042), ('oro', 133), ('plata', 350)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 6 · Cuaderno de ejercicios: Structured Streaming

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (definen `ESQUEMA_PEDIDOS`, `ENTRADA`, `CHECKPOINTS`, `llegan_archivos()` y
   `filas_por_lote()`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B06_teoria_streaming`.

> ⚠️ Los ejercicios dependen unos de otros (comparten tablas y checkpoints): hazlos en orden. Si te equivocas, vuelve
> a ejecutar la preparación (borra la carpeta de trabajo) y la celda de tablas, y empieza desde M1. Usa siempre
> `trigger(availableNow=True)` y `awaitTermination()`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B06)
nb.code('''
TB = tabla("b06e_bronce")
TS = tabla("b06e_plata")
TA = tabla("b06e_por_metodo")
TU = tabla("b06e_unicos")
TJ = tabla("b06e_por_segmento")
for t in [TB, TS, TA, TU, TJ]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print(TB, TS, TA, TU, TJ)
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Tu primera consulta de streaming", """
1. Simula la llegada de los pedidos del **1 al 3 de enero** con `llegan_archivos(...)`.
2. Lee `ENTRADA` como flujo JSON con `ESQUEMA_PEDIDOS` y **un archivo por micro-lote**.
3. Escríbelo en `TB` con el checkpoint `f"{CHECKPOINTS}/bronce"` y `availableNow`.

Guarda `resultado_m1 = (numero_de_micro_lotes_con_datos, filas_en_TB)`.
""", ["`llegan_archivos(\"pedidos_2025-01-0[1-3].json\")`.",
      "`.option(\"maxFilesPerTrigger\", 1)`.",
      "`.writeStream.option(\"checkpointLocation\", ...).trigger(availableNow=True).toTable(TB)` y luego `q.awaitTermination()`.",
      "`len(filas_por_lote(q))`."],
                   "resultado_m1", ESPERADO["m1"])

cuaderno.ejercicio("m2", "🟡", "Solo lo nuevo", """
Simula la llegada de los días **4 al 6** y relanza **la misma consulta** (mismo checkpoint).

Guarda `resultado_m2 = (filas_leidas_en_esta_ejecucion, filas_en_TB)`.
""", ["Conviene envolver la consulta de M1 en una función `cargar_bronce()` que devuelva `q`.",
      "`sum(filas_por_lote(q))` son las filas leídas en esta ejecución."],
                   "resultado_m2", ESPERADO["m2"])

cuaderno.ejercicio("m3", "🟡", "Propiedades de una consulta", """
Responde con código:

* ¿El DataFrame de `spark.readStream...load(ENTRADA)` es de streaming? (`es_flujo`)
* Tras `awaitTermination()` de una consulta con `availableNow`, ¿sigue activa? (`activa`)
* ¿Cuántas consultas de streaming hay activas en la sesión? (`n_activas`)

Guarda `resultado_m3 = (es_flujo, activa, n_activas)`.
""", ["`df.isStreaming`.", "`q.isActive`.", "`len(spark.streams.active)`."],
                   "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "De bronce a plata en streaming", """
Crea una consulta que lea `TB` en streaming y escriba en `TS` (checkpoint `f"{CHECKPOINTS}/plata"`) solo los pedidos
**completados** con `id_cliente` no nulo, con las columnas `id_pedido`, `fecha_hora`, `id_cliente`, `canal` **en
minúsculas**, `metodo_pago` y `total` (suma de `cantidad * precio_unitario` de los ítems, redondeada a 2
decimales).

Guarda `resultado_d1 = (filas_en_TS, tupla_ordenada_de_canales_distintos)`.
""", ["`spark.readStream.table(TB)`.",
      "`F.aggregate(\"items\", F.lit(0.0), lambda a, x: a + x[\"cantidad\"] * x[\"precio_unitario\"])`.",
      "Los canales: `sorted(r.canal for r in spark.table(TS).select(\"canal\").distinct().collect())`."],
                   "resultado_d1", ESPERADO["d1"])

cuaderno.ejercicio("d2", "🔴", "Agregación en modo complete", """
Desde `TS` en streaming, calcula por `metodo_pago` el número de pedidos y escríbelo en `TA` en modo **complete**
(checkpoint `f"{CHECKPOINTS}/por_metodo"`).

Guarda `resultado_d2` como la tupla ordenada por método de pares `(metodo_pago, pedidos)` leída de `TA`.
""", ["`.groupBy(\"metodo_pago\").agg(F.count(\"*\").alias(\"pedidos\"))`.",
      "`.writeStream.outputMode(\"complete\")`."],
                   "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. ¿Qué pasa si borras el checkpoint de la consulta de bronce y la relanzas?
2. ¿Por qué `processingTime="1 minute"` no funciona en serverless y qué usarías en un Job cada hora?
3. Tu tabla bronce recibe un `DELETE` para cumplir una solicitud de privacidad. ¿Qué le pasa a la consulta que lee
   bronce en streaming y cómo lo resuelves?
4. ¿Qué modo de salida usarías para un agregado por ventana con *watermark* que se escribe en Delta? ¿Por qué?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Deduplicar con foreachBatch y MERGE", """
1. Simula la llegada de **todos** los días restantes (7 al 14) y relanza la consulta de bronce.
2. Crea la tabla `TU (id_pedido BIGINT, estado STRING)` y una consulta que lea `TB` en streaming y, con
   `foreachBatch`, haga un `MERGE` por `id_pedido` (actualiza `estado` si existe, inserta si no). Checkpoint:
   `f"{CHECKPOINTS}/unicos"`.

Guarda `resultado_s1 = (filas_en_TB, filas_en_TU)`.
""", ["Para el día 7 al 14 necesitas dos patrones: `pedidos_2025-01-0[7-9].json` y `pedidos_2025-01-1*.json`.",
      "Dentro de la función: `lote_df.dropDuplicates([\"id_pedido\"]).createOrReplaceTempView(\"lote\")` y "
      "`lote_df.sparkSession.sql(\"MERGE INTO ...\")`.",
      "`.writeStream.foreachBatch(funcion)...start()`."],
                   "resultado_s1", ESPERADO["s1"])

cuaderno.ejercicio("s2", "🟣", "Enriquecer con una tabla estática", """
Primero relanza la consulta de plata (D1) para que `TS` tenga todos los días. Después lee `TS` en streaming, únelo
(*inner join*) con los clientes de `clientes.csv` (estático, sin duplicados) por `id_cliente` y escribe en `TJ`, en
modo **complete**, el número de pedidos por `segmento` (checkpoint `f"{CHECKPOINTS}/segmento"`).

Guarda `resultado_s2` como la tupla ordenada por segmento de pares `(segmento, pedidos)`.
""", ["`clientes = spark.read.option(\"header\", True).option(\"inferSchema\", True).csv(...).dropDuplicates([\"id_cliente\"])`.",
      "`spark.readStream.table(TS).join(clientes.select(\"id_cliente\", \"segmento\"), \"id_cliente\")`.",
      "Un `groupBy(\"segmento\")` con `outputMode(\"complete\")`."],
                   "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y la carpeta de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B06_evaluacion.pdf`).
""")
nb.code('''
for t in [TB, TS, TA, TU, TJ]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas y checkpoints de práctica eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
