"""
Construye el cuaderno de ejercicios del Bloque 9 (datos semiestructurados, funciones de orden superior y UDF):
niveles medio, difícil y súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B09
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_09_semiestructurados" / "B09_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b09.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('busqueda', 43), ('carrito', 76), ('compra', 34), ('vista', 247)),
    'm2': (17, 17, 6),
    'm3': (4252, 8184, 14),
    'd1': (160, ('escritorio', 'movil', 'tablet'), 30721.5),
    'd2': (1106093.03, 1693),
    's1': (('app', 324), ('tienda', 863), ('web', 520)),
    's2': (('directo', 6, 28571.3), ('email', 11, 33503.9), ('google', 8, 28937.7), ('redes', 9, 32264.6)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 9 · Cuaderno de ejercicios: datos semiestructurados, funciones de orden superior y UDF

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (crean `TE`, eventos como texto JSON; `TP`, pedidos con `items`; y `TPR`,
   productos con `proveedor` y `etiquetas`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B09_teoria_semiestructurados`.

> ℹ️ Puedes resolverlos en SQL (`spark.sql(f"...")`) o con la API de DataFrames, como prefieras.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B09)
nb.code('''
FN = tabla("b09e_canal_limpio")
TV = tabla("b09e_eventos_variant")
spark.sql(f"DROP FUNCTION IF EXISTS {FN}")
spark.sql(f"DROP TABLE IF EXISTS {TV}")
print(FN, TV)
''')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Eventos por tipo", """
Cuenta los eventos de `TE` por `tipo`, leyendo el campo del texto JSON.

Guarda `resultado_m1` como la tupla, ordenada por tipo, de pares `(tipo, eventos)`.
""", ["`get_json_object(json, '$.tipo')` (o `json:tipo` en Databricks).",
      "`tuple((r.tipo, r.eventos) for r in df.orderBy(\"tipo\").collect())`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Etiquetas de productos", """
Con `TPR` calcula: cuántos productos tienen la etiqueta `"top_ventas"`, cuántos no tienen ninguna etiqueta y cuántas
etiquetas **distintas** existen en total.

Guarda `resultado_m2 = (con_top_ventas, sin_etiquetas, etiquetas_distintas)`.
""", ["`array_contains(etiquetas, 'top_ventas')` y `size(etiquetas) = 0`.",
      "Para las distintas: `explode(etiquetas)` y `count(DISTINCT ...)`, o `size(array_distinct(flatten(collect_list(etiquetas))))`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Una fila por ítem", """
Explota los ítems de `TP` (una fila por ítem) y calcula el número de filas, la cantidad total de unidades (sumando
solo cantidades positivas) y el número de ítems con cantidad negativa.

Guarda `resultado_m3 = (filas, unidades_positivas, items_negativos)`.
""", ["`spark.table(TP).select(F.explode(\"items\").alias(\"i\"))`.",
      "`F.sum(F.when(F.col(\"i.cantidad\") > 0, F.col(\"i.cantidad\")))` y `F.count_if(...)` (o `F.sum(F.when(...,1))`)."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "De texto a STRUCT", """
Convierte `json` de `TE` en un `STRUCT` con `from_json` (deduce el esquema con `schema_of_json` a partir de un
evento que tenga el campo `dispositivo`). Después calcula:

* cuántos eventos tienen `dispositivo` informado,
* los valores distintos de `dispositivo.tipo` (ordenados),
* la media de `propiedades.tiempo_ms` redondeada a 1 decimal.

Guarda `resultado_d1 = (con_dispositivo, tupla_de_tipos, media_tiempo)`.
""", ["Un evento con dispositivo: `spark.table(TE).filter(\"json LIKE '%dispositivo%'\").first()[\"json\"]`.",
      "`esquema = spark.sql(f\"SELECT schema_of_json('{ejemplo}')\").first()[0]` y `F.from_json(\"json\", esquema)`.",
      "`F.round(F.avg(\"e.propiedades.tiempo_ms\"), 1)`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Totales sin explotar", """
Sin usar `explode`, calcula para cada pedido de `TP` el total con descuento **solo de los ítems con cantidad
positiva**: `suma(cantidad * precio_unitario) * (1 - descuento)`. Después obtén:

* la suma de todos los totales, redondeada a 2 decimales,
* cuántos pedidos tienen **todos** sus ítems con cantidad positiva.

Guarda `resultado_d2 = (suma_totales, pedidos_sin_errores)`.
""", ["`filter(items, x -> x.cantidad > 0)` y `aggregate(..., 0D, (acc, x) -> acc + x.cantidad * x.precio_unitario)`.",
      "`forall(items, x -> x.cantidad > 0)`.",
      "Redondea al final: `round(sum(total), 2)`; convierte a `float` si hace falta."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Una UDF de SQL gobernada", """
Crea la función SQL `FN` (ya tiene su nombre completo) que reciba un `STRING` y devuelva el canal normalizado:
sin espacios y en minúsculas (y `NULL` si llega `NULL`). Úsala para contar los pedidos de `TP` por canal
normalizado.

Guarda `resultado_s1` como la tupla, ordenada por canal, de pares `(canal, pedidos)`.
""", ["`CREATE OR REPLACE FUNCTION {FN}(c STRING) RETURNS STRING RETURN lower(trim(c))`.",
      "`spark.sql(f\"SELECT {FN}(canal) AS canal, count(*) AS pedidos FROM {TP} GROUP BY 1\")`."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "VARIANT", """
Crea la tabla `TV` con una sola columna `v` de tipo `VARIANT` a partir de `TE` (`parse_json`). Con `variant_get`,
calcula por `referer` (de `pagina.referer`) el número de eventos de tipo `compra` y la media de
`propiedades.tiempo_ms` de **todos** sus eventos, redondeada a 1 decimal.

Guarda `resultado_s2` como la tupla, ordenada por referer, de ternas `(referer, compras, media_tiempo)`.
""", ["`CREATE OR REPLACE TABLE {TV} AS SELECT parse_json(json) AS v FROM {TE}`.",
      "`variant_get(v, '$.pagina.referer', 'string')`, `variant_get(v, '$.propiedades.tiempo_ms', 'int')`.",
      "`count_if(variant_get(v, '$.tipo', 'string') = 'compra')`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y la función de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B09_evaluacion.pdf`).
""")
nb.code('''
spark.sql(f"DROP FUNCTION IF EXISTS {FN}")
for t in [TE, TP, TPR, TV]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas y función de práctica eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
