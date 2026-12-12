"""
Construye el notebook de ejercicios del Bloque 8 (lectura y escritura): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_salidas import CODIGO_SALIDA
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_08_lectura_escritura" / "B08_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((10, "_c0", "string", 20001)),
    "m2": h((5, 2, 3, 96)),
    "m3": h((160, 5)),
    "d1": h((15, ["canal", "metodo_pago"], 1304)),
    "d2": h((20, 0)),
    "s1": h((31, 1820, 2)),
    "s2": h((["id", "lote", "x", "y", "z"], 4, 3, 1)),
}

nb = Notebook()
nb.md("""
# Bloque 8 · Cuaderno de ejercicios: Lectura y escritura

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta la configuración y las utilidades.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B08_teoria_lectura_escritura`.

> 💡 Las comprobaciones exigen el **formato exacto** que pide cada enunciado.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('BLOQUE = "b08_ejercicios"\n' + CODIGO_SALIDA.strip())
nb.code('''
# 🧰 Utilidades de comprobación (no modificar)
import hashlib
from pyspark.sql import functions as F


def _huella(valor):
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, valor, esperado):
    if _huella(valor) == esperado:
        print(f"✅ ¡Ejercicio {ejercicio} correcto!")
    else:
        print(f"❌ Ejercicio {ejercicio}: todavía no. Revisa el formato pedido y las pistas.")
        print(f"   Tu valor (primeros caracteres): {repr(valor)[:120]}")


ventas = spark.read.option("header", True).option("inferSchema", True).csv(f"{RUTA_DATOS}/csv/ventas.csv")
print("Listo: ventas cargadas.")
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
ejercicio("m1", "🟡", "Leer sin opciones",
          """
Lee `ventas.csv` con `spark.read.csv(ruta)` **sin ninguna opción**. Calcula:

1. Número de columnas.
2. Nombre de la primera columna.
3. Tipo de la primera columna (como texto, por ejemplo `"int"`).
4. Número de filas.

Guarda `resultado_m1 = (n_columnas, nombre, tipo, filas)`. Explica después por qué hay una fila de más.
""",
          ["`df.columns`, `df.dtypes[0][1]` y `df.count()`.",
           "Sin `header`, ¿qué pasa con la línea de los nombres de columna?",
           "Sin `inferSchema`, ¿qué tipo tienen todas las columnas?"],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Modos de lectura",
          """
Crea este archivo y léelo con el esquema `"id INT, nombre STRING, edad INT"` y `header=True`:

```python
ruta = f"{RUTA_SALIDA}/personas.csv"
with open(ruta, "w", encoding="utf-8") as f:
    f.write("id,nombre,edad\\n1,Ana,30\\n2,Luis,xx\\n3,Eva\\n4,Juan,41,extra\\n5,Sara,25\\n")
```

Calcula:

1. Filas leídas en modo `PERMISSIVE` (añade al esquema `_corrupt_record STRING`).
2. Filas leídas en modo `DROPMALFORMED`.
3. Filas con `_corrupt_record` no nulo en `PERMISSIVE`.
4. Suma de `edad` en `PERMISSIVE` (nulos como 0).

Guarda `resultado_m2 = (n1, n2, n3, n4)`. **Cuenta con `len(df.collect())`, no con `count()`.**
""",
          ["`count()` puede no convertir las columnas y no detectar filas malas.",
           "Una fila con columnas de más o de menos también se considera corrupta.",
           "Suma en Python: `sum(r[\"edad\"] or 0 for r in filas)`."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Modos de escritura",
          """
En `f"{RUTA_SALIDA}/modos"`, ejecuta en orden:

1. Escribir `ventas.limit(100)` en Parquet sin indicar `mode`.
2. `append` de `ventas.limit(50)`.
3. `ignore` de `ventas.limit(30)`.
4. `append` de `ventas.limit(10)`.
5. Contar las filas (`antes`).
6. `overwrite` de `ventas.limit(5)` y contar otra vez (`despues`).

Guarda `resultado_m3 = (antes, despues)`.
""",
          ["El primer paso usa el modo por defecto: funciona porque la carpeta no existe.",
           "`ignore` no escribe nada si el destino ya existe.",
           "Si vuelves a ejecutar la celda, borra antes la carpeta: `shutil.rmtree(ruta, ignore_errors=True)`."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Particionar por dos columnas",
          """
Escribe `ventas` en Parquet en `f"{RUTA_SALIDA}/por_canal_pago"` particionadas por `canal` y `metodo_pago`
(modo overwrite). Calcula:

1. Número de carpetas **hoja** (las del segundo nivel).
2. Las dos últimas columnas del DataFrame al leer la carpeta raíz.
3. Filas de la carpeta `canal=web/metodo_pago=efectivo` leída directamente.

Guarda `resultado_d1 = (hojas, ultimas_columnas, filas_web_efectivo)` con `ultimas_columnas` como lista.
""",
          ["`[p for p in Path(ruta).glob(\"*/*\") if p.is_dir()]`.",
           "Las columnas de partición se añaden al final, en el orden de `partitionBy`.",
           "Ruta directa: `f\"{ruta}/canal=web/metodo_pago=efectivo\"`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "El esquema se aplica por posición",
          """
Lee `tiendas.csv` (con `header=True`) dos veces:

* `mal`: con el esquema `"nombre_tienda STRING, id_tienda INT, pais STRING, ciudad STRING, metros_cuadrados INT"`.
* `bien`: con las dos primeras columnas en el orden real del archivo.

Guarda `resultado_d2 = (nulos_mal, nulos_bien)` con el número de `id_tienda` nulos en cada DataFrame. Explica qué
valor quedó en `nombre_tienda` en `mal`.
""",
          ["Mira la cabecera del archivo: `id_tienda,nombre_tienda,...`.",
           "En CSV el esquema no se empareja por nombre con la cabecera.",
           "Un texto como `TiendaDatos Bogotá` no se puede convertir a INT: en PERMISSIVE queda `null`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Número de archivos (sin comprobación automática)

1. Escribe `ventas` en CSV con `repartition(3)`, con `coalesce(1)` y con `option("maxRecordsPerFile", 4000)`
   (después de `coalesce(1)`). Cuenta los archivos `.csv` de cada carpeta.
2. ¿Por qué `coalesce(1)` es mala idea con 500 GB?
3. ¿Coinciden tus números en Databricks y en local? ¿Por qué podrían no coincidir sin `repartition`?
""")
nb.code("# ✍️ Tu solución\n\n")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Overwrite estático frente a dinámico",
          """
1. Toma las ventas de **enero de 2025**, añade `dia = to_date(fecha_hora)` como texto y escríbelas en Parquet
   particionadas por `dia` en dos carpetas: `dinamico` y `estatico`.
2. Crea `correccion`: las filas de los días `2025-01-10` y `2025-01-20` con `cantidad = 0`.
3. Escribe `correccion` en `dinamico` con overwrite **dinámico** y en `estatico` con overwrite normal.

Guarda `resultado_s1 = (dias_dinamico, cantidad_total_dinamico, dias_estatico)`.
""",
          ["Opción de escritura: `.option(\"partitionOverwriteMode\", \"dynamic\")`.",
           "Un overwrite normal borra **toda** la carpeta antes de escribir.",
           "`spark.read.parquet(ruta).select(\"dia\").distinct().count()`."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Evolución de esquema con mergeSchema",
          """
Escribe tres lotes en subcarpetas de `f"{RUTA_SALIDA}/evol"`:

```python
spark.createDataFrame([(1, "a"), (2, "b")], "id INT, x STRING").write.mode("overwrite").parquet(f"{base}/lote=1")
spark.createDataFrame([(3, "c", 1.5)], "id INT, x STRING, y DOUBLE").write.mode("overwrite").parquet(f"{base}/lote=2")
spark.createDataFrame([(4, True)], "id INT, z BOOLEAN").write.mode("overwrite").parquet(f"{base}/lote=3")
```

Lee la carpeta `evol` **con** `mergeSchema` y guarda
`resultado_s2 = (columnas_ordenadas, filas, nulos_en_y, nulos_en_x)`.

Después lee sin `mergeSchema` varias veces: ¿siempre obtienes las mismas columnas?
""",
          ["`sorted(df.columns)`; `lote` aparece por el descubrimiento de particiones.",
           "Las filas de un lote sin la columna `y` tienen `y` nula.",
           "Sin `mergeSchema`, Spark toma el esquema de un archivo cualquiera."],
          "resultado_s2", ESPERADO["s2"])

nb.code('''
# 🧹 Limpieza: borramos lo que escribió este cuaderno
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("Carpeta de salidas eliminada:", not Path(RUTA_SALIDA).exists())
''')

nb.md("""
---
## 🏁 ¿Terminaste?

Si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B08_evaluacion.pdf`).
""")

nb.guardar(DESTINO)
