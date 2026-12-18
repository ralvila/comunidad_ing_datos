"""
Construye el cuaderno de ejercicios del Bloque 13 (multi-hop): niveles medio, difícil y súper difícil, con pistas y
comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B13
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_13_multi_hop" / "B13_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b13.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (614, 5),
    'm2': (0, 614),
    'm3': (606, ('app', 'tienda', 'web')),
    'd1': (511, 40, False),
    'd2': (541, True, True, 'actualizado450.3@correo.example'),
    's1': (('delete', 5), ('insert', 46), ('update_postimage', 66), ('update_preimage', 66)),
    's2': (('estandar', 1014, 662048.09), ('oro', 133, 86456.98), ('plata', 342, 222462.22)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 13 · Cuaderno de ejercicios: arquitectura multi-hop

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**. Vas a construir tu propio flujo bronce → plata → oro.

1. Ejecuta las celdas de preparación (definen `ESQUEMA_PEDIDOS`, `ESQUEMA_CDC`, `ENTRADA`, `CHECKPOINTS`,
   `llegan_archivos(origen, patron)`, `filas_leidas(query)` y los nombres `PB`, `PS`, `CDB`, `CS`, `GV`, `GS`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B13_teoria_multi_hop`.

> ⚠️ Los ejercicios forman **un solo flujo**: hazlos en orden. Si algo sale mal, vuelve a ejecutar la preparación
> (borra tablas y checkpoints) y empieza desde M1. Usa siempre `trigger(availableNow=True)`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b13e"')
nb.code(PREP_B13)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Bronce incremental", """
Simula la llegada de los pedidos del **1 al 5 de enero** (`llegan_archivos("pedidos", ...)`). Escribe una función
`salto_bronce()` que lea `f"{ENTRADA}/pedidos"` en streaming (JSON con `ESQUEMA_PEDIDOS`), añada la columna
`_archivo` (nombre del archivo) y escriba en `PB` con el checkpoint `f"{CHECKPOINTS}/bronce"`. Debe devolver las
filas leídas.

Guarda `resultado_m1 = (filas_leidas, archivos_distintos_en_PB)`.
""", ["`F.col(\"_metadata.file_name\")`.",
      "`.writeStream.option(\"checkpointLocation\", ...).trigger(availableNow=True).toTable(PB)`; después "
      "`q.awaitTermination()` y `return filas_leidas(q)`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Idempotencia", """
Vuelve a ejecutar `salto_bronce()` sin que lleguen archivos nuevos.

Guarda `resultado_m2 = (filas_leidas, filas_en_PB)`.
""", ["El checkpoint recuerda qué archivos ya se procesaron."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Plata con MERGE", """
Crea `PS` con las columnas `id_pedido BIGINT, fecha DATE, id_cliente BIGINT, canal STRING, estado STRING,
total DOUBLE` y el **Change Data Feed** activado. Escribe `salto_plata()`: lee `PB` en streaming y, con
`foreachBatch`, deduplica por `id_pedido`, normaliza `canal` (minúsculas, sin espacios), calcula `total` (suma de
`cantidad * precio_unitario` de los ítems con cantidad > 0, por `1 - descuento`, redondeado a 2) y hace `MERGE` en
`PS` (inserta los nuevos; actualiza si cambió el estado). Checkpoint: `f"{CHECKPOINTS}/plata"`.

Guarda `resultado_m3 = (filas_en_PS, canales_distintos_ordenados)`.
""", ["`TBLPROPERTIES (delta.enableChangeDataFeed = true)` en el `CREATE TABLE`.",
      "Dentro de la función: `lote.dropDuplicates([\"id_pedido\"])...createOrReplaceTempView(\"lote\")` y "
      "`lote.sparkSession.sql(\"MERGE INTO ...\")`.",
      "`F.aggregate(F.filter(\"items\", lambda x: x[\"cantidad\"] > 0), F.lit(0.0), lambda a, x: ...)`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Clientes: foto inicial y primer CDC", """
1. Crea `CS` (con CDF activado) con los clientes de `clientes.csv` sin duplicados: `id_cliente`, `nombre`, `email`,
   `ciudad`, `segmento` y `secuencia = 0` (`BIGINT`).
2. Simula la llegada de `clientes_cdc_001.csv`, cárgalo en streaming a `CDB` (CSV con cabecera y `ESQUEMA_CDC`,
   checkpoint `f"{CHECKPOINTS}/cdc_bronce"`).
3. Aplica los cambios a `CS` con `foreachBatch` (SCD 1): último cambio por cliente en el lote, `DELETE` borra,
   `INSERT`/`UPDATE` actualizan o insertan (los nuevos con segmento `'estandar'`), y solo si la `secuencia` es mayor.
   Checkpoint: `f"{CHECKPOINTS}/cdc_plata"`.

Guarda `resultado_d1 = (filas_en_CS, secuencia_maxima_en_CS, existe_cliente_446)`.
""", ["Para el paso 1: `.write.option(\"delta.enableChangeDataFeed\", \"true\").saveAsTable(CS)`.",
      "Último cambio: `row_number()` sobre `Window.partitionBy(\"id_cliente\").orderBy(F.desc(\"secuencia\"))`.",
      "`WHEN MATCHED AND s.secuencia > t.secuencia AND s.operacion = 'DELETE' THEN DELETE` y "
      "`WHEN NOT MATCHED AND s.operacion <> 'DELETE' THEN INSERT ...`.",
      "`existe = spark.table(CS).filter(\"id_cliente = 446\").count() > 0`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Dos lotes CDC a la vez", """
Simula la llegada **a la vez** de `clientes_cdc_002.csv` y `clientes_cdc_003.csv` y vuelve a ejecutar los dos saltos
de clientes (bronce CDC y plata).

Guarda `resultado_d2 = (filas_en_CS, existe_cliente_446, existe_cliente_239, email_del_cliente_450)`.
""", ["Patrón: `clientes_cdc_00[23].csv`.",
      "Como los dos archivos llegan en el mismo lote, para cada cliente solo cuenta su cambio de mayor secuencia."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Leer el Change Data Feed", """
Lee con `table_changes` todos los cambios de `CS` **posteriores a la foto inicial** (desde la versión 1) y cuenta
las filas por `_change_type`.

Guarda `resultado_s1` como la tupla, ordenada por tipo, de pares `(_change_type, filas)`.
""", ["`spark.sql(f\"SELECT * FROM table_changes('{CS}', 1)\")`.",
      "La versión 0 es la creación de la tabla con la foto inicial."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Completar el flujo hasta oro", """
Simula la llegada del resto de pedidos (**6 al 14 de enero**), ejecuta `salto_bronce()` y `salto_plata()` y crea la
tabla oro `GS` con los pedidos completados y las ventas por `segmento` de cliente (*join* de `PS` con `CS`).

Guarda `resultado_s2` como la tupla, ordenada por segmento, de ternas `(segmento, pedidos, ventas)` con las ventas
redondeadas a 2.
""", ["Patrones: `pedidos_2025-01-0[6-9].json` y `pedidos_2025-01-1*.json`.",
      "`CREATE OR REPLACE TABLE {GS} AS SELECT c.segmento, count(*) ..., round(sum(p.total), 2) ... GROUP BY ALL`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y la carpeta de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B13_evaluacion.pdf`).
""")
nb.code('''
for t in [PB, PS, CDB, CS, GV, GS]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas y checkpoints de práctica eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
