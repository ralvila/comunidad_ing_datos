"""
Construye el cuaderno de ejercicios del Bloque 21 (optimización): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B21
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_21_optimizacion" / "B21_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b21.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (20, 1, True),
    'm2': (1, 12, 2, 12),
    'm3': (('id_cliente', 'fecha'), ('canal',), ()),
    'd1': (1000, 12, 3),
    'd2': ('OPTIMIZE', '["id_cliente"]', 12),
    's1': (('b21e_diario', 1, 6580, False), ('b21e_part_cliente', 1000, 12, True), ('b21e_por_mes', 12, 10000, False)),
    's2': (1, 10, ('fecha',), 10),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 21 · Cuaderno de ejercicios: optimización

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación: definen `ventas_df(n=120000)`, `crear_vacia(nombre, extra="")`,
   `escribir_por_lotes(df, nombre, columna_lote)` (un archivo por valor de la columna; las columnas que empiezan
   por `_` no se guardan), `archivos(nombre)` y `candidatos(nombre, columna, desde, hasta=None)`.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B21_teoria_optimizacion`.

> ⚠️ Usa los nombres de tabla de la celda siguiente: los ejercicios posteriores reutilizan las tablas anteriores.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b21e"')
nb.code(PREP_B21)
nb.code('''
DIARIO = tabla("b21e_diario")
MES = tabla("b21e_por_mes")
AZAR = tabla("b21e_azar")
LIQ = tabla("b21e_liquid")
PART = tabla("b21e_part_cliente")
PART_CANAL = tabla("b21e_part_canal")
RANGOS = tabla("b21e_por_cliente")
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Archivos pequeños", """
Crea `DIARIO` vacía con `crear_vacia` y escribe en ella las ventas del 1 al 20 de mayo de 2025 con **una carga
por día**. Cuenta los archivos, ejecuta `OPTIMIZE` y vuelve a contarlos. Comprueba con *time travel* que la
versión anterior al `OPTIMIZE` tiene las mismas filas que la actual.

Guarda `resultado_m1 = (archivos_antes, archivos_despues, mismas_filas)`.
""", ["`escribir_por_lotes(ventas_df().filter(\"fecha BETWEEN '2025-05-01' AND '2025-05-20'\"), DIARIO, \"fecha\")`.",
      "La versión anterior: `DESCRIBE HISTORY` → `version` de la última fila menos 1.",
      "`spark.read.option(\"versionAsOf\", v).table(DIARIO).count()`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Data skipping", """
Crea `MES` con un archivo por **mes** y `AZAR` con un archivo por cada valor de `id_venta % 12` (12 archivos en
ambas, con todas las ventas de `ventas_df()`). Calcula cuántos archivos tendría que leer cada tabla para:

1. `fecha = '2025-07-04'`
2. `fecha BETWEEN '2025-07-25' AND '2025-08-05'`

Guarda `resultado_m2 = (mes_1, azar_1, mes_2, azar_2)`.
""", ["Añade una columna auxiliar `_mes` con `F.month(\"fecha\")` y úsala como columna de lote.",
      "`candidatos(MES, \"fecha\", \"2025-07-25\", \"2025-08-05\")`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Claves de liquid clustering", """
Crea `LIQ` vacía con liquid clustering por `id_cliente` y `fecha`. Lee sus claves con `DESCRIBE DETAIL`; cámbialas
a `canal`; vuelve a leerlas; quita el clustering y léelas otra vez.

Guarda `resultado_m3` con las tres listas de claves como tuplas.
""", ["`crear_vacia(LIQ, \"CLUSTER BY (id_cliente, fecha)\")`.",
      "`spark.sql(f\"DESCRIBE DETAIL {LIQ}\").first()[\"clusteringColumns\"]`.",
      "`ALTER TABLE ... CLUSTER BY (canal)` y `ALTER TABLE ... CLUSTER BY NONE`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Demasiadas particiones", """
Escribe `ventas_df(12000)` en `PART` **particionada por `id_cliente`** y en `PART_CANAL` particionada por `canal`,
en ambos casos con `.coalesce(1)` antes de escribir.

Guarda `resultado_d1 = (archivos_PART, filas_por_archivo_PART, archivos_PART_CANAL)` (filas por archivo con división
entera).
""", ["`ventas_df(12000).coalesce(1).write.partitionBy(\"id_cliente\").saveAsTable(PART)`.",
      "Con `coalesce(1)` se escribe un archivo por cada valor de la partición."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Z-ORDER y el historial", """
Ejecuta `OPTIMIZE` con `ZORDER BY (id_cliente)` sobre `AZAR`. En la última entrada de `DESCRIBE HISTORY` lee la
operación, el parámetro `zOrderBy` y la métrica `numRemovedFiles`.

Guarda `resultado_d2 = (operacion, zorder_by, archivos_quitados)` con `archivos_quitados` como entero.
""", ["`h = spark.sql(f\"DESCRIBE HISTORY {AZAR}\").first()`.",
      "`h[\"operationParameters\"][\"zOrderBy\"]` y `int(h[\"operationMetrics\"][\"numRemovedFiles\"])`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Informe de archivos", """
Para las tablas `DIARIO`, `MES` y `PART`, calcula el número de archivos y las filas por archivo (división entera),
y marca como `necesita_optimize` las que tengan **menos de 5 000 filas por archivo**.

Guarda `resultado_s1` como una tupla de tuplas `(nombre_corto, archivos, filas_por_archivo, necesita_optimize)`
ordenada por nombre corto (la parte después del último punto, p. ej. `"b21e_diario"`).
""", ["`nombre.split(\".\")[-1]`.", "`archivos(nombre)` y `spark.table(nombre).count()`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Cambiar las claves no reescribe", """
Crea `RANGOS` vacía (sin clustering) y escribe `ventas_df()` con un archivo por cada bloque de 100 clientes
(`(id_cliente - 1) // 100`). Calcula los archivos candidatos para `id_cliente = 500` y para
`fecha = '2025-07-04'`. Después activa liquid clustering por `fecha` con `ALTER TABLE` y, **sin** ejecutar
`OPTIMIZE`, lee las claves y vuelve a contar los archivos.

Guarda `resultado_s2 = (candidatos_cliente, candidatos_fecha, claves_tras_alter, archivos_tras_alter)`.
""", ["Columna de lote: `F.floor((F.col(\"id_cliente\") - 1) / 100)` con un nombre que empiece por `_`.",
      "`ALTER TABLE {RANGOS} CLUSTER BY (fecha)` solo cambia la configuración; los archivos siguen igual hasta "
      "el siguiente `OPTIMIZE`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B21_evaluacion.pdf`).
""")
nb.code('''
for t in (DIARIO, MES, AZAR, LIQ, PART, PART_CANAL, RANGOS):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
