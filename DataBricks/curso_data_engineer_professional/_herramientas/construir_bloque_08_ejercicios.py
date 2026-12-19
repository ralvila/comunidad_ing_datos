"""
Construye el cuaderno de ejercicios del Bloque 8 (UDF): niveles medio, difícil y súper difícil, con pistas y
comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B08
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(8) / "B08_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b08.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (('grande', 16506), ('mediana', 112709), ('pequeña', 70785)),
    'm2': (74351180.45, 74351180.45, True),
    'm3': (70785, 16506),
    'd1': (('COP', 947.0), ('MXN', 78.16), ('PEN', 383.67), ('USD', 1421.0)),
    'd2': (9, 9),
    's1': (49518, 20600715.0, 20600715.0),
    's2': ((0, 2197), (1, 2198), (2, 2198), (3, 2198), (4, 2198), (5, 2198), (6, 2197)),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 8, """La preparación crea `TX` (200.000 transacciones: `id_tx`, `id_cliente`,
`moneda`, `monto`, `descripcion`) y `TASAS` (`moneda`, `a_usd`), e importa `pandas as pd`, `udf`, `pandas_udf` y
`cronometrar(nombre, df)`. En todos los ejercicios, el importe en USD es `ROUND(monto * a_usd, 4)`.""", "b08e", PREP_B08)
nb.code('''
F_CATEGORIA = tabla("b08e_categoria")
spark.sql(f"DROP FUNCTION IF EXISTS {F_CATEGORIA}")
''')
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Sin UDF", """
Clasifica cada transacción por su importe en USD: `'pequeña'` (< 100), `'mediana'` (< 1.000) o `'grande'`, **sin
UDF** (join con `TASAS` y `F.when`).

Guarda `resultado_m1` como tupla de tuplas `(categoria, transacciones)` ordenada por categoría.
""", ["`spark.table(TX).join(spark.table(TASAS), \"moneda\")`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Pandas UDF frente a join", """
Escribe una Pandas UDF `Series → Series` que convierta a USD con un diccionario de tasas, y compara el total con el
del join nativo.

Guarda `resultado_m2 = (total_pandas, total_join, iguales)` con totales redondeados a 2 decimales.
""", ["`tasas = {r.moneda: r.a_usd for r in spark.table(TASAS).collect()}`.",
      "`(monto * moneda.map(tasas)).round(4)`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Una función SQL reutilizable", """
Crea la función `F_CATEGORIA(usd DOUBLE) RETURNS STRING` con la misma regla del ejercicio m1 y un `COMMENT`, y úsala
desde SQL.

Guarda `resultado_m3 = (pequenas, grandes)`.
""", ["`CREATE OR REPLACE FUNCTION ... RETURNS STRING COMMENT '...' RETURN CASE WHEN ... END`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Percentil con Pandas UDF de agregación", """
Con una Pandas UDF de agregación (`Series → float`), calcula el percentil 95 del importe en USD por moneda
(`Series.quantile(0.95)`).

Guarda `resultado_d1` como tupla de tuplas `(moneda, p95)` ordenada por moneda, con `p95` redondeado a 2 decimales.
""", ["No mezcles la Pandas UDF con agregados nativos en el mismo `agg()`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Anomalías por cliente con applyInPandas", """
Con `applyInPandas` por `id_cliente`, calcula el *z-score* de cada importe en USD respecto a su cliente
(`(x - media) / desviación`, con `ddof=0`) y cuenta las transacciones con `|z| > 3` y los clientes afectados.

Guarda `resultado_d2 = (anomalias, clientes)`.
""", ["Esquema de salida: `\"id_tx LONG, id_cliente INT, z DOUBLE\"`."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Cuotas con mapInPandas", """
Con `mapInPandas`, divide cada transacción de **más de 1.000 USD** en 3 cuotas: las dos primeras de
`floor(usd / 3 * 100) / 100` y la última con el resto, para que la suma sea exacta. Devuelve
`id_tx LONG, cuota INT, importe DOUBLE`.

Guarda `resultado_s1 = (filas, total_cuotas, total_original)` con totales redondeados a 2 decimales.
""", ["Dentro de la función: filtra, calcula la cuota base con numpy y construye un `DataFrame` con 3 filas por id.",
      "Para que el resto sea exacto, trabaja en centavos (enteros)."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Pandas UDF que devuelve un STRUCT", """
Escribe una Pandas UDF que reciba `descripcion` y devuelva un `STRUCT<numero INT, tienda INT>` (de `"Compra 12 en
TIENDA-3"` → `(12, 3)`) usando `Series.str.extract`. Después cuenta las transacciones de la compra número 12 por
tienda.

Guarda `resultado_s2` como tupla de tuplas `(tienda, transacciones)` ordenada por tienda.
""", ["Con un tipo de retorno `STRUCT`, la Pandas UDF devuelve un `pd.DataFrame` con esas columnas.",
      "`s.str.extract(r\"Compra (\\d+) en TIENDA-(\\d+)\")`."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B08_evaluacion.pdf`).
""")
nb.code('''
spark.sql(f"DROP FUNCTION IF EXISTS {F_CATEGORIA}")
limpiar_bloque()
print("🧹 Tablas y funciones eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
