"""
Construye el cuaderno de ejercicios del Bloque 1 (ingesta en bronce): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B01
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(1) / "B01_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b01.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (600, (('clientes', 120), ('pedidos', 360), ('productos', 120))),
    'm2': (600, 800),
    'm3': (4, 192909),
    'd1': (480, 142375.55),
    'd2': (20, 'tecnología', 49),
    's1': (('id_pedido', 'id_cliente', 'id_producto', 'unidades', 'precio', 'importe'), 480),
    's2': (580, 20, (800, 810, 820)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 1, """La preparación define `llegar_lote(i, corruptos=False)` (escribe el
lote `i` del "bus de mensajes" en `RUTA_KAFKA`), `ESQUEMA_KAFKA`, `leer_stream(ruta, formato, esquema,
ubicacion_esquema, **opciones)` (Auto Loader en Databricks, streaming de archivos en local), `RUTA_CHK` (carpeta de
checkpoints del cuaderno) y `reiniciar_bloque()`.""", "b01e", PREP_B01)
nb.code('''
BRONCE = tabla("b01e_bronce")
PLATA_PEDIDOS = tabla("b01e_plata_pedidos")
PLATA_PRODUCTOS = tabla("b01e_plata_productos")
PEDIDOS_V2 = tabla("b01e_plata_pedidos_v2")
PEDIDOS_OK = tabla("b01e_pedidos_ok")
CUARENTENA = tabla("b01e_pedidos_cuarentena")
ESQ_PEDIDOS = "id_pedido BIGINT, id_cliente INT, id_producto INT, cantidad INT, precio DOUBLE, fecha_pedido TIMESTAMP"
ESQ_PRODUCTOS = "id_producto INT, nombre STRING, categoria STRING, precio_lista DOUBLE"
for t in (BRONCE, PLATA_PEDIDOS, PLATA_PRODUCTOS, PEDIDOS_V2, PEDIDOS_OK, CUARENTENA):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
''')
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Bronce multiplex", """
Haz llegar los lotes 0, 1 y 2. Escribe una función `ingestar()` que lleve **incrementalmente** todo lo nuevo de
`RUTA_KAFKA` a `BRONCE` con `trigger(availableNow=True)`, añadiendo `archivo_origen` (desde `_metadata.file_path`)
y `fecha_evento` (el `timestamp` en milisegundos convertido a `TIMESTAMP`). Usa el checkpoint
`f"{RUTA_CHK}/bronce"` y espera a que termine.

Guarda `resultado_m1 = (filas, conteos)` donde `conteos` es una tupla de tuplas `(topic, n)` ordenada por tema.
""", ["`leer_stream(RUTA_KAFKA, \"json\", ESQUEMA_KAFKA, f\"{RUTA_CHK}/bronce_esquema\")`.",
      "`(F.col(\"timestamp\") / 1000).cast(\"timestamp\")`.",
      "`q = (...).writeStream...toTable(BRONCE)` y luego `q.awaitTermination()`.",
      "`tuple((r[\"topic\"], r[\"count\"]) for r in df.groupBy(\"topic\").count().orderBy(\"topic\").collect())`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Idempotencia", """
Ejecuta `ingestar()` otra vez **sin** lotes nuevos y cuenta las filas. Después haz llegar el lote 3, vuelve a
ejecutar `ingestar()` y cuenta otra vez.

Guarda `resultado_m2 = (filas_tras_repetir, filas_tras_lote_3)`.
""", ["El checkpoint recuerda los archivos ya procesados."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Archivos binarios", """
Lee con el formato `binaryFile` solo los archivos `*.json` de `RUTA_KAFKA`.

Guarda `resultado_m3 = (numero_de_archivos, total_de_bytes)` (suma de la columna `length`, como entero).
""", ["`spark.read.format(\"binaryFile\").option(\"pathGlobFilter\", \"*.json\").load(RUTA_KAFKA)`.",
      "`F.sum(\"length\")`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Plata de pedidos", """
Crea un stream que lea `BRONCE` como fuente de streaming, filtre el tema `pedidos`, interprete `value` con
`ESQ_PEDIDOS` y escriba las columnas del pedido en `PLATA_PEDIDOS` (checkpoint `f"{RUTA_CHK}/plata_pedidos"`).

Guarda `resultado_d1 = (filas, importe_total)` con `importe_total = round(sum(cantidad * precio), 2)`.
""", ["`spark.readStream.table(BRONCE).filter(\"topic = 'pedidos'\")`.",
      "`.select(F.from_json(\"value\", ESQ_PEDIDOS).alias(\"v\")).select(\"v.*\")`.",
      "Para el importe: `spark.table(PLATA_PEDIDOS).agg(F.sum(F.col(\"cantidad\") * F.col(\"precio\"))).first()[0]`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Plata de productos", """
Haz lo mismo para el tema `productos` con `ESQ_PRODUCTOS` hacia `PLATA_PRODUCTOS`
(checkpoint `f"{RUTA_CHK}/plata_productos"`). Calcula cuántos productos distintos hay y qué categoría tiene **más
eventos** (en empate, la primera en orden alfabético).

Guarda `resultado_d2 = (productos_distintos, categoria_top, eventos_categoria_top)`.
""", ["`groupBy(\"categoria\").count().orderBy(F.desc(\"count\"), \"categoria\").first()`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Reprocesar desde el bronce", """
El negocio pide que la plata de pedidos llame `unidades` a la cantidad y tenga una columna `importe`
(`unidades * precio`, redondeado a 2 decimales). Construye `PEDIDOS_V2` **desde el bronce**, con un checkpoint
nuevo (`f"{RUTA_CHK}/pedidos_v2"`), sin volver a leer `RUTA_KAFKA`.

Guarda `resultado_s1 = (columnas, filas)` con `columnas` como tupla en el orden de la tabla:
`("id_pedido", "id_cliente", "id_producto", "unidades", "precio", "importe")`.
""", ["Puedes cambiar el esquema: `ESQ_PEDIDOS.replace(\"cantidad\", \"unidades\")`.",
      "Selecciona solo las 6 columnas pedidas, en ese orden.",
      "Un checkpoint nuevo hace que el stream lea el bronce desde el principio."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Cuarentena de mensajes corruptos", """
Llega el lote 4 con mensajes corruptos: `llegar_lote(4, corruptos=True)`. Ingiérelo al bronce con `ingestar()`.
Después, con **un solo stream** desde el bronce (tema `pedidos`, checkpoint `f"{RUTA_CHK}/cuarentena"`) y
`foreachBatch`, escribe en `PEDIDOS_OK` los pedidos cuyo `value` se pudo interpretar (columnas del pedido) y en
`CUARENTENA` los que no (columnas `offset` y `value` originales).

Guarda `resultado_s2 = (filas_ok, filas_cuarentena, offsets)` con `offsets` = tupla ordenada de los 3 primeros
offsets en cuarentena.
""", ["Un `value` que no es JSON válido produce un struct con `id_pedido` nulo tras `from_json`.",
      "En `foreachBatch(funcion)` la función recibe `(df_lote, id_lote)`; dentro usa `write.mode(\"append\")`.",
      "Llama a `df_lote.persist()` si lo usas dos veces, y `unpersist()` al final (en serverless omítelo)."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B01_evaluacion.pdf`).
""")
nb.code('''
for t in (BRONCE, PLATA_PEDIDOS, PLATA_PRODUCTOS, PEDIDOS_V2, PEDIDOS_OK, CUARENTENA):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
reiniciar_bloque()
print("🧹 Tablas, archivos y checkpoints eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
