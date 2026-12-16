"""
Construye el cuaderno de ejercicios del Bloque 5 (consultar archivos e ingesta por lotes): niveles medio, difícil y
súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B05
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_05_ingesta_batch" / "B05_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b05.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (1733, 14),
    'm2': (228, 163562.69, '2025-01-01'),
    'm3': (505, 500, 21),
    'd1': (1733, 26, 'pedidos_2025-01-06.json'),
    'd2': (880, 0, 853, 1733),
    's1': (160, True, 160),
    's2': ((('factura_001.txt', 100037, 122.15), ('factura_002.txt', 100074, 309.06),
  ('factura_003.txt', 100111, 97.51)),
 3),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 5 · Cuaderno de ejercicios: consultar archivos e ingesta por lotes

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (crean la carpeta de trabajo `RUTA_SALIDA` y la función `llegan_archivos()`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B05_teoria_ingesta_batch`.

> ⚠️ Ejecuta este cuaderno en **Databricks**: usa `read_files` y `COPY INTO`. Los archivos de origen están en
> `RUTA_LANDING` (no los modifiques).
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B05)
nb.code('TB = tabla("b05e_pedidos_bronce")\nTC = tabla("b05e_pedidos_copy")\nprint(TB, TC)')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Muchos archivos, una consulta", """
Con `read_files`, lee **todos** los archivos de `RUTA_LANDING/pedidos/` y calcula cuántas filas hay y de cuántos
archivos distintos provienen (usa `_metadata`).

Guarda `resultado_m1 = (filas, archivos)`.
""", ["`read_files('{RUTA_LANDING}/pedidos/', format => 'json')` lee la carpeta completa.",
      "`COUNT(DISTINCT _metadata.file_name)`.",
      "`spark.sql(...).first()` devuelve una fila; conviértela a tupla con `tuple(fila)`."],
                   "resultado_m1", ESPERADO["m1"])

cuaderno.ejercicio("m2", "🟡", "Un CSV europeo", """
Lee `RUTA_LANDING/pagos/pagos.csv` (separador `;`, coma decimal, fechas `dd/MM/yyyy`) y calcula, para los pagos con
`estado = 'aprobado'`:

* cuántos son;
* la suma de `monto` redondeada a 2 decimales (como `float`);
* la fecha mínima, como texto `'AAAA-MM-DD'`.

Guarda `resultado_m2 = (pagos_aprobados, suma, fecha_minima)`.
""", ["`sep => ';'`, `dateFormat => 'dd/MM/yyyy'` y `schemaHints => 'fecha DATE, monto STRING'`.",
      "`CAST(replace(monto, ',', '.') AS DECIMAL(12, 2))`.",
      "`float(...)` para la suma y `str(...)` para la fecha."],
                   "resultado_m2", ESPERADO["m2"])

cuaderno.ejercicio("m3", "🟡", "Medir la calidad de los clientes", """
Lee `clientes.csv` con cabecera y calcula:

* filas leídas;
* `id_cliente` distintos;
* filas sin email (`NULL`).

Guarda `resultado_m3 = (filas, ids_distintos, sin_email)`.
""", ["`read_files(..., format => 'csv', header => true)`.",
      "`COUNT(DISTINCT id_cliente)` y `COUNT_IF(email IS NULL)`."],
                   "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Tabla bronce con trazabilidad", """
Crea (o reemplaza) la tabla `TB` con un CTAS sobre `read_files` de los pedidos que añada `archivo_origen`
(`_metadata.file_name`) y `fecha_ingesta` (`current_timestamp()`).

Guarda `resultado_d1 = (filas, filas_repetidas, archivo_con_mas_filas)`, donde `filas_repetidas` = filas −
`id_pedido` distintos. Si dos archivos empatan, el de nombre menor.
""", ["`CREATE OR REPLACE TABLE {TB} AS SELECT *, _metadata.file_name AS archivo_origen, current_timestamp() AS fecha_ingesta FROM read_files(...)`.",
      "`spark.table(TB).groupBy(\"archivo_origen\").count().orderBy(F.desc(\"count\"), \"archivo_origen\").first()`."],
                   "resultado_d1", ESPERADO["d1"])

cuaderno.ejercicio("d2", "🔴", "Carga incremental con COPY INTO", """
1. Crea la tabla vacía `TC` (`CREATE TABLE ...` sin columnas) y la carpeta `ENTRADA = f"{RUTA_SALIDA}/entrada"`.
2. Simula la llegada de los pedidos del **1 al 7 de enero** (`llegan_archivos`) y ejecuta `COPY INTO` → `n1`
   filas insertadas.
3. Ejecuta **otra vez** el mismo `COPY INTO` → `n2`.
4. Simula la llegada de los días **8 al 14** y ejecuta `COPY INTO` → `n3`.

Guarda `resultado_d2 = (n1, n2, n3, filas_totales)`.
""", ["`llegan_archivos(f\"{RUTA_LANDING}/pedidos\", ENTRADA, \"pedidos_2025-01-0[1-7].json\")`; para el 8-14 necesitas dos patrones (`0[89]` y `1[0-4]`).",
      "`COPY INTO {TC} FROM '{ENTRADA}' FILEFORMAT = JSON COPY_OPTIONS ('mergeSchema' = 'true')`.",
      "El resultado de `COPY INTO` tiene la columna `num_inserted_rows`."],
                   "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. ¿Por qué `SELECT * FROM csv.\\`/ruta/clientes.csv\\`` devuelve columnas `_c0`, `_c1`...? ¿Cómo lo arreglas?
2. Un Job diario hace `INSERT INTO bronce SELECT * FROM read_files(...)` sobre la carpeta completa. ¿Qué problema
   tiene y qué usarías en su lugar?
3. ¿Qué guarda `_rescued_data` y por qué es mejor que dejar el valor en `NULL`?
4. Llegan 3 millones de archivos pequeños al día. ¿`COPY INTO` o Auto Loader? ¿Por qué?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Evolución del esquema y datos rescatados", """
Los eventos web ganan el campo `dispositivo` desde el archivo 4.

1. Obtén el esquema de los archivos **1 a 3** (sin `_rescued_data`) y lee **todos** los archivos con ese esquema
   (`schema => ...`). Cuenta los eventos con `_rescued_data` no nulo → `rescatados`.
2. Lee todos los archivos con el esquema **inferido**. ¿Existe la columna `dispositivo`? → `hay_dispositivo`.
3. Con esa lectura, cuenta los eventos con `dispositivo` no nulo → `con_dispositivo`.

Guarda `resultado_s1 = (rescatados, hay_dispositivo, con_dispositivo)`.
""", ["Ruta de los archivos 1-3: `eventos_00[1-3].json`.",
      "`df.drop(\"_rescued_data\").schema.simpleString()[7:-1]` quita el `struct<` y el `>` del principio y del final.",
      "`\"dispositivo\" in df.columns`."],
                   "resultado_s1", ESPERADO["s1"])

cuaderno.ejercicio("s2", "🟣", "Facturas: de texto a tabla", """
Lee las facturas de `RUTA_LANDING/facturas/` con **un registro por archivo** y extrae `id_pedido` (entero) y `total`
(decimal) con expresiones regulares. Después comprueba cuántas de esas facturas corresponden a pedidos que existen
en los archivos de pedidos.

Guarda `resultado_s2 = (tupla_ordenada_de_(archivo, id_pedido, total), facturas_con_pedido)`.
""", ["`spark.read.text(ruta, wholetext=True)` y `F.col(\"_metadata.file_name\")`.",
      "`F.regexp_extract(\"value\", r\"Pedido: (\\\\d+)\", 1)`.",
      "Un `join` tipo `left_semi` con los `id_pedido` distintos de los pedidos."],
                   "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y la carpeta de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B05_evaluacion.pdf`).
""")
nb.code('''
for t in [TB, TC]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tablas y carpeta de práctica eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
