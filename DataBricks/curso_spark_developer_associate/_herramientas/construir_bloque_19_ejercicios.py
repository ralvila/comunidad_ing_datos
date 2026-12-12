"""
Construye el notebook de ejercicios del Bloque 19 (Pandas API on Spark): niveles medio, difícil y súper difícil, con
pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_pandas_spark import CODIGO_PS, CODIGO_PS_FIN
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_19_pandas_api_spark" / "B19_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((("billetera_digital", 3931, 8498), ("efectivo", 4004, 8720), ("tarjeta_credito", 3992, 8778),
             ("tarjeta_debito", 4050, 8883), ("transferencia", 4023, 8778))),
    "m2": h((("Rosario", 831038.43), ("Lima", 684009.9), ("Arequipa", 670369.9))),
    "m3": h(("id_venta", 10, "id_venta", "DataFrame")),
    "d1": h(((3, 5), 2839, "billetera_digital")),
    "d2": h(("2025-08", 902, 2829)),
    "s1": h((20000, 1718, 8123188.55)),
    "s2": h((("app", "tarjeta_debito"), ("tienda", "efectivo"), ("web", "transferencia"))),
}

nb = Notebook()
nb.md("""
# Bloque 19 · Cuaderno de ejercicios: Pandas API on Spark

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B19_teoria_pandas_api_spark`.

> 💡 Escribe el código como lo harías en pandas, pero recuerda las diferencias: ordena explícitamente y usa
> `to_pandas()` solo con resultados pequeños.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(CODIGO_PS)
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")
''')


def ejercicio(codigo_id, nivel, titulo, enunciado, pistas, variable_check, esperado):
    nb.md(f"""
---
## {nivel} Ejercicio {codigo_id.upper()} · {titulo}

{enunciado.strip()}
""")
    nb.md("\n".join(
        f"<details><summary>💡 Pista {i}</summary>\n\n{p.strip()}\n\n</details>\n"
        for i, p in enumerate(pistas, 1)))
    nb.code("# ✍️ Tu solución\n\n")
    nb.code(f'# ✅ Comprobación\ncomprobar("{codigo_id.upper()}", {variable_check}, "{esperado}")')


nb.md("# 🟡 Nivel medio")
ejercicio("m1", "🟡", "Resumen por método de pago",
          """
Con `ventas_ps`, calcula por `metodo_pago` el número de ventas (`id_venta`) y la suma de `cantidad`.

Guarda `resultado_m1` como tupla de `(metodo_pago, ventas, unidades)` ordenada por método, con enteros de Python.
""",
          ["`groupby(\"metodo_pago\").agg({\"id_venta\": \"count\", \"cantidad\": \"sum\"})`.",
           "`.agg([...])` sobre una Series agrupada no está implementado: agrega sobre el DataFrame.",
           "El resultado es pequeño: `.sort_index().to_pandas().iterrows()` para recorrerlo."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Ciudades con más ventas",
          """
Calcula el importe (`cantidad * precio_unitario * (1 - descuento)`) de cada venta, une con `clientes_ps` para obtener
la `ciudad` y obtén las 3 ciudades con mayor importe total (redondeado a 2 decimales).

Guarda `resultado_m2` como tupla de `(ciudad, total)` de mayor a menor, con `float` de Python.
""",
          ["Trabaja sobre una copia (`ventas_ps.copy()`) si no quieres modificar `ventas_ps`.",
           "`merge(clientes_ps[[\"id_cliente\", \"ciudad\"]], on=\"id_cliente\")`.",
           "`.groupby(\"ciudad\")[\"importe\"].sum().round(2).sort_values(ascending=False).head(3)`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Ida y vuelta conservando el índice",
          """
1. Pon `id_venta` como índice de `ventas_ps` y convierte a Spark DataFrame **conservando el índice** como columna.
2. Vuelve a pandas-on-Spark usando esa columna como índice.

Guarda `resultado_m3 = (primera_columna_spark, numero_columnas_spark, nombre_indice, nombre_clase)`, donde
`nombre_clase` es `type(df).__name__` del resultado final.
""",
          ["`set_index(\"id_venta\")` y `to_spark(index_col=\"id_venta\")`.",
           "`sdf.pandas_api(index_col=\"id_venta\")`.",
           "La columna del índice aparece la primera en el Spark DataFrame."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Tabla dinámica",
          """
Crea una tabla dinámica con los **canales** en las filas, los **métodos de pago** en las columnas y la **suma de
`cantidad`** como valor. Ordénala por canal.

Guarda `resultado_d1 = (forma, unidades_web_efectivo, primera_columna)`.
""",
          ["`pivot_table(index=[\"canal\"], columns=\"metodo_pago\", values=\"cantidad\", aggfunc=\"sum\")`.",
           "En pandas-on-Spark, `index` debe ser una lista.",
           "`t.shape`, `t.loc[\"web\", \"efectivo\"]` y `t.columns.to_list()[0]`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "Meses y SQL",
          """
1. Crea en `ventas_ps` la columna `mes` (los 7 primeros caracteres de `fecha_hora`).
2. Entre los meses de **2025**, encuentra el que tiene más ventas y cuántas tiene.
3. Con `ps.sql`, cuenta las ventas del canal `app` con `descuento >= 0.1`.

Guarda `resultado_d2 = (mes, ventas_del_mes, conteo_sql)` con enteros de Python.
""",
          ["`ventas_ps[\"fecha_hora\"].str.slice(0, 7)` y `.str.startswith(\"2025\")`.",
           "`value_counts()` y después `sort_values(ascending=False)`.",
           "`ps.sql(\"SELECT COUNT(*) AS n FROM {v} WHERE ...\", v=ventas_ps)`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. Lees un parquet de 500 millones de filas con `ps.read_parquet(ruta)` sin `index_col`. ¿Qué índice se crea y qué
   coste tiene? ¿Cómo lo evitarías?
2. ¿Por qué `psdf.to_pandas()` puede tumbar el driver y `psdf.to_spark()` no?
3. `a` y `b` vienen de dos lecturas distintas. ¿Qué hace Spark internamente para calcular `a["x"] + b["x"]`?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Función de pandas por lotes",
          """
Escribe una función de **pandas** que reciba un `pandas.DataFrame` con `cantidad`, `precio_unitario` y `descuento` y
añada la columna `neto` (importe redondeado a 2 decimales). Aplícala a
`ventas_ps[["id_venta", "cantidad", "precio_unitario", "descuento"]]` con `transform_batch`.

Guarda `resultado_s1 = (filas, ventas_con_neto_mayor_que_1000, suma_neto_redondeada_a_2)`.
""",
          ["`df.pandas_on_spark.transform_batch(funcion)`.",
           "Dentro de la función, haz `pdf = pdf.copy()` antes de añadir columnas.",
           "`int((r[\"neto\"] > 1000).sum())` y `round(float(r[\"neto\"].sum()), 2)`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Método de pago favorito por canal",
          """
Calcula, para cada canal, el **porcentaje** de ventas de cada método de pago (cada fila suma 100, redondeo a 1
decimal) y encuentra el método con mayor porcentaje en cada canal.

Guarda `resultado_s2` como tupla de `(canal, metodo)` ordenada por canal.
""",
          ["`pivot_table(..., values=\"id_venta\", aggfunc=\"count\")` y `sum(axis=1)` para el total por canal.",
           "`div(total, axis=0)` no está soportado: divide columna a columna.",
           "El resultado final tiene 3 filas: puedes usar `to_pandas().idxmax(axis=1)`."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Restaura el modo ANSI y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B19_evaluacion.pdf`).
""")
nb.code(CODIGO_PS_FIN)

nb.guardar(DESTINO)
