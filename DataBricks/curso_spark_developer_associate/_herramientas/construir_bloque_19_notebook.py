"""Construye el notebook de teoría del Bloque 19 · Pandas API on Spark."""
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_pandas_spark import CODIGO_PS, CODIGO_PS_FIN
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_19_pandas_api_spark" / "B19_teoria_pandas_api_spark.ipynb"
PSDOC = "https://spark.apache.org/docs/latest/api/python/"
UG = PSDOC + "user_guide/pandas_on_spark/"


def sup(n):
    return f"<sup>[[{n}]](#ref{n})</sup>"


def refs(items):
    out = "\n\n#### 📖 Para profundizar\n\n"
    for n, t, u in items:
        out += f'<a id="ref{n}"></a>**[{n}]** {t}: <{u}>  \n'
    return out


nb = Notebook()
nb.md("""
# Bloque 19 · Pandas API on Spark

**Curso:** Preparación para *Databricks Certified Associate Developer for Apache Spark*
**Nivel:** Intermedio (requiere los Bloques 5 a 7 y 12; conocer pandas ayuda)
**Tiempo estimado:** 2,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Explicar qué es **pandas API on Spark** (`pyspark.pandas`) y cuándo conviene usarla.
2. Leer datos y hacer las operaciones habituales de pandas sobre datos distribuidos.
3. Entender el **índice** y sus tipos por defecto, y su coste.
4. Pasar de pandas-on-Spark a Spark DataFrame y a pandas (y viceversa).
5. Configurar las **opciones** más importantes y conocer las diferencias con pandas.
6. Aplicar funciones de pandas por lotes (`apply_batch`, `transform_batch`).

Cubre **Using Pandas API on Spark (5 %)** del examen.

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es pandas API on Spark?
3. Crear y leer DataFrames
4. El índice
5. Operaciones habituales
6. Conversiones entre pandas, pandas-on-Spark y Spark
7. Opciones de configuración
8. Diferencias con pandas
9. Funciones de pandas por lotes
10. Buenas prácticas, malas prácticas y tips
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
> ⚠️ **Dos detalles de Spark 4:** (1) pandas API on Spark todavía no funciona bien con el **modo ANSI**, que Spark 4
> activa por defecto; la celda siguiente lo desactiva en esta sesión y lo restaura al final. (2) En local, Spark 4.0
> necesita **pandas 2.x** (`pip install "pandas>=2.2,<3"`). En Databricks no tienes que hacer nada.
""")
nb.code(CODIGO_PS)

nb.md(f"""
## 2. ¿Qué es pandas API on Spark?

**pandas** es la biblioteca más usada para analizar datos en Python, pero trabaja en **una sola máquina** y con los
datos **en memoria**. **pandas API on Spark**{sup(1)} (antes llamado *Koalas*, integrado en Spark 3.2) ofrece la
**misma API de pandas**, pero cada operación se traduce a un plan de Spark y se ejecuta de forma distribuida.

```python
import pandas as pd                  import pyspark.pandas as ps
df = pd.read_csv("ventas.csv")       df = ps.read_csv("ventas.csv")
df.groupby("canal").sum()            df.groupby("canal").sum()      # mismo código, ejecución distribuida
```

| | pandas | pandas API on Spark | Spark DataFrame |
|---|---|---|---|
| Ejecución | Una máquina, inmediata | Distribuida, sobre Spark | Distribuida, perezosa |
| Tamaño de datos | Lo que cabe en memoria | Grande | Grande |
| API | pandas | pandas (casi toda) | PySpark (`select`, `groupBy`...) |
| Índice | Sí | Sí (con coste) | No |
| Orden de filas | Garantizado | No garantizado sin ordenar | No garantizado |

**¿Cuándo usarla?** Para **escalar código pandas existente** con cambios mínimos, o si tu equipo domina pandas. Para
código nuevo de ingeniería de datos, la API de DataFrames de Spark sigue siendo la referencia.
""" + refs([(1, "Pandas API on Spark: User Guide", UG + "index.html")]))

nb.md(f"""
## 3. Crear y leer DataFrames

| Función | Para qué |
|---|---|
| `ps.read_csv`, `ps.read_parquet`, `ps.read_json`, `ps.read_table`, `ps.read_delta` | Leer datos (distribuido) |
| `ps.DataFrame({{...}})`, `ps.Series([...])` | Crear desde datos de Python |
| `ps.from_pandas(pdf)` | Desde un DataFrame de pandas |
| `psdf.to_pandas()` | A pandas: **trae todo al driver** |
| `psdf.to_parquet`, `psdf.to_csv`, `psdf.to_table` | Escribir |

Las funciones de lectura usan los lectores de Spark por debajo{sup(2)}.
""" + refs([(2, "Input/Output API", PSDOC + "reference/pyspark.pandas/io.html")]))
nb.code('''
print(type(ventas_ps))
print(ventas_ps.dtypes)
ventas_ps.head(3)
''')
nb.code('''
pequeno = ps.DataFrame({"canal": ["web", "app", "tienda"], "comision": [0.05, 0.04, 0.0]})
print(type(pequeno))
pequeno
''')

nb.md(f"""
## 4. El índice

pandas siempre tiene un **índice**. Spark no. Cuando creas un DataFrame de pandas-on-Spark sin indicar índice, Spark
tiene que **generarlo**, y eso tiene coste. La opción `compute.default_index_type`{sup(3)} decide cómo:

| Tipo | Cómo se genera | Coste | Valores consecutivos |
|---|---|---|---|
| `sequence` | Mueve todos los datos a **una partición** | Alto, no escala | Sí |
| `distributed-sequence` (por defecto) | Cálculo distribuido en dos pasadas | Medio | Sí |
| `distributed` | `monotonically_increasing_id` | Bajo | **No** (con saltos) |

La mejor opción es **usar una columna existente como índice**: `ps.read_parquet(ruta, index_col="id_venta")` o
`sdf.pandas_api(index_col="id_venta")`.
""" + refs([(3, "Default Index type", UG + "options.html#default-index-type")]))
nb.code('''
print("Tipo de índice por defecto:", ps.get_option("compute.default_index_type"))

con_indice = ps.read_parquet(f"{RUTA_DATOS}/parquet/ventas.parquet", index_col="id_venta")
print("Índice:", con_indice.index.name)
print(con_indice[["canal", "cantidad"]].head(3))

with ps.option_context("compute.default_index_type", "distributed"):
    rapido = ps.read_parquet(f"{RUTA_DATOS}/parquet/ventas.parquet")
    print("Índice 'distributed' (puede tener saltos):", rapido.index.to_numpy()[:5])
''')

nb.md(f"""
## 5. Operaciones habituales

Casi todo lo que haces en pandas funciona igual{sup(4)}: selección, filtros, columnas nuevas, `groupby`, `merge`,
`sort_values`, `value_counts`, `describe`, los accesores `.str` y `.dt`, `pivot_table`...
""" + refs([(4, "API Reference: DataFrame", PSDOC + "reference/pyspark.pandas/frame.html")]))
nb.code('''
ventas_ps["importe"] = ventas_ps["cantidad"] * ventas_ps["precio_unitario"] * (1 - ventas_ps["descuento"])

grandes = ventas_ps[(ventas_ps["canal"] == "web") & (ventas_ps["importe"] > 1000)]
print("Ventas web de más de 1000:", len(grandes))

print(ventas_ps.groupby("canal").agg({"importe": ["count", "sum", "mean"]}).round(2).sort_index())

# ⚠️ Diferencia con pandas: .agg() sobre una Series agrupada no está implementado
try:
    ventas_ps.groupby("canal")["importe"].agg(["count", "sum"])
except Exception as e:
    print(type(e).__name__, "→", str(e)[:80])
''')
nb.code('''
print(ventas_ps["metodo_pago"].value_counts())
print(ventas_ps["importe"].describe().round(2))
''')
nb.code('''
# merge (join), accesores de texto y tabla dinámica
con_pais = ventas_ps.merge(clientes_ps[["id_cliente", "pais"]], on="id_cliente", how="inner")
print(con_pais.groupby("pais")["importe"].sum().round(2).sort_values(ascending=False).head(3))

ventas_ps["mes"] = ventas_ps["fecha_hora"].str.slice(0, 7)
print(ventas_ps["mes"].value_counts().sort_index().head(3))

tabla = ventas_ps.pivot_table(index=["canal"], columns="metodo_pago", values="cantidad", aggfunc="sum")
print(tabla.sort_index())
''')
nb.md("""
> ⚠️ En pandas-on-Spark, `pivot_table` exige que `index` sea una **lista** (`index=["canal"]`); en pandas también
> acepta un texto. Pequeñas diferencias como esta aparecen en la documentación de cada función.
""")

nb.md(f"""
## 6. Conversiones entre pandas, pandas-on-Spark y Spark

```text
            from_pandas / ps.DataFrame(pdf)            pandas_api(index_col=...)
  pandas  ─────────────────────────────►  pandas-on-Spark  ◄──────────────────────  Spark DataFrame
  (driver) ◄─────────────────────────────  (distribuido)    ──────────────────────►  (distribuido)
                    to_pandas()                               to_spark(index_col=...)
```

* `psdf.to_spark()` → Spark DataFrame. El índice **se pierde** salvo que pidas `index_col="nombre"`{sup(5)}.
* `sdf.pandas_api(index_col=...)` → pandas-on-Spark (antes `to_pandas_on_spark`, obsoleto).
* `psdf.to_pandas()` y `ps.from_pandas(pdf)` → mueven datos entre el driver y el clúster.
* El accesor **`psdf.spark`** da acceso a funciones de Spark: `psdf.spark.frame()`, `psdf.spark.explain()`,
  `psdf.spark.repartition(n)`, `psdf.spark.hint("broadcast")`...
* **`ps.sql`** ejecuta SQL sobre DataFrames de pandas-on-Spark: `ps.sql("SELECT ... FROM {{tabla}}", tabla=psdf)`.
""" + refs([(5, "From/to other DBMSes and Spark", UG + "pandas_pyspark.html")]))
nb.code('''
sdf = ventas_ps.to_spark()                         # índice perdido
print(type(sdf).__name__, sdf.columns[:4])

sdf_idx = con_indice.to_spark(index_col="id_venta")  # el índice vuelve a ser columna
print(sdf_idx.columns[:3])

de_vuelta = sdf_idx.pandas_api(index_col="id_venta")
print(type(de_vuelta).__name__, "| índice:", de_vuelta.index.name)
''')
nb.code('''
resultado = ps.sql("""
    SELECT canal, COUNT(*) AS ventas, ROUND(SUM(importe), 2) AS total
    FROM {v}
    WHERE descuento > 0
    GROUP BY canal ORDER BY canal
""", v=ventas_ps)
print(type(resultado).__name__)
print(resultado)
''')
nb.code('''
# Ver el plan de Spark que hay detrás de una operación de pandas
ventas_ps[ventas_ps["canal"] == "app"].groupby("metodo_pago")["importe"].sum().to_frame().spark.explain()
''')

nb.md(f"""
## 7. Opciones de configuración

Se leen y cambian con `ps.get_option`, `ps.set_option`, `ps.reset_option` o, de forma temporal, con
`ps.option_context`{sup(6)}:

| Opción | Para qué |
|---|---|
| `compute.default_index_type` | Tipo de índice por defecto (sección 4) |
| `compute.ops_on_diff_frames` | Permite operar columnas de **DataFrames distintos** (requiere un join interno). El valor por defecto depende de la versión: `True` en Spark 4 y `False` en Spark 3.5 (es lo que trae hoy Databricks serverless). Por eso la celda inicial la fija en `True` |
| `display.max_rows` | Filas que se muestran (por defecto 1000) |
| `compute.shortcut_limit` | Filas que se traen para inferir tipos o mostrar resultados |
| `compute.fail_on_ansi_mode` | Si falla con ANSI activo (por defecto `True`) |
| `plotting.backend` | Motor de gráficos (por defecto `plotly`) |
""" + refs([(6, "Options and settings", UG + "options.html")]))
nb.code('''
print("ops_on_diff_frames:", ps.get_option("compute.ops_on_diff_frames"))
a = ps.Series([1, 2, 3])
b = ps.Series([10, 20, 30])
print((a + b).sort_index().to_list())        # dos Series distintas: Spark hace un join por el índice

with ps.option_context("compute.ops_on_diff_frames", False):
    try:
        a + b
    except ValueError as e:
        print("Con la opción en False →", type(e).__name__, ":", str(e)[:90])
''')

nb.md(f"""
## 8. Diferencias con pandas

* **Ejecución distribuida**: las operaciones se traducen a planes de Spark; mostrar un resultado lanza un job.
* **Orden**: sin `sort_values`/`sort_index`, el orden de las filas no está garantizado.
* **Algunas funciones no existen** o tienen limitaciones (por ejemplo, las que dependen del orden de las filas entre
  particiones). Consulta la lista de APIs soportadas{sup(7)}.
* **Tipos**: se usan tipos de Spark por debajo; `object` en pandas suele ser `string` en Spark.
* **Coste del índice**: algunas operaciones (`iloc`, `reset_index`, combinar DataFrames distintos) requieren calcularlo.
* `to_pandas()`, `to_numpy()` y `values` **traen todo al driver**.
""" + refs([(7, "Supported pandas API", UG + "supported_pandas_api.html")]))

nb.md(f"""
## 9. Funciones de pandas por lotes

Si necesitas lógica de pandas que no existe en la API, puedes aplicarla **por lotes**{sup(8)}: Spark divide los datos
y llama a tu función con un DataFrame de pandas por lote (como una Pandas UDF):

| Método | Devuelve | Requisito |
|---|---|---|
| `psdf.pandas_on_spark.apply_batch(f)` | Cualquier DataFrame | La función recibe y devuelve un `pandas.DataFrame` |
| `psdf.pandas_on_spark.transform_batch(f)` | Mismo número de filas | Útil para columnas nuevas |
| `psdf.groupby(k).apply(f)` | Por grupo | Cada grupo completo en un solo lote |

> 💡 Añade **anotaciones de tipo** al resultado (`-> ps.DataFrame[...]` o `-> ps.Series[float]`) para que Spark no
> tenga que ejecutar la función sobre una muestra para adivinar el esquema.
""" + refs([(8, "Transform and apply a function", UG + "transform_apply.html")]))
nb.code('''
def neto_con_iva(pdf):
    pdf = pdf.copy()
    pdf["neto_iva"] = (pdf["importe"] * 1.19).round(2)
    return pdf


con_iva = ventas_ps[["id_venta", "importe"]].pandas_on_spark.transform_batch(neto_con_iva)
print(con_iva.sort_values("id_venta").head(3))

# Por grupo: la venta de mayor importe de cada canal
mayor = (ventas_ps[["canal", "id_venta", "importe"]]
         .groupby("canal")[["id_venta", "importe"]]
         .apply(lambda g: g.sort_values(["importe", "id_venta"], ascending=[False, True]).head(1)))
print(mayor.sort_index())
''')

nb.md("""
## 10. Buenas prácticas, malas prácticas y tips

### ✅ Buenas prácticas

* Usa una columna como **índice** (`index_col`) en vez del índice por defecto.
* Ordena explícitamente cuando el orden importe.
* Pasa a Spark DataFrame (`to_spark`) para operaciones que la API de Spark hace mejor, y vuelve con `pandas_api`.
* Anota los tipos de retorno en `apply`, `apply_batch` y `transform_batch`.

### ❌ Malas prácticas

* `to_pandas()` sobre datos grandes: los trae todos al driver.
* Índice `sequence` con muchos datos: pasa todo por una sola partición.
* Bucles fila a fila (`iterrows`) como en pandas: anulan la ventaja de Spark.
* Mezclar columnas de DataFrames distintos sin saber que hay un join oculto.

### 💡 Tips para el examen

* `import pyspark.pandas as ps`; antes se llamaba Koalas.
* `psdf.to_spark(index_col=...)` ↔ `sdf.pandas_api(index_col=...)`; `ps.from_pandas` ↔ `to_pandas`.
* Índice por defecto: `distributed-sequence`; `sequence` no escala; `distributed` no es consecutivo.
* `ps.sql("... {df} ...", df=psdf)`; accesor `psdf.spark` para `explain`, `repartition`, `hint`.
* `compute.ops_on_diff_frames` controla operaciones entre DataFrames distintos.
""")

nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Primer análisis

Con `ventas_ps`, muestra cuántas ventas y qué cantidad total de unidades hay por `canal`, ordenado por canal.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Exactamente como en pandas: `groupby` + `agg` con un diccionario o una lista de funciones. `sort_index()` ordena por
la clave del grupo.
</details>""")
nb.code('''
print(ventas_ps.groupby("canal").agg({"id_venta": "count", "cantidad": "sum"}).sort_index())
''')

nb.md("""
### 🟡 Ejercicio 2 (medio) · Segmentos de clientes

Calcula el importe medio por venta para cada `segmento` de cliente, redondeado a 2 decimales y ordenado de mayor a
menor.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Unimos con `merge` solo las columnas necesarias de clientes (menos datos en el join) y agrupamos.
</details>""")
nb.code('''
seg = (ventas_ps.merge(clientes_ps[["id_cliente", "segmento"]], on="id_cliente")
                .groupby("segmento")["importe"].mean().round(2)
                .sort_values(ascending=False))
print(seg)
''')

nb.md("""
### 🔴 Ejercicio 3 (difícil) · Ida y vuelta con Spark

Convierte `ventas_ps` a Spark DataFrame, usa la API de Spark para obtener la **mediana** de `importe` por canal con
`F.median`, y vuelve a pandas-on-Spark con `canal` como índice.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`to_spark()` pierde el índice (aquí no importa). Agregamos con Spark y volvemos con `pandas_api(index_col="canal")`,
así el resultado tiene un índice útil y no se genera uno por defecto.
</details>""")
nb.code('''
medianas = (ventas_ps.to_spark()
                     .groupBy("canal").agg(F.round(F.median("importe"), 2).alias("mediana"))
                     .pandas_api(index_col="canal"))
print(medianas.sort_index())
''')

nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Participación de cada método de pago

Para cada canal, calcula qué porcentaje de las ventas corresponde a cada método de pago (las filas de cada canal
deben sumar 100). Usa `pivot_table` y operaciones de pandas sobre columnas.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`pivot_table` con `aggfunc="count"` da los conteos por canal y método. En pandas dividirías cada fila por su total con
`div(total, axis=0)`, pero pandas-on-Spark no admite ese `axis`: dividimos columna a columna. Todas las Series salen
del mismo DataFrame, así que no hace falta `ops_on_diff_frames`.
</details>""")
nb.code('''
conteos = ventas_ps.pivot_table(index=["canal"], columns="metodo_pago", values="id_venta", aggfunc="count")
total = conteos.sum(axis=1)
porcentaje = conteos.copy()
for metodo in conteos.columns:                       # div(..., axis=0) no está soportado en pandas-on-Spark
    porcentaje[metodo] = (conteos[metodo] / total * 100).round(1)
print(porcentaje.sort_index())
print("Suma por fila:", porcentaje.sum(axis=1).round(0).sort_index().to_list())
''')

nb.md("Restauramos el modo ANSI de la sesión:")
nb.code(CODIGO_PS_FIN)

nb.md("""
## 12. Resumen

* `pyspark.pandas` = API de pandas ejecutada por Spark (antes Koalas). Útil para escalar código pandas.
* Lectura con `ps.read_*`; `to_pandas()` trae todo al driver.
* Índice por defecto `distributed-sequence`; mejor `index_col`. `sequence` no escala; `distributed` tiene saltos.
* `to_spark(index_col=...)` y `pandas_api(index_col=...)`; accesor `.spark`; `ps.sql`.
* Opciones: `compute.default_index_type`, `compute.ops_on_diff_frames`, `display.max_rows`; `ps.option_context`.
* `apply_batch`, `transform_batch` y `groupby().apply` aplican funciones de pandas por lotes; anota los tipos.
* En Spark 4, pandas API on Spark requiere desactivar ANSI (o `compute.fail_on_ansi_mode=False`).

**Siguiente:** `B19_ejercicios.ipynb`, `B19_guia_teorica.pdf` y `B19_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
