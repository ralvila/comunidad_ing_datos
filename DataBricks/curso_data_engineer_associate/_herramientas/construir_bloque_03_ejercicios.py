"""
Construye el cuaderno de ejercicios del Bloque 3 (Delta Lake): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B03
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_03_delta_lake" / "B03_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b03.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (769, 8, 'delta'),
    'm2': (765, 433, 0),
    'm3': (769, 765),
    'd1': (869, 10, 104),
    'd2': (True, True, 9, 872),
    's1': (611644.04, 0.0, 611644.04),
    's2': (('id_cliente',), 745, True),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 3 · Cuaderno de ejercicios: Delta Lake

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (crean el DataFrame `pedidos`, una fila por pedido).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B03_teoria_delta_lake`.

> ⚠️ Los ejercicios M1 a S1 trabajan sobre **la misma tabla** `TE = tabla("b03e_pedidos")` y dependen del orden. Si
> te equivocas, vuelve a ejecutar desde M1. En serverless, usa `con_reintentos(sql)` para las sentencias que
> modifican datos y **no supongas números de versión**: búscalos en `DESCRIBE HISTORY`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B03)
nb.code('TE = tabla("b03e_pedidos")\nTL = tabla("b03e_liquid")\npedidos.createOrReplaceTempView("v_pedidos")\nprint(TE, TL)')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Crear una tabla con CTAS", """
Crea (o reemplaza) la tabla Delta `TE` con un `CREATE OR REPLACE TABLE ... AS SELECT` que tome de `v_pedidos` los
pedidos **completados** con `fecha_hora` anterior a `'2025-01-08'`.

Guarda `resultado_m1 = (filas, numero_de_columnas, formato)`, donde `formato` sale de `DESCRIBE DETAIL`.
""", ["`spark.sql(f\"CREATE OR REPLACE TABLE {TE} AS SELECT * FROM v_pedidos WHERE ...\")`.",
      "`spark.sql(f\"DESCRIBE DETAIL {TE}\").first()[\"format\"]`.",
      "`len(spark.table(TE).columns)`."],
                   "resultado_m1", ESPERADO["m1"])

cuaderno.ejercicio("m2", "🟡", "UPDATE y DELETE", """
Sobre `TE`:

1. Pon `descuento = 0` en los pedidos pagados en `'efectivo'`.
2. Borra los pedidos con `total < 0` (vienen de cantidades negativas en el origen).

Guarda `resultado_m2 = (filas, filas_con_descuento_0, filas_con_total_negativo)`.
""", ["`con_reintentos(f\"UPDATE {TE} SET descuento = 0 WHERE metodo_pago = 'efectivo'\")`.",
      "`con_reintentos(f\"DELETE FROM {TE} WHERE total < 0\")`.",
      "Después del DELETE, las filas con total negativo deben ser 0."],
                   "resultado_m2", ESPERADO["m2"])

cuaderno.ejercicio("m3", "🟡", "Time travel", """
Busca en el historial la versión del `DELETE` del ejercicio anterior y lee la tabla **justo antes** de él.

Guarda `resultado_m3 = (filas_antes_del_delete, filas_actuales)`.
""", ["`spark.sql(f\"DESCRIBE HISTORY {TE}\").filter(\"operation = 'DELETE'\")`.",
      "La versión anterior es `version - 1` (aunque haya un OPTIMIZE automático en medio, los datos son los mismos).",
      "`spark.sql(f\"SELECT * FROM {TE} VERSION AS OF {v}\")`."],
                   "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "MERGE (upsert)", """
Prepara un DataFrame de cambios con:

* los **10** pedidos de `TE` con menor `id_pedido`, con `estado = 'devuelto'`;
* los pedidos **completados** del día `2025-01-08` de `pedidos` con `total >= 0` (no queremos volver a meter
  totales negativos).

Haz un `MERGE` en `TE` por `id_pedido`: si existe, actualiza solo `estado`; si no, inserta la fila completa.

Guarda `resultado_d1 = (filas_tras_merge, pedidos_devueltos, filas_insertadas)`.
""", ["`spark.table(TE).orderBy(\"id_pedido\").limit(10).withColumn(\"estado\", F.lit(\"devuelto\"))`.",
      "`unionByName` y `createOrReplaceTempView(\"cambios_d1\")` para usarlo en SQL.",
      "`WHEN MATCHED THEN UPDATE SET t.estado = s.estado WHEN NOT MATCHED THEN INSERT *`.",
      "Filas insertadas = filas después − filas antes."],
                   "resultado_d1", ESPERADO["d1"])

cuaderno.ejercicio("d2", "🔴", "Esquema y restricciones", """
1. Añade a `TE` la restricción `CHECK (total >= 0)` llamada `total_positivo`.
2. Intenta insertar (modo `append`) **una** copia del pedido de menor `id_pedido` con `total = -5` →
   `fallo_check = True` si lanza una excepción.
3. Toma las 3 filas de menor `id_pedido` con una columna nueva `cupon = "ENERO"` e intenta añadirlas **sin** opciones
   → `fallo_esquema = True` si lanza una excepción.
4. Añádelas ahora con `mergeSchema`.

Guarda `resultado_d2 = (fallo_check, fallo_esquema, numero_de_columnas, filas)`.
""", ["`ALTER TABLE ... ADD CONSTRAINT total_positivo CHECK (total >= 0)` (con `con_reintentos`).",
      "Envuelve cada intento en `try/except Exception`.",
      "`.write.mode(\"append\").option(\"mergeSchema\", \"true\").saveAsTable(TE)`."],
                   "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. Haces `DELETE FROM t WHERE ...` y el tamaño de la carpeta de la tabla **no** baja. ¿Por qué? ¿Qué lo reduciría?
2. Ejecutas `VACUUM t` con la retención por defecto. ¿Hasta cuándo podrás hacer *time travel*?
3. ¿Por qué un `MERGE` puede fallar con *multiple source rows matched*? ¿Cómo lo evitas?
4. Una tabla está particionada por `id_cliente` (500.000 clientes) y las consultas son lentas. ¿Qué propones?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Deshacer un error con RESTORE", """
1. Calcula `suma_antes`: la suma de `total` de `TE`, redondeada a 2 decimales.
2. Ejecuta por error `UPDATE ... SET total = 0` (sin `WHERE`) y calcula `suma_error`.
3. Busca la versión de ese `UPDATE` en el historial y restaura la tabla a la versión **anterior**.
4. Calcula `suma_restaurada`.

Guarda `resultado_s1 = (suma_antes, suma_error, suma_restaurada)` (todo redondeado a 2 decimales).
""", ["`spark.table(TE).agg(F.round(F.sum(\"total\"), 2)).first()[0]`.",
      "La versión del UPDATE: `DESCRIBE HISTORY` filtrando `operation = 'UPDATE'` y tomando el **máximo**.",
      "`RESTORE TABLE {TE} TO VERSION AS OF {v - 1}` (con `con_reintentos`)."],
                   "resultado_s1", ESPERADO["s1"])

cuaderno.ejercicio("s2", "🟣", "Liquid clustering", """
1. Crea (o reemplaza) la tabla `TL` con **liquid clustering** por `canal`, con los pedidos anteriores a `'2025-01-04'`.
2. Inserta, en tres sentencias separadas, los pedidos de los días `2025-01-04`, `2025-01-05` y `2025-01-06`.
3. Cambia las columnas de clustering a `id_cliente` (**sin** reescribir la tabla).
4. Ejecuta `OPTIMIZE` y compara el número de archivos antes y después con `DESCRIBE DETAIL`.

Guarda `resultado_s2 = (tupla_de_columnas_de_clustering, filas, archivos_despues <= archivos_antes)`.
""", ["`CREATE OR REPLACE TABLE {TL} CLUSTER BY (canal) AS SELECT ...`.",
      "`ALTER TABLE {TL} CLUSTER BY (id_cliente)`.",
      "`DESCRIBE DETAIL` tiene las columnas `numFiles` y `clusteringColumns`."],
                   "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B03_evaluacion.pdf`).
""")
nb.code('''
for t in [TE, TL]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas de práctica eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
