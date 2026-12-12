"""Construye la guía teórica en PDF del Bloque 19 (Pandas API on Spark)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from figuras_bloque_19 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_19_pandas_api_spark" / "B19_guia_teorica.pdf"
PSDOC = "https://spark.apache.org/docs/latest/api/python/"
UG = PSDOC + "user_guide/pandas_on_spark/"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731

el = []
el += portada("Bloque 19<br/>Pandas API on Spark", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B19_teoria_pandas_api_spark</b>. Aprenderás a usar la API de pandas sobre datos "
            "distribuidos con pyspark.pandas" + L("Pandas API on Spark User Guide", UG + "index.html") + "."))

el.append(P("1. Qué es y cuándo usarla", "h1"))
el.append(P("pyspark.pandas (antes Koalas, en Spark desde la 3.2) ofrece la API de pandas y traduce cada operación a un "
            "plan de Spark. Sirve para escalar código pandas existente con cambios mínimos."))
el.append(codigo('''
import pyspark.pandas as ps
psdf = ps.read_parquet("/Volumes/.../ventas.parquet", index_col="id_venta")
psdf["importe"] = psdf.cantidad * psdf.precio_unitario * (1 - psdf.descuento)
psdf.groupby("canal").agg({"importe": ["count", "sum"]}).sort_index()
'''))
el += tabla(["", "pandas", "pandas-on-Spark", "Spark DataFrame"], [
    ["Ejecución", "Una máquina", "Distribuida", "Distribuida"],
    ["Índice", "Sí", "Sí (con coste)", "No"],
    ["Orden de filas", "Garantizado", "No sin ordenar", "No sin ordenar"],
    ["API", "pandas", "pandas (casi toda)", "PySpark"],
], anchos=[1.3, 1.4, 1.7, 1.6])
el.append(caja("nota", "Spark 4 activa ANSI por defecto y pandas API on Spark falla con PANDAS_API_ON_SPARK_FAIL_ON_ANSI_MODE: "
                       "desactiva spark.sql.ansi.enabled en la sesión o usa la opción compute.fail_on_ansi_mode=False."))

el.append(SALTO())
el.append(P("2. El índice", "h1"))
el.append(figura(fig["indices"], "Figura 1. Tipos de índice por defecto (compute.default_index_type).", 15))
el.append(P("Si no indicas index_col, Spark genera un índice. distributed-sequence es el valor por defecto; sequence "
            "no escala; distributed es barato pero no consecutivo" + L("Default index type", UG + "options.html#default-index-type") + "."))
el.append(caja("bien", "Usa una columna existente como índice: ps.read_parquet(ruta, index_col=\"id\") o "
                       "sdf.pandas_api(index_col=\"id\")."))

el.append(SALTO())
el.append(P("3. Conversiones", "h1"))
el.append(figura(fig["conversiones"], "Figura 2. Conversiones entre pandas, pandas-on-Spark y Spark DataFrame.", 15))
el += tabla(["Desde → hacia", "Método"], [
    ["pandas → pandas-on-Spark", "ps.from_pandas(pdf) o ps.DataFrame(pdf)"],
    ["pandas-on-Spark → pandas", "psdf.to_pandas() (todo al driver)"],
    ["pandas-on-Spark → Spark", "psdf.to_spark(index_col=\"id\")"],
    ["Spark → pandas-on-Spark", "sdf.pandas_api(index_col=\"id\")"],
], anchos=[2.4, 3.6])
el.append(P("El accesor psdf.spark da acceso a frame(), explain(), repartition(), hint(); ps.sql ejecuta SQL sobre "
            "DataFrames: ps.sql(\"SELECT ... FROM {v}\", v=psdf)" + L("pandas and PySpark", UG + "pandas_pyspark.html") + "."))

el.append(SALTO())
el.append(P("4. Opciones", "h1"))
el += tabla(["Opción", "Para qué", "Por defecto"], [
    ["compute.default_index_type", "Índice generado", "distributed-sequence"],
    ["compute.ops_on_diff_frames", "Operar DataFrames distintos (join interno)", "True en Spark 4, False en 3.5"],
    ["display.max_rows", "Filas mostradas", "1000"],
    ["compute.fail_on_ansi_mode", "Fallar con ANSI activo", "True"],
    ["plotting.backend", "Motor de gráficos", "plotly"],
], anchos=[2.3, 2.5, 1.2])
el.append(codigo('''
ps.get_option("compute.default_index_type")
with ps.option_context("compute.ops_on_diff_frames", False):
    ...                                   # solo dentro del bloque
'''))
el.append(P("Las opciones se manejan con get_option, set_option, reset_option y option_context" +
            L("Options and settings", UG + "options.html") + "."))

el.append(SALTO())
el.append(P("5. Diferencias y funciones por lotes", "h1"))
el += lista([
    "Algunas funciones no están implementadas: por ejemplo, .agg([...]) sobre una Series agrupada o div(..., axis=0).",
    "pivot_table exige index como lista.",
    "to_pandas(), to_numpy() y values traen todo al driver.",
    "Sin sort_values/sort_index el orden no está garantizado.",
])
el += tabla(["Método", "Uso"], [
    ["psdf.pandas_on_spark.apply_batch(f)", "f recibe y devuelve un pandas.DataFrame por lote"],
    ["psdf.pandas_on_spark.transform_batch(f)", "Igual, pero con el mismo número de filas"],
    ["psdf.groupby(k).apply(f)", "f recibe cada grupo completo"],
], anchos=[2.8, 3.2])
el.append(caja("examen", "Anota el tipo de retorno (-> ps.DataFrame[...] o ps.Series[float]) para evitar que Spark "
                         "infiera el esquema ejecutando la función sobre una muestra" +
               L("Transform and apply a function", UG + "transform_apply.html") + "."))
el.append(caja("mal", "iterrows o bucles fila a fila: anulan la ejecución distribuida."))

el.append(PageBreak())
el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Índice", "Index", "Etiquetas de las filas en pandas"],
    ["Índice por defecto", "Default index", "Índice que Spark genera si no indicas uno"],
    ["Tabla dinámica", "Pivot table", "Resumen con filas y columnas agrupadas"],
    ["Por lotes", "Batch", "La función recibe un trozo de los datos"],
    ["Accesor", "Accessor", "Espacio de métodos: .str, .dt, .spark"],
], anchos=[1.9, 1.9, 2.2])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Apache Spark. <i>Pandas API on Spark User Guide</i>. <link href='" + UG + "index.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>Supported pandas API</i>. <link href='" + UG + "supported_pandas_api.html' color='#257de0'>spark.apache.org</link>",
    "Apache Spark. <i>pyspark.pandas API reference</i>. <link href='" + PSDOC + "reference/pyspark.pandas/index.html' color='#257de0'>spark.apache.org</link>",
    "Databricks. <i>Pandas API on Spark</i>. <link href='https://docs.databricks.com/aws/en/pandas/pandas-on-spark' color='#257de0'>docs.databricks.com</link>",
])

construir(DESTINO, el, "Bloque 19 - Pandas API on Spark", "Bloque 19 · Pandas API on Spark")
