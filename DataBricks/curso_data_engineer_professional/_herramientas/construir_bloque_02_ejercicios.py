"""
Construye el cuaderno de ejercicios del Bloque 2 (streaming con estado): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B02
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(2) / "B02_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b02.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (3, 60),
    'm2': (('carrito', 16), ('inicio', 19), ('ofertas', 12), ('producto', 13)),
    'm3': (('10:00', 20),),
    'd1': (11, 4768.58),
    'd2': (33, 40, 3),
    's1': (62, 28),
    's2': (19, 21, 19),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 2, """La preparación define `llegar_lote(i, tardios=0)` (visitas y pedidos del
lote `i`), `RUTA_VISITAS`, `RUTA_PEDIDOS`, `ESQ_VISITAS`, `ESQ_PEDIDOS`, `stream_de(ruta, esquema)` (un archivo por
micro-lote), `RUTA_CHK` y `reiniciar_bloque()`.""", "b02e", PREP_B02)
nb.code('''
VISITAS = tabla("b02e_visitas")
POR_PAGINA = tabla("b02e_por_pagina")
VENTANAS = tabla("b02e_ventanas")
GASTO = tabla("b02e_gasto_cliente")
CLIENTES = tabla("b02e_clientes")
ENRIQ = tabla("b02e_enriquecidos")
CONV = tabla("b02e_conversiones")
GRANDES = tabla("b02e_pedidos_grandes")
PEQUENOS = tabla("b02e_pedidos_pequenos")
for t in (VISITAS, POR_PAGINA, VENTANAS, GASTO, CLIENTES, ENRIQ, CONV, GRANDES, PEQUENOS):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
spark.createDataFrame([(i, f"Cliente {i}", "oro" if i <= 3 else "estándar") for i in range(1, 9)],
                      "id_cliente INT, nombre STRING, nivel STRING").write.saveAsTable(CLIENTES)
for i in range(3):
    llegar_lote(i)
''')
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Micro-lotes con availableNow", """
Lleva las visitas de `RUTA_VISITAS` a `VISITAS` con `stream_de`, `trigger(availableNow=True)` y el checkpoint
`f"{RUTA_CHK}/visitas"`.

Guarda `resultado_m1 = (micro_lotes_con_datos, filas)`, donde `micro_lotes_con_datos` es el número de entradas de
`q.recentProgress` con `numInputRows > 0`.
""", ["`q = (...).toTable(VISITAS)`; `q.awaitTermination()`.",
      "`sum(1 for p in q.recentProgress if p[\"numInputRows\"] > 0)`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Modo complete", """
Cuenta las visitas por `pagina` en streaming y escríbelas en `POR_PAGINA` en modo **complete** (checkpoint
`f"{RUTA_CHK}/por_pagina"`).

Guarda `resultado_m2` como tupla de tuplas `(pagina, visitas)` ordenada por página.
""", ["`.groupBy(\"pagina\").agg(F.count(\"*\").alias(\"visitas\"))`.",
      "`.writeStream.outputMode(\"complete\")`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Ventanas con watermark", """
Cuenta las visitas por ventana **fija de 10 minutos** sobre `ts_visita`, con watermark de **10 minutos**, en modo
**append**, hacia `VENTANAS` (columnas `inicio` = `date_format(window.start, "HH:mm")` y `visitas`; checkpoint
`f"{RUTA_CHK}/ventanas"`). Procesa los 3 lotes existentes en una sola ejecución con `availableNow`.

Guarda `resultado_m3` como tupla de tuplas `(inicio, visitas)` ordenada por inicio.
""", ["`.withWatermark(\"ts_visita\", \"10 minutes\").groupBy(F.window(\"ts_visita\", \"10 minutes\").alias(\"w\"))`.",
      "Solo se emiten las ventanas cuyo final quedó por detrás del watermark."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Upsert con foreachBatch", """
Calcula en streaming el **gasto total por cliente** (`sum(monto)` redondeado a 2 decimales, columna `gasto`) de los
pedidos y aplícalo a `GASTO` con `foreachBatch` y `MERGE` en modo **update** (crea antes `GASTO` con columnas
`id_cliente INT, gasto DOUBLE`; checkpoint `f"{RUTA_CHK}/gasto"`). Después haz llegar el lote 3 y vuelve a ejecutar.

Guarda `resultado_d1 = (clientes, gasto_total)` con `gasto_total = round(sum(gasto), 2)`.
""", ["Dentro de la función: `df.createOrReplaceTempView(\"cambios\")` y `df.sparkSession.sql(\"MERGE INTO ...\")`.",
      "`WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *`.",
      "Es la misma consulta y el mismo checkpoint antes y después del lote 3."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Join stream-static", """
Une en streaming los pedidos con `CLIENTES` (join interno por `id_cliente`) y escribe en `ENRIQ` (checkpoint
`f"{RUTA_CHK}/enriq"`). Luego inserta en `CLIENTES` los clientes 9, 10 y 11, haz llegar el lote 4 y vuelve a
ejecutar el stream.

Guarda `resultado_d2 = (enriquecidos, pedidos_totales, pedidos_de_9_10_11_enriquecidos)`.
""", ["`stream_de(RUTA_PEDIDOS, ESQ_PEDIDOS).join(spark.read.table(CLIENTES), \"id_cliente\")`.",
      "Los micro-lotes ya procesados no se vuelven a unir con la dimensión nueva."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Join stream-stream", """
Une las visitas con los pedidos del **mismo cliente** hechos **entre 0 y 10 minutos** después de la visita, con
watermark de 30 minutos en ambos lados, y escribe `id_visita` e `id_pedido` en `CONV` (checkpoint
`f"{RUTA_CHK}/conv"`).

Guarda `resultado_s1 = (parejas, pedidos_distintos)`.
""", ["Usa alias: `.alias(\"v\")` y `.alias(\"p\")`, y `F.expr(\"v.id_cliente = p.id_cliente AND p.ts_pedido BETWEEN ...\")`.",
      "`v.ts_visita + INTERVAL 10 MINUTES`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Dos destinos idempotentes", """
Escribe una función `repartir(df, id_lote)` que mande los pedidos con `monto >= 150` a `GRANDES` y el resto a
`PEQUENOS`, en modo append, de forma **idempotente** con `txnAppId` (`"b02e_grandes"` y `"b02e_pequenos"`) y
`txnVersion` = `id_lote`. Úsala en un stream de pedidos (checkpoint `f"{RUTA_CHK}/repartir"`). Después simula un
reintento: llama a mano `repartir(spark.read.schema(ESQ_PEDIDOS).json(RUTA_PEDIDOS), 0)` (lote 0 otra vez) y
vuelve a contar.

Guarda `resultado_s2 = (grandes, pequenos, grandes_tras_reintento)`.
""", ["`df.filter(\"monto >= 150\").write.mode(\"append\").option(\"txnAppId\", ...).option(\"txnVersion\", id_lote).saveAsTable(...)`.",
      "Delta ignora una escritura cuyo par (txnAppId, txnVersion) ya se aplicó."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B02_evaluacion.pdf`).
""")
nb.code('''
for t in (VISITAS, POR_PAGINA, VENTANAS, GASTO, CLIENTES, ENRIQ, CONV, GRANDES, PEQUENOS):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
reiniciar_bloque()
print("🧹 Tablas, archivos y checkpoints eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
