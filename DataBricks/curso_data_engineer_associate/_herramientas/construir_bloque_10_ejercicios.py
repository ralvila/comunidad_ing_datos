"""
Construye el cuaderno de ejercicios del Bloque 10 (limpieza bronce → plata): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B10
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_10_bronce_plata" / "B10_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b10.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (505, 500, 21, 32),
    'm2': (0, '2020-01-05', '2024-12-04'),
    'm3': (500, 41, 48.9),
    'd1': (1707, 22, 0),
    'd2': (514, 14, 514),
    's1': (1671, 36, (('cantidad inválida', 14), ('cliente inexistente', 22))),
    's2': (280, 13, 10),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 10 · Cuaderno de ejercicios: limpieza bronce → plata

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (crean `CB`, clientes bronce como texto; `PB`, pedidos bronce con repetidos;
   `TT`, tiendas; y `TPA`, países).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B10_teoria_bronce_plata`.

> ⚠️ Algunos ejercicios usan el resultado de los anteriores: hazlos en orden.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B10)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Perfilar los clientes", """
Sobre `CB` calcula: número de filas, número de `id_cliente` distintos, emails nulos **o vacíos** y fechas de registro
con formato `dd/MM/yyyy`.

Guarda `resultado_m1 = (filas, clientes_distintos, emails_nulos_o_vacios, fechas_dd_mm_aaaa)`.
""", ["`F.count_if(F.col(\"email\").isNull() | (F.trim(\"email\") == \"\"))`.",
      "Formato `dd/MM/yyyy`: `F.col(\"fecha_registro\").rlike(r\"^\\\\d{2}/\\\\d{2}/\\\\d{4}$\")` o `LIKE '__/__/____'`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Fechas en dos formatos", """
Crea el DataFrame `clientes` a partir de `CB` con `id_cliente` como `BIGINT`, `edad` como `INT` (con `try_cast`),
`email` en minúsculas y sin espacios (`NULL` si queda vacío), `segmento` y `fecha_registro` como `DATE` (acepta
`yyyy-MM-dd` y `dd/MM/yyyy`).

Guarda `resultado_m2 = (fechas_nulas, fecha_minima, fecha_maxima)` con las fechas como texto `'aaaa-mm-dd'`.
""", ["`F.to_date(F.try_to_timestamp(\"fecha_registro\", F.lit(\"dd/MM/yyyy\")))` para el segundo formato.",
      "`F.coalesce(fecha_iso, fecha_dmy)`.",
      "`str(fila.minima)` convierte una fecha de Python en `'aaaa-mm-dd'`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Un cliente, una fila", """
Elimina los duplicados de `clientes` (una fila por `id_cliente`) y guarda el resultado en el DataFrame
`clientes_unicos`.

Guarda `resultado_m3 = (filas, clientes_oro, edad_media)` con la edad media redondeada a 1 decimal.
""", ["Las filas repetidas son idénticas: `dropDuplicates([\"id_cliente\"])` o `distinct()` sirven.",
      "`F.count_if(F.col(\"segmento\") == \"oro\")`, `F.round(F.avg(\"edad\"), 1)`."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Pedidos huérfanos", """
Deduplica `PB` (una fila por `id_pedido`, la del archivo más reciente) en el DataFrame `pedidos`, con `canal` en
minúsculas. Después, con un *anti join* contra `clientes_unicos`, encuentra los pedidos cuyo cliente no existe.

Guarda `resultado_d1 = (pedidos_unicos, huerfanos_con_id_nulo, huerfanos_con_id_no_nulo)`.
""", ["`Window.partitionBy(\"id_pedido\").orderBy(F.desc(\"_archivo\"))` + `F.row_number()`.",
      "`pedidos.join(clientes_unicos.select(\"id_cliente\"), \"id_cliente\", \"left_anti\")`.",
      "Cuenta por separado los huérfanos con `id_cliente` nulo y no nulo."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Unir por nombre", """
Lee `clientes_cdc_001.csv` (carpeta `clientes_cdc` de `RUTA_LANDING`, con cabecera) y quédate con las filas de
operación `INSERT` y las columnas `id_cliente`, `nombre`, `email` y `ciudad` (con `id_cliente` como `BIGINT`). Apílalas
debajo de `clientes_unicos` (columnas `id_cliente`, `nombre`, `email`, `ciudad`, `segmento`) **por nombre**, rellenando
lo que falte.

Guarda `resultado_d2 = (filas_totales, filas_sin_segmento, id_cliente_maximo)`.
""", ["`spark.read.option(\"header\", True).csv(f\"{RUTA_LANDING}/clientes_cdc/clientes_cdc_001.csv\")`.",
      "`unionByName(otro, allowMissingColumns=True)`.",
      "`F.max(\"id_cliente\")`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Plata con cuarentena", """
Evalúa `pedidos` con dos reglas: (1) el cliente existe en `clientes_unicos` y (2) **todos** los ítems tienen
cantidad > 0. Escribe los válidos en `tabla("b10e_pedidos_plata")` y los demás en `tabla("b10e_pedidos_cuarentena")`
con una columna `motivo` (si fallan las dos reglas, el motivo debe incluir ambas, separadas por `", "`, en ese orden:
`"cliente inexistente"`, `"cantidad inválida"`).

Guarda `resultado_s1 = (filas_plata, filas_cuarentena, tupla_ordenada_de_pares_(motivo, filas))`.
""", ["Un *left join* con una marca: `clientes_unicos.select(\"id_cliente\", F.lit(True).alias(\"ok\"))`.",
      "`F.concat_ws(\", \", F.when(cond1, F.lit(\"...\")), F.when(cond2, F.lit(\"...\")))`.",
      "`~F.forall(\"items\", lambda x: x[\"cantidad\"] > 0)` (o `F.exists(..., <= 0)`)."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Tiendas × días sin huecos", """
Con un `CROSS JOIN` crea todas las combinaciones de tienda (`TT`) y día (1 al 14 de enero de 2025) y cuenta los
pedidos del canal `tienda` (de `pedidos`) en cada combinación, con 0 si no hubo ninguno.

Guarda `resultado_s2 = (combinaciones, combinaciones_sin_pedidos, maximo_pedidos_de_una_tienda_en_un_dia)`.
""", ["`spark.sql(\"SELECT explode(sequence(DATE'2025-01-01', DATE'2025-01-14')) AS dia\")`.",
      "`dias.crossJoin(spark.table(TT).select(\"id_tienda\"))` y luego un `left join` con los conteos por "
      "`(id_tienda, dia)`.",
      "`F.coalesce(\"pedidos\", F.lit(0))`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B10_evaluacion.pdf`).
""")
nb.code('''
for t in [CB, PB, TT, TPA, tabla("b10e_pedidos_plata"), tabla("b10e_pedidos_cuarentena")]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")
print("🧹 Tablas de práctica eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
