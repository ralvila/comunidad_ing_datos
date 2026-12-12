"""
Construye el notebook de ejercicios del Bloque 3 (Entorno de desarrollo): niveles medio, difícil y
súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_03_entorno_desarrollo" / "B03_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h({"spark.sql.shuffle.partitions": "R", "spark.executor.memory": "E", "spark.sql.session.timeZone": "R",
             "spark.driver.memory": "E", "spark.sql.autoBroadcastJoinThreshold": "R", "spark.executor.cores": "E",
             "spark.sql.ansi.enabled": "R", "spark.master": "E"}),
    "m2": h((1, 3, 20, "sc://localhost:15002")),
    "m3": h((20000, 60, 25, 9)),
    "d1": h([("Colombia", 1755), ("México", 1362), ("España", 1294), ("Argentina", 951), ("Chile", 690),
             ("Perú", 634)]),
    "d2": h([("tarjeta_debito", 1172), ("tarjeta_credito", 1142), ("transferencia", 1124), ("efectivo", 1105),
             ("billetera_digital", 1085)]),
    "s1": h((27, 29)),
    "s2": h([("clientes.csv", 500), ("productos.json", 60), ("spark_frases.txt", 25), ("tiendas.csv", 20),
             ("tiendas.xlsx", 20), ("ventas.csv", 20000), ("ventas.parquet", 20000)]),
}

nb = Notebook()
nb.md("""
# Bloque 3 · Cuaderno de ejercicios: Entorno de desarrollo

Este cuaderno es **solo para practicar**: trae ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y
🟣 **súper difícil**, con **pistas**, pero **sin soluciones**.

## Cómo trabajar

1. Ejecuta la celda de configuración y la celda de utilidades.
2. Escribe tu código en la celda **✍️ Tu solución**.
3. Abre las pistas **una por una** si te atascas.
4. Ejecuta la celda **✅ Comprobación**: te dirá si tu resultado es correcto, sin revelar la respuesta.
5. Si no logras un ejercicio, repasa `B03_teoria_entorno` o `B03_guia_teorica.pdf`.

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado.
""")
nb.md("""
## 📦 Librerías (ejecuta esta celda primero)

La lectura de Excel necesita `openpyxl`, que **no** viene instalado en el cómputo serverless de Databricks.
`%pip` reinicia Python, por eso va antes de la configuración. En tu computador instálalo una sola vez con
`pip install openpyxl`.
""")
nb.code("%pip install -q openpyxl")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib
import os
from pyspark.sql import functions as F


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")


ventas = (spark.read.option("header", True).option("inferSchema", True)
          .csv(f"{RUTA_DATOS}/csv/ventas.csv"))
print("Listo. RUTA_DATOS =", RUTA_DATOS)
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
ejercicio("m1", "🟡", "¿Estática o de tiempo de ejecución?",
          """
Clasifica cada propiedad como **de tiempo de ejecución** (`"R"`, se puede cambiar con `spark.conf.set`) o
**estática** (`"E"`, se fija al arrancar la aplicación). Usa exactamente estas claves y este orden:

```python
resultado_m1 = {"spark.sql.shuffle.partitions": "?", "spark.executor.memory": "?",
                "spark.sql.session.timeZone": "?", "spark.driver.memory": "?",
                "spark.sql.autoBroadcastJoinThreshold": "?", "spark.executor.cores": "?",
                "spark.sql.ansi.enabled": "?", "spark.master": "?"}
```

Si estás en Spark local, verifica tus respuestas con `spark.conf.isModifiable(clave)`.
""",
          ["Las propiedades que empiezan por `spark.sql.` suelen ser de tiempo de ejecución.",
           "Memoria y cores de driver y executors se reservan cuando arrancan los procesos: no pueden cambiar después.",
           "`spark.master` decide dónde corre la aplicación: ¿podría cambiar con la aplicación ya en marcha?"],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Builder y prioridad de configuración",
          """
Responde con una tupla `resultado_m2 = (a, b, c, d)`:

* `a`: cuántos hilos usa `master("local")` (entero).
* `b`: cuántos hilos usa `master("local[3]")` (entero).
* `c`: `spark-defaults.conf` dice `spark.sql.shuffle.partitions 100`, la aplicación se lanza con
  `spark-submit --conf spark.sql.shuffle.partitions=50` y el código hace
  `SparkSession.builder.config("spark.sql.shuffle.partitions", "20").getOrCreate()`. ¿Qué valor queda (entero)?
* `d`: la URL (texto) que pasarías a `SparkSession.builder.remote(...)` para conectarte a un servidor Spark
  Connect en tu propia máquina, en el puerto por defecto **15002**.
""",
          ["`local` sin corchetes significa un solo hilo; `local[N]`, N hilos.",
           "La configuración en el código tiene la mayor prioridad.",
           "Las URLs de Spark Connect usan el esquema `sc://` seguido de `host:puerto`. Tu máquina es `localhost`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Conoce los datasets",
          """
Lee los archivos del curso y calcula, **con Spark**:

1. Filas de `csv/ventas.csv`.
2. Filas de `json/productos.json`.
3. Líneas de `texto/spark_frases.txt`.
4. Número de **columnas** de `csv/clientes.csv` (con encabezado).

Guarda una tupla de enteros: `resultado_m3 = (filas_ventas, filas_productos, lineas_frases, columnas_clientes)`.
""",
          ["Cada formato tiene su lector: `spark.read.csv`, `spark.read.json`, `spark.read.text`.",
           "Para el CSV necesitas `option(\"header\", True)`; si no, la primera fila se cuenta como dato.",
           "`count()` da las filas y `len(df.columns)` las columnas."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Excel + Spark",
          """
Las tiendas solo vienen en Excel para el área comercial. Usando **`excel/tiendas.xlsx`** (no el CSV):

1. Léelo con pandas y conviértelo en DataFrame de Spark.
2. Únelo con las ventas del canal `"tienda"` por `id_tienda`.
3. Cuenta las ventas por `pais` de la tienda.

Guarda `resultado_d1` como lista de tuplas `(pais, ventas)` ordenada por ventas descendente y país ascendente.
""",
          ["`pandas.read_excel(ruta)` necesita la librería `openpyxl`. Si falta: `%pip install openpyxl` al inicio.",
           "`spark.createDataFrame(pdf)` convierte un DataFrame de pandas en uno de Spark.",
           "Filtra `canal == \"tienda\"`, haz `join(tiendas, \"id_tienda\")`, agrupa por `pais` y ordena con "
           "`orderBy(F.desc(\"count\"), \"pais\")`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "SQL directo sobre archivos",
          """
Sin crear vistas ni leer el archivo con `spark.read`, usa **solo `spark.sql`** con la sintaxis
``parquet.`ruta` `` para contar las ventas con `cantidad >= 3` por `metodo_pago`.

Guarda `resultado_d2` como lista de tuplas `(metodo_pago, ventas)` ordenada por ventas descendente y
método ascendente.
""",
          ["La ruta va entre comillas invertidas: ``FROM parquet.`/ruta/al/archivo.parquet` ``.",
           "Usa un f-string de Python para insertar `RUTA_DATOS` en la consulta.",
           "`GROUP BY metodo_pago ORDER BY ventas DESC, metodo_pago`. Convierte las filas con `tuple(r)`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Diario de configuración (sin comprobación automática)

1. Lee `spark.sql.shuffle.partitions`, cámbiala a `16`, agrupa `ventas` por `canal` y cuenta cuántas
   particiones tiene el resultado (con `F.spark_partition_id()`).
2. ¿El número coincide con 16? Si no coincide, ¿qué mecanismo lo cambió?
3. Restaura el valor original.
4. Intenta `spark.conf.set("spark.executor.memory", "2g")`. ¿Qué pasa en tu entorno y por qué?

Responde en Markdown.
""")
nb.md("""<details><summary>💡 Pista 1</summary>

Guarda el valor original en una variable antes de cambiarlo. En serverless el valor puede ser `auto`.

</details>

<details><summary>💡 Pista 2</summary>

AQE combina particiones pequeñas después de un shuffle. `spark.executor.memory` es estática: en Spark local
puede aceptarse sin efecto o fallar según la versión; en serverless no está disponible.

</details>
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "La zona horaria cambia el resultado",
          """
Las fechas de `ventas.csv` están registradas en **UTC**. El equipo de Bogotá quiere saber cuántas ventas hubo
el **1 de enero de 2025** en su hora local.

1. Fija `spark.sql.session.timeZone` en `"UTC"` (para que todos obtengan el mismo resultado).
2. Cuenta las ventas cuya fecha (en UTC) es `2025-01-01`.
3. Convierte `fecha_hora` a hora de Bogotá con `F.from_utc_timestamp(..., "America/Bogota")` y cuenta las ventas
   cuya fecha local es `2025-01-01`.
4. Restaura la zona horaria original de la sesión.

Guarda: `resultado_s1 = (ventas_dia_utc, ventas_dia_bogota)`.

Explica en Markdown por qué los números son distintos.
""",
          ["`F.to_date(col)` toma solo la fecha de un timestamp.",
           "Bogotá está en UTC-5: una venta a las 02:00 UTC del 2 de enero fue el 1 de enero a las 21:00 en Bogotá.",
           "Filtra con `F.to_date(...) == \"2025-01-01\"` y usa `count()` en cada caso."],
          "resultado_s1", ESPERADO["s1"])
nb.md("✍️ **Tu explicación (S1):** ")

ejercicio("s2", "🟣", "Un lector universal",
          """
Escribe una función `leer(ruta)` que reciba la ruta de cualquier archivo del curso y devuelva un DataFrame de
Spark, eligiendo el lector según la **extensión**:

| Extensión | Lector |
|---|---|
| `.csv` | CSV con encabezado e `inferSchema` |
| `.json` | JSON Lines |
| `.parquet` | Parquet |
| `.txt` | Texto |
| `.xlsx` | pandas + `createDataFrame` |

Si la extensión no es ninguna de esas, la función debe lanzar `ValueError`.

Después recorre **todas** las subcarpetas de `RUTA_DATOS` (ignora `README.md` y la carpeta `_salidas`, donde
escriben los ejercicios de otros bloques) y construye `resultado_s2`: una
lista de tuplas `(nombre_archivo, filas)` **ordenada por nombre de archivo**.
""",
          ["`os.walk(RUTA_DATOS)` recorre carpetas y archivos (funciona también con `/Volumes/...` en Databricks).",
           "`os.path.splitext(nombre)[1]` devuelve la extensión con el punto, por ejemplo `.csv`.",
           "Ojo: en Databricks, Spark puede escribir archivos ocultos; filtra solo las extensiones conocidas y "
           "omite `README.md`. Ordena con `sorted(...)`.",
           "Para saltarte `_salidas` con `os.walk`, modifica la lista de carpetas en el sitio: "
           "`dirs[:] = [d for d in dirs if not d.startswith(\"_\")]`."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

* Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B03_evaluacion.pdf`).
* Comparte tus respuestas de D3 y S1 con tu instructor.
""")

nb.guardar(DESTINO)
