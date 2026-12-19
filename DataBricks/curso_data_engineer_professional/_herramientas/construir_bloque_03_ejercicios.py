"""
Construye el cuaderno de ejercicios del Bloque 3 (calidad y deduplicación): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B03
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(3) / "B03_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b03.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (96, 80, 80),
    'm2': (True, 79),
    'm3': (48, 67, 40),
    'd1': (75, 21, (('cantidad_positiva', 11), ('cliente_presente', 8), ('precio_presente', 6))),
    'd2': (80, 80),
    's1': (130, 130),
    's2': (130, 6961.0),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 3, """La preparación define `llegar_lote(i)` (pedidos crudos del lote `i`, con
duplicados, nulos y formatos mezclados), `stream_crudos()` (streaming, un archivo por micro-lote), `crudos()` (batch),
`ESQ_CRUDO`, `RUTA_CRUDOS`, `RUTA_CHK`, `_pedido(i)` (el pedido `i` como diccionario) y `reiniciar_bloque()`.""",
                               "b03e", PREP_B03)
nb.code('''
ESTRICTA = tabla("b03e_estricta")
VALIDOS = tabla("b03e_validos")
CUARENTENA = tabla("b03e_cuarentena")
UNICOS = tabla("b03e_unicos")
PLATA = tabla("b03e_plata")
ACTUAL = tabla("b03e_actual")
for t in (ESTRICTA, VALIDOS, CUARENTENA, UNICOS, PLATA, ACTUAL):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
REGLAS = {
    "cliente_presente": "id_cliente IS NOT NULL",
    "cantidad_positiva": "cantidad > 0",
    "precio_presente": "precio IS NOT NULL",
}
for i in range(3):
    llegar_lote(i)
''')
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Medir los duplicados", """
Con `crudos()`, calcula el número de filas, de `id_pedido` distintos y de filas tras `distinct()`.

Guarda `resultado_m1 = (filas, ids_distintos, filas_distinct)`.
""", ["`crudos().select(\"id_pedido\").distinct().count()`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Restricciones", """
Crea `ESTRICTA` con columnas `id_pedido BIGINT, id_cliente INT NOT NULL, cantidad INT, precio DOUBLE` y la
restricción `CHECK (cantidad > 0)`. Intenta escribir **todas** las filas de `crudos()` (esas 4 columnas); captura el
error. Después escribe solo las que cumplen ambas reglas.

Guarda `resultado_m2 = (fallo_la_primera, filas_en_la_tabla)` con `fallo_la_primera` como booleano.
""", ["`ALTER TABLE ... ADD CONSTRAINT cantidad_positiva CHECK (cantidad > 0)`.",
      "Usa `try/except` y una variable `fallo = True` dentro del `except`.",
      "Filtro: `\"id_cliente IS NOT NULL AND cantidad > 0\"`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Normalizar", """
Cuenta cuántas filas de `crudos()` traen `fecha_pedido` en formato `dd/MM/yyyy HH:mm` (las que **no** se pueden
leer con `'yyyy-MM-dd HH:mm:ss'`), cuántos correos distintos hay **antes** de normalizar y cuántos **después** de
`lower(trim())`.

Guarda `resultado_m3 = (filas_formato_dd_mm, correos_antes, correos_despues)`.
""", ["`F.expr(\"try_to_timestamp(fecha_pedido, 'yyyy-MM-dd HH:mm:ss')\").isNull()`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Cuarentena en streaming", """
Con un `foreachBatch` sobre `stream_crudos()` (checkpoint `f"{RUTA_CHK}/cuarentena"`), manda a `VALIDOS` las filas que
cumplen todas las `REGLAS` y a `CUARENTENA` las demás, con una columna `motivos` (lista de reglas incumplidas).

Guarda `resultado_d1 = (validos, en_cuarentena, por_motivo)` donde `por_motivo` es una tupla de tuplas
`(regla, filas)` ordenada por regla (usa `explode` sobre `motivos`).
""", ["`F.when(~F.coalesce(F.expr(cond), F.lit(False)), F.lit(nombre))` para cada regla.",
      "`F.filter(F.array(*fallos), lambda x: x.isNotNull())` quita los nulos.",
      "`spark.table(CUARENTENA).select(F.explode(\"motivos\").alias(\"m\")).groupBy(\"m\").count()`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Deduplicar en streaming", """
Deduplica `stream_crudos()` por `id_pedido` con watermark de 30 minutos sobre `ts_evento` y
`dropDuplicatesWithinWatermark`, hacia `UNICOS` (checkpoint `f"{RUTA_CHK}/unicos"`).

Guarda `resultado_d2 = (filas, ids_distintos)`.
""", ["`.withWatermark(\"ts_evento\", \"30 minutes\").dropDuplicatesWithinWatermark([\"id_pedido\"])`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Insert-only merge contra todo el histórico", """
Crea `PLATA` (`id_pedido BIGINT, id_cliente INT, cantidad INT, precio DOUBLE, ts_evento TIMESTAMP`) y un stream
desde `stream_crudos()` (checkpoint `f"{RUTA_CHK}/plata"`) que, en cada lote, **deduplique el lote** y haga un
`MERGE ... WHEN NOT MATCHED THEN INSERT`. Ejecútalo; luego haz llegar los lotes 3 y 4 **y** un reenvío tardío de los
pedidos 1, 2 y 3 en `f"{RUTA_CRUDOS}/lote_099.json"` (usa `_pedido(i)`, `json.dumps` y `escribir_texto(ruta, texto, orden=99)`), y vuelve a ejecutarlo.

Guarda `resultado_s1 = (filas, ids_distintos)`.
""", ["`df.dropDuplicates([\"id_pedido\"]).select(...).createOrReplaceTempView(\"lote\")`.",
      "`df.sparkSession.sql(\"MERGE INTO ... t USING lote s ON t.id_pedido = s.id_pedido WHEN NOT MATCHED THEN INSERT *\")`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Quedarse con la versión más reciente", """
Crea `ACTUAL` con una fila por pedido a partir de **todos** los crudos (la de `ts_evento` más reciente) usando
`row_number()`. Luego llega un archivo de **correcciones**: los pedidos 10 a 14 con `precio + 1` y `ts_evento` un
día después, y el pedido 15 con `precio = 0` pero `ts_evento` un día **antes** (una corrección vieja que debe
ignorarse). Aplícalas con un `MERGE` que solo actualice si `s.ts_evento > t.ts_evento`.

Guarda `resultado_s2 = (filas, suma_precios)` con `suma_precios = round(sum(precio), 2)` (los nulos no suman).
""", ["Para las correcciones: `crudos().filter(\"id_pedido BETWEEN 10 AND 15\").dropDuplicates([\"id_pedido\"])` y "
      "`F.when(...)` para cambiar precio y `ts_evento` según el id.",
      "`F.col(\"ts_evento\") + F.expr(\"INTERVAL 1 DAY\")`.",
      "`WHEN MATCHED AND s.ts_evento > t.ts_evento THEN UPDATE SET *`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B03_evaluacion.pdf`).
""")
nb.code('''
for t in (ESTRICTA, VALIDOS, CUARENTENA, UNICOS, PLATA, ACTUAL):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
reiniciar_bloque()
print("🧹 Tablas, archivos y checkpoints eliminados")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
