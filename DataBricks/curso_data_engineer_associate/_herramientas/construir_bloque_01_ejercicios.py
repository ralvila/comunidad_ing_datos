"""
Construye el cuaderno de ejercicios del Bloque 1 (plataforma y workspace): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from codigo_bloques import PREP_B01
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_01_plataforma_workspace" / "B01_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b01.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('clientes', 1), ('clientes_cdc', 3), ('eventos_web', 5), ('facturas', 3), ('pagos', 1), ('pedidos', 14),
 ('productos', 1), ('tiendas', 1)),
    'm2': (14, 1733, 140),
    'm3': (505, 11, 42060),
    'd1': ((('AR', 12), ('CL', 12), ('CO', 13), ('ES', 6), ('MX', 8), ('PE', 9)), 12),
    'd2': (4238, 1705, ('app', 'tienda', 'web')),
    's1': (('app', 186351.54), ('tienda', 520411.9), ('web', 284882.92)),
    's2': (('clientes', 'csv', 505), ('clientes_cdc', 'csv', 120), ('eventos_web', 'json', 400),
 ('facturas', 'txt', 15), ('pagos', 'csv', 300), ('pedidos', 'json', 1733), ('productos', 'json', 60),
 ('tiendas', 'csv', 20)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 1 · Cuaderno de ejercicios: plataforma y workspace

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B01_teoria_plataforma`.

> 💡 Usa siempre `tabla("nombre")` para crear tablas: así el nombre funciona en Databricks y en local. Los ejercicios
> D2 y S1 dependen uno del otro: hazlos en orden.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B01)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Inventario de la zona de aterrizaje", """
Usa `listar_archivos` (o `dbutils.fs.ls`) para contar cuántos archivos hay en cada carpeta de `RUTA_LANDING`.

Guarda `resultado_m1` como una **tupla de tuplas** `(carpeta, numero_de_archivos)` ordenada alfabéticamente por
carpeta.
""", ["`listar_archivos(RUTA_LANDING)` devuelve tuplas `(nombre, bytes, es_carpeta)`.",
      "Para cada carpeta, vuelve a llamar a `listar_archivos` con la ruta `f\"{RUTA_LANDING}/{nombre}\"`.",
      "`tuple(sorted(...))` ordena por el primer elemento de cada tupla."],
                   "resultado_m1", ESPERADO["m1"])

cuaderno.ejercicio("m2", "🟡", "Leer muchos archivos a la vez", """
Lee **toda** la carpeta `pedidos/` con `spark.read.json` y usa la columna oculta `_metadata.file_name` para
calcular:

* el número de archivos distintos leídos;
* el número total de filas;
* el número de filas que vienen del archivo `pedidos_2025-01-14.json`.

Guarda `resultado_m2 = (archivos, filas, filas_dia_14)`.
""", ["Pasar la **carpeta** (no un archivo) a `spark.read.json` lee todos sus archivos.",
      "`df.select(F.col(\"_metadata.file_name\").alias(\"archivo\"))`.",
      "`countDistinct` o `select(...).distinct().count()` para los archivos."],
                   "resultado_m2", ESPERADO["m2"])

cuaderno.ejercicio("m3", "🟡", "Bronce con columnas de auditoría", """
Crea la tabla bronce `tabla("b01e_clientes_bronce")` a partir de `clientes/clientes.csv` (con encabezado, **sin**
quitar duplicados ni corregir nada) y añade tres columnas de auditoría:

* `archivo_origen` (nombre del archivo), `tamano_archivo` (tamaño en bytes, de `_metadata.file_size`) y
* `fecha_ingesta` (hora actual).

Guarda `resultado_m3 = (filas, numero_de_columnas, tamano_archivo)` leyendo la tabla ya creada.
""", ["`spark.read.option(\"header\", True).csv(ruta)`.",
      "`F.col(\"_metadata.file_size\")` y `F.current_timestamp()`.",
      "`write.mode(\"overwrite\").saveAsTable(tabla(\"b01e_clientes_bronce\"))`; luego `spark.table(...)`.",
      "El tamaño es el mismo en todas las filas: `first()[\"tamano_archivo\"]`."],
                   "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Primer contacto con datos anidados", """
Lee `productos/productos.json`. Cada producto tiene un `struct` `proveedor` (con `codigo_pais`) y un `array`
`etiquetas`. Calcula:

* cuántos productos hay por país del proveedor (`proveedor.codigo_pais`);
* cuántos productos tienen la etiqueta `"eco"`.

Guarda `resultado_d1 = (tupla_ordenada_de_(pais, productos), productos_eco)`.
""", ["Accede a un campo de un struct con `F.col(\"proveedor.codigo_pais\")`.",
      "`F.array_contains(\"etiquetas\", \"eco\")` devuelve un booleano.",
      "`tuple(sorted((r[0], r[1]) for r in df.collect()))`."],
                   "resultado_d1", ESPERADO["d1"])

cuaderno.ejercicio("d2", "🔴", "Capa plata de pedidos", """
Construye la tabla plata `tabla("b01e_items_plata")` a partir de **todos** los pedidos:

1. Quita los pedidos repetidos (mismo `id_pedido`).
2. Deja una fila por ítem (`explode` de `items`) con las columnas `id_pedido`, `canal` (en minúsculas), `estado`,
   `descuento`, `id_producto`, `cantidad` y `precio_unitario`.
3. Elimina los ítems con `cantidad <= 0`.

Guarda `resultado_d2 = (filas, pedidos_distintos, tupla_ordenada_de_canales_distintos)` leyendo la tabla creada.
""", ["`dropDuplicates([\"id_pedido\"])` **antes** del `explode`.",
      "`F.explode(\"items\").alias(\"item\")` y luego `F.col(\"item.cantidad\")`.",
      "`F.lower(\"canal\")` corrige `WEB` → `web`."],
                   "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. Una empresa tiene un data lake en S3 y copia cada noche una parte de los datos a un data warehouse para los
   reportes. Nombra **dos** problemas de esa arquitectura que resuelve un lakehouse.
2. Un compañero dice: "si borro el cluster, pierdo las tablas". ¿Tiene razón? Explícalo con *control plane*,
   *compute plane* y almacenamiento.
3. ¿Por qué la capa bronce **no** debe corregir los emails en mayúsculas de los clientes?
4. ¿En qué se diferencian `%run ./config` y `dbutils.notebook.run("./config", 60, {})`?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Capa oro de ingresos por canal", """
A partir de `tabla("b01e_items_plata")` (ejercicio D2), crea la tabla oro `tabla("b01e_ingresos_canal_oro")` con
los ingresos por canal **solo de pedidos completados**, donde el ingreso de un ítem es
`cantidad * precio_unitario * (1 - descuento)`. Redondea el total de cada canal a 2 decimales **después** de sumar.

Guarda `resultado_s1` como tupla ordenada de `(canal, ingresos)`.
""", ["Filtra `estado = 'completado'` antes de agrupar.",
      "`F.round(F.sum(expresion), 2)`.",
      "Puedes hacerlo en SQL con `CREATE OR REPLACE TABLE ... AS SELECT ...`."],
                   "resultado_s1", ESPERADO["s1"])

cuaderno.ejercicio("s2", "🟣", "Inventario con formato y filas", """
Para **cada carpeta** de `RUTA_LANDING`, averigua la extensión de sus archivos (`csv`, `json` o `txt`) y cuenta las
filas de datos leyendo la carpeta completa con el lector adecuado:

* `csv` → `spark.read.option("header", True).csv(...)` (cuenta filas de datos, sin el encabezado);
* `json` → `spark.read.json(...)`;
* `txt` → `spark.read.text(...)` (una fila por línea).

Guarda `resultado_s2` como tupla ordenada de `(carpeta, extension, filas)`.
""", ["La extensión es lo que va después del último punto: `nombre.rsplit(\".\", 1)[1]`.",
      "Un diccionario `{\"csv\": lector_csv, ...}` evita una cadena de `if`.",
      "Todos los archivos de una misma carpeta tienen la misma extensión."],
                   "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B01_evaluacion.pdf`).
""")
nb.code('''
for t in ["b01e_clientes_bronce", "b01e_items_plata", "b01e_ingresos_canal_oro"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
print("🧹 Tablas de práctica eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
