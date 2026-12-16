"""
Construye el cuaderno de ejercicios del Bloque 7 (Auto Loader): niveles medio, difícil y súper difícil, con pistas y
comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B07
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_07_auto_loader" / "B07_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b07.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (614, 5),
    'm2': ('string', 'int', 'int'),
    'm3': (617, 1231),
    'd1': (300, 'string', 228),
    'd2': (True, True, True, 400),
    's1': (400, 160, False),
    's2': ((40, 40, 40), (('DELETE', 6), ('INSERT', 45), ('UPDATE', 69))),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 7 · Cuaderno de ejercicios: Auto Loader

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (definen `ENTRADA`, `CHECKPOINTS`, `ESQUEMAS`, `llegan_archivos()` y
   `filas_por_lote()`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B07_teoria_auto_loader`.

> ⚠️ Ejecuta este cuaderno en **Databricks** (Auto Loader no existe en Spark de código abierto). Usa un
> `schemaLocation` y un `checkpointLocation` **distintos** para cada flujo, y `trigger(availableNow=True)`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B07)
nb.code('''
TB = tabla("b07e_pedidos")
TP = tabla("b07e_pagos")
TE = tabla("b07e_eventos")
TR = tabla("b07e_eventos_rescate")
TC = tabla("b07e_clientes_cdc")
for t in [TB, TP, TE, TR, TC]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print(TB, TP, TE, TR, TC)
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Primera ingesta con Auto Loader", """
Simula la llegada de los pedidos del **1 al 5 de enero** (`llegan_archivos("pedidos", ...)`) e ingiérelos con Auto
Loader en `TB`, con tipos inferidos y la columna `archivo_origen` (`_metadata.file_name`).

Guarda `resultado_m1 = (filas_en_TB, archivos_distintos)`.
""", ["`spark.readStream.format(\"cloudFiles\").option(\"cloudFiles.format\", \"json\")`.",
      "`.option(\"cloudFiles.schemaLocation\", f\"{ESQUEMAS}/pedidos\")` y `.option(\"cloudFiles.inferColumnTypes\", \"true\")`.",
      "`.load(f\"{ENTRADA}/pedidos\")`; en la escritura, `checkpointLocation`, `availableNow` y `toTable(TB)`.",
      "Conviene escribirlo como una función `cargar_pedidos()` para reutilizarla en M3."],
                   "resultado_m1", ESPERADO["m1"])

cuaderno.ejercicio("m2", "🟡", "¿Qué tipos infiere?", """
Simula la llegada de `clientes.csv` (`llegan_archivos("clientes", "clientes.csv")`) y define (sin lanzar consultas)
dos DataFrames de Auto Loader sobre `f"{ENTRADA}/clientes"`, con cabecera:

* uno **sin** `inferColumnTypes` (usa `schemaLocation` `f"{ESQUEMAS}/cli_a"`);
* otro **con** `inferColumnTypes = true` (`f"{ESQUEMAS}/cli_b"`).

Guarda `resultado_m2 = (tipo_edad_sin_inferir, tipo_edad_con_inferir, tipo_id_cliente_con_inferir)`, tal como
aparecen en `dict(df.dtypes)`.
""", ["`dict(df.dtypes)[\"edad\"]`.", "Con CSV necesitas `.option(\"header\", \"true\")`."],
                   "resultado_m2", ESPERADO["m2"])

cuaderno.ejercicio("m3", "🟡", "Solo lo nuevo", """
Simula la llegada de los pedidos del **6 al 10 de enero** y relanza la ingesta de M1 (mismo checkpoint y esquema).

Guarda `resultado_m3 = (filas_leidas_en_esta_ejecucion, filas_en_TB)`.
""", ["Dos patrones: `pedidos_2025-01-0[6-9].json` y `pedidos_2025-01-10.json`.",
      "`sum(filas_por_lote(q))`."],
                   "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "CSV europeo con schemaHints", """
Ingiere `pagos.csv` (separador `;`) en `TP` con tipos inferidos pero con `monto` forzado a `STRING`.

Guarda `resultado_d1 = (filas_en_TP, tipo_de_monto, pagos_aprobados)`.
""", ["`.option(\"sep\", \";\")` y `.option(\"cloudFiles.schemaHints\", \"monto STRING\")`.",
      "`dict(spark.table(TP).dtypes)[\"monto\"]`."],
                   "resultado_d1", ESPERADO["d1"])

cuaderno.ejercicio("d2", "🔴", "Evolución con addNewColumns", """
1. Simula la llegada de los eventos **1 a 3** e ingiérelos con Auto Loader en `TE` (modo por defecto, tipos
   inferidos y `mergeSchema` en la escritura).
2. Simula la llegada de los eventos **4 y 5** y vuelve a lanzar la ingesta: ¿falla? → `fallo`.
3. Relánzala otra vez: ¿termina bien? → `ok`.

Guarda `resultado_d2 = (fallo, ok, "dispositivo" in spark.table(TE).columns, filas_en_TE)`.
""", ["Envuelve `q.awaitTermination()` en `try/except Exception` y devuelve `True`/`False`.",
      "`.writeStream.option(\"mergeSchema\", \"true\")`.",
      "Patrones: `eventos_00[1-3].json` y `eventos_00[4-5].json`."],
                   "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. ¿Qué se guarda en `cloudFiles.schemaLocation` y qué en `checkpointLocation`?
2. ¿Por qué el modo `addNewColumns` hace fallar la consulta a propósito? ¿Cómo se automatiza el reinicio?
3. ¿Cuándo usarías eventos de archivo (notificaciones) en lugar del listado de carpetas?
4. Tienes un comando `COPY INTO` que carga 5.000 archivos al día y crecerá a 5 millones. ¿Qué cambiarías?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Modo rescue", """
Repite el escenario de D2 en **otra carpeta** (`f"{ENTRADA}/eventos_rescate"`, usa el tercer parámetro de
`llegan_archivos`), con `schemaEvolutionMode = rescue` y escribiendo en `TR`: primero los eventos 1-3, después los
4-5. Esta vez **ninguna** ejecución debe fallar.

Guarda `resultado_s1 = (filas_en_TR, filas_con_rescued_data, "dispositivo" in spark.table(TR).columns)`.
""", ["`llegan_archivos(\"eventos_web\", \"eventos_00[1-3].json\", f\"{ENTRADA}/eventos_rescate\")`.",
      "`.option(\"cloudFiles.schemaEvolutionMode\", \"rescue\")`.",
      "`spark.table(TR).filter(\"_rescued_data IS NOT NULL\").count()`."],
                   "resultado_s1", ESPERADO["s1"])

cuaderno.ejercicio("s2", "🟣", "Lotes de cambios", """
Los cambios de clientes (`clientes_cdc`) llegan en tres archivos. Ingiere cada uno **en una ejecución distinta**
(simula la llegada del archivo 1, ingiere; del 2, ingiere; del 3, ingiere) en `TC`, con tipos inferidos.

Guarda `resultado_s2 = (tupla_de_filas_leidas_en_cada_ejecucion, tupla_ordenada_de_(operacion, filas))`.
""", ["Un bucle `for n in [1, 2, 3]` con `llegan_archivos(\"clientes_cdc\", f\"clientes_cdc_00{n}.csv\")`.",
      "El mismo `schemaLocation` y `checkpointLocation` en las tres ejecuciones.",
      "`spark.table(TC).groupBy(\"operacion\").count().orderBy(\"operacion\")`."],
                   "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y la carpeta de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B07_evaluacion.pdf`).
""")
nb.code('''
for t in [TB, TP, TE, TR, TC]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas, esquemas y checkpoints de práctica eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
