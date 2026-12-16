"""
Construye el cuaderno de ejercicios del Bloque 22 (objetos de Unity Catalog): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B22
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_22_unity_catalog" / "B22_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b22.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('productos', 'productos_caros'), ('MANAGED', 'VIEW'), True),
    'm2': (119.0, 1195.95),
    'm3': ('Catálogo de productos', 'Precio sin IVA', 'Esquema de práctica del bloque 22'),
    'd1': (3, False, 0),
    'd2': (3, 2, 'MANAGED'),
    's1': ('gestionada', 'volumen', 'externa', 'vista', 'volumen', 'gestionada'),
    's2': (('con_iva', 'FUNCTION'), ('copia_caros', 'MANAGED'), ('productos', 'MANAGED'), ('productos_caros', 'VIEW'),
 ('temporal', 'MANAGED')),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 22 · Cuaderno de ejercicios: objetos de Unity Catalog

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación: crean el esquema de práctica `ESQ_COMPLETO` (vacío) y definen `n(objeto)`
   (nombre completo dentro del esquema), `info(tabla, fila)`, `tipo(tabla)` y `existe(tabla)`.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B22_teoria_unity_catalog`.

> ⚠️ Crea todos los objetos dentro del esquema de práctica usando `n("nombre")`. Los ejercicios van en orden.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b22e"')
nb.code(PREP_B22)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Tabla, vista y función", """
Crea en el esquema de práctica:

* La tabla gestionada `productos` con las filas `(1, 'teclado', 80.0)`, `(2, 'monitor', 900.0)`,
  `(3, 'ratón', 25.0)` y columnas `id BIGINT, nombre STRING, precio DOUBLE`.
* La vista `productos_caros` con los productos de precio mayor que 50.
* La función SQL `con_iva(p DOUBLE) RETURNS DOUBLE` que devuelve `ROUND(p * 1.19, 2)`.

Guarda `resultado_m1 = (tablas_y_vistas_ordenadas, tipos_en_el_mismo_orden, existe_la_funcion)`.
""", ["`spark.sql(f\"CREATE TABLE {n('productos')} (id BIGINT, nombre STRING, precio DOUBLE)\")` y un `INSERT`.",
      "`SHOW TABLES IN {ESQ_COMPLETO}` (descarta `isTemporary`), y `tipo(n(nombre))`.",
      "Función: `spark.catalog.functionExists(n(\"con_iva\"))`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Usar la función", """
Calcula `con_iva(100)` y la suma de `con_iva(precio)` de todos los productos (redondeada a 2 decimales).

Guarda `resultado_m2 = (con_iva_de_100, suma_con_iva)` como `float`.
""", ["`spark.sql(f\"SELECT {n('con_iva')}(100)\").first()[0]`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Documentar", """
Pon el comentario `'Catálogo de productos'` a la tabla `productos` y `'Precio sin IVA'` a su columna `precio`.
Lee los dos comentarios y también el comentario del esquema.

Guarda `resultado_m3 = (comentario_tabla, comentario_columna, comentario_esquema)`.
""", ["`COMMENT ON TABLE ... IS '...'` y `ALTER TABLE ... ALTER COLUMN precio COMMENT '...'`.",
      "La columna: en `DESCRIBE TABLE`, la fila con `col_name == 'precio'` → `comment`.",
      "El esquema: `DESCRIBE SCHEMA EXTENDED`, fila `info_name == 'Comment'`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "DROP de una tabla gestionada", """
Crea la tabla gestionada `temporal` con `CREATE TABLE ... AS SELECT * FROM {n('productos')}`. Cuenta sus filas,
bórrala con `DROP TABLE`, comprueba si existe y créala otra vez **vacía** con `(id BIGINT)`. Cuenta sus filas.

Guarda `resultado_d1 = (filas_antes, existe_tras_drop, filas_tras_recrear)`.
""", ["`existe(n(\"temporal\"))`.",
      "Al borrar una tabla gestionada se borran también sus datos: la nueva tabla no \"hereda\" nada."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Vista frente a copia", """
Crea la tabla `copia_caros` como **CTAS** desde la vista `productos_caros`. Después inserta en `productos` la fila
`(4, 'portátil', 3500.0)`. Cuenta las filas de la vista y de la copia.

Guarda `resultado_d2 = (filas_vista, filas_copia, tipo_de_copia_caros)`.
""", ["Una vista no guarda datos: se recalcula en cada consulta. Una CTAS es una foto del momento."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Elegir el objeto adecuado", """
Para cada caso, elige `"gestionada"`, `"externa"`, `"volumen"` o `"vista"`:

1. Tabla de oro para los tableros de ventas.
2. PDFs de contratos que se procesarán con IA.
3. Archivos Parquet que un sistema externo escribe cada hora en `s3://erp/` y que se leen también desde otro motor.
4. Exponer solo algunas columnas de `clientes` a otro equipo, siempre actualizadas, sin copiar datos.
5. Archivos CSV que llegan por SFTP antes de la ingesta con Auto Loader.
6. Una tabla de plata nueva creada con un pipeline declarativo.

Guarda `resultado_s1` como la tupla de las 6 respuestas en orden.
""", ["Lo no tabular va en volúmenes.", "Externa solo si otro motor necesita escribir o leer esa ruta directamente.",
      "Lo que no necesita guardar datos propios es una vista."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Inventario", """
Construye el inventario del esquema de práctica: una tupla ordenada de pares `(objeto, tipo)` con las tablas y
vistas (tipo según `DESCRIBE TABLE EXTENDED`) y las funciones del esquema (tipo `"FUNCTION"`).

Guarda `resultado_s2`.
""", ["Tablas y vistas: `SHOW TABLES` (sin las temporales) + `tipo(...)`.",
      "Funciones: `SHOW USER FUNCTIONS IN {ESQ_COMPLETO}` devuelve nombres completos; quédate con las que tienen el "
      "esquema `ESQ` en la penúltima posición (`partes = f.split(\".\")`, `len(partes) > 1 and partes[-2] == ESQ`)."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el esquema de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B22_evaluacion.pdf`).
""")
nb.code('''
spark.sql(f"DROP SCHEMA IF EXISTS {ESQ_COMPLETO} CASCADE")
print("🧹 Esquema eliminado")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
