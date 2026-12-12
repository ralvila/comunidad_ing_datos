"""
Construye el notebook de ejercicios del Bloque 20 (desarrollo en Databricks): niveles medio, difícil y súper difícil,
con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
import hashlib
from pathlib import Path

from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from codigo_databricks import CODIGO_B20, CODIGO_DELTA_LOCAL
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_20_desarrollo_databricks" / "B20_ejercicios.ipynb"


def h(valor) -> str:
    return hashlib.sha256(repr(valor).encode("utf-8")).hexdigest()[:16]


ESPERADO = {
    "m1": h((("workspace", "curso_spark", "ventas"), ("workspace", "bronce", "ventas"), ("main", "bronce", "ventas"),
             ("mi-catalogo", "plata", "clientes"))),
    "m2": h((1892, "error", "error", 6682)),
    "m3": h((243, 137, 2)),
    "d1": h((290, 243, 47)),
    "d2": h((261, 10, 18)),
    "s1": h((True, 11, 261)),
    "s2": h((36, 58, 58, 82)),
}
SETUP = r'''
# 🧰 Datos de los ejercicios (no modificar)
NOMBRES = ["ventas", "bronce.ventas", "main.bronce.ventas", "`mi-catalogo`.plata.clientes"]
PARAMETROS = [{"canal": "app", "minimo": "3"}, {"canal": "tv", "minimo": "1"},
              {"canal": "tienda", "minimo": "x"}, {"canal": "web"}]
DIAS = ["2024-03-05", "2024-03-06", "2024-03-05", "2024-03-07"]
print("Listo: NOMBRES, PARAMETROS, DIAS")
'''

nb = Notebook()
nb.md("""
# Bloque 20 · Cuaderno de ejercicios: desarrollo en Databricks

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (en local, la de Delta Lake va primero).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B20_teoria_desarrollo_databricks`.

> 💡 Los ejercicios M3 a S1 trabajan sobre la **misma tabla Delta** (`tabla("b20e_app")`) y dependen del orden: si te
> equivocas, vuelve a ejecutar desde M3. Usa siempre `tabla("nombre")` para que el nombre funcione en Databricks y en
> local.
""")
nb.code(CODIGO_DELTA_LOCAL)
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(CODIGO_B20)
nb.code(SETUP)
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
ejercicio("m1", "🟡", "Nombres de Unity Catalog",
          """
Escribe `partes_uc(nombre)` que devuelva la tupla `(catalogo, esquema, tabla)` de un nombre de 1, 2 o 3 partes,
completando con el catálogo `workspace` y el esquema `curso_spark`. Quita las comillas invertidas (`` ` ``) de los
identificadores. Aplícala a `NOMBRES`.

Guarda `resultado_m1` como tupla de tuplas.
""",
          ["`nombre.split(\".\")` y `p.strip(\"`\")`.",
           "Completa por la izquierda: con 1 parte faltan catálogo y esquema; con 2, solo el catálogo.",
           "Devuelve tuplas, no listas."],
          "resultado_m1", ESPERADO["m1"])

ejercicio("m2", "🟡", "Parámetros de un Job",
          """
Los parámetros de un Job llegan como **texto**. Escribe `procesar(params)` que reciba un diccionario como los de
`PARAMETROS` y:

* use `canal = "web"` y `minimo = "1"` si faltan;
* devuelva `"error"` si `minimo` no es un entero o el canal no es `web`, `app` o `tienda`;
* si todo está bien, devuelva el número de ventas del canal con `cantidad >= minimo`.

Guarda `resultado_m2` como tupla con el resultado de cada elemento de `PARAMETROS`.
""",
          ["`params.get(\"minimo\", \"1\")`.",
           "`int(\"x\")` lanza `ValueError`.",
           "Valida antes de tocar Spark."],
          "resultado_m2", ESPERADO["m2"])

ejercicio("m3", "🟡", "Primera tabla Delta",
          """
1. Crea la tabla Delta `TM = tabla("b20e_app")` con las ventas del canal `app` anteriores a `'2024-02'`
   (modo `overwrite`).
2. Pon `descuento = 0` en las ventas pagadas en `efectivo` (`UPDATE`).
3. Borra las ventas con `cantidad >= 4` (`DELETE`).

Guarda `resultado_m3 = (filas, filas_con_descuento_0, operaciones_UPDATE_o_DELETE_en_el_historial)`.
""",
          ["`df.write.format(\"delta\").mode(\"overwrite\").saveAsTable(TM)`.",
           "`spark.sql(f\"UPDATE {TM} SET ... WHERE ...\")`.",
           "`spark.sql(f\"DESCRIBE HISTORY {TM}\")` y filtra `operation` con `isin(\"UPDATE\", \"DELETE\")`."],
          "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
ejercicio("d1", "🔴", "Time travel",
          """
Compara la versión 0 de `TM` con la actual. Guarda `resultado_d1 = (filas_v0, filas_actual, ids_borrados)`, donde
`ids_borrados` es cuántos `id_venta` de la versión 0 ya no están en la actual.
""",
          ["`spark.read.option(\"versionAsOf\", 0).table(TM)`.",
           "`exceptAll` sobre la columna `id_venta`.",
           "También vale `SELECT ... FROM tabla VERSION AS OF 0`."],
          "resultado_d1", ESPERADO["d1"])

ejercicio("d2", "🔴", "MERGE (upsert)",
          """
Prepara los cambios:

* las **10** ventas de `TM` con menor `id_venta`, con `cantidad + 100`;
* las ventas del canal `app` con `fecha_hora` entre `'2024-02-01'` (incluida) y `'2024-02-03'` (excluida).

Haz un `MERGE` en `TM` por `id_venta`: si existe, actualiza `cantidad`; si no, inserta la fila completa.

Guarda `resultado_d2 = (filas_tras_merge, filas_con_cantidad_mayor_que_100, filas_insertadas)`.
""",
          ["`orderBy(\"id_venta\").limit(10)` y `unionByName`.",
           "Registra los cambios con `createOrReplaceTempView` para usarlos en SQL.",
           "`WHEN MATCHED THEN UPDATE SET t.cantidad = c.cantidad WHEN NOT MATCHED THEN INSERT *`."],
          "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. ¿Qué diferencia hay entre `%run ./utilidades` y `dbutils.notebook.run("./utilidades", 60, {})`?
2. Un Job nocturno corre en un clúster all-purpose que nadie apaga. ¿Qué cambiarías y por qué?
3. Borras una tabla **externa** de Unity Catalog con `DROP TABLE`. ¿Qué pasa con sus archivos? ¿Y si fuera gestionada?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. ")

nb.md("# 🟣 Nivel súper difícil")
ejercicio("s1", "🟣", "Esquema obligatorio y evolución",
          """
Toma las 3 filas de `TM` con menor `id_venta` y añádeles la columna `origen = "manual"`.

1. Intenta añadirlas a `TM` en modo `append` **sin** opciones → `fallo` = `True` si lanza una excepción.
2. Añádelas con `mergeSchema`.

Guarda `resultado_s1 = (fallo, numero_de_columnas, filas_con_origen_nulo)`.
""",
          ["Envuelve la primera escritura en `try/except Exception`.",
           "`.option(\"mergeSchema\", \"true\")`.",
           "Las filas antiguas quedan con `origen` nulo."],
          "resultado_s1", ESPERADO["s1"])

ejercicio("s2", "🟣", "Carga idempotente",
          """
Escribe `cargar_dia(fecha)` que escriba en la tabla Delta `tabla("b20e_diarias")` las ventas de ese día (con una
columna `dia` de tipo fecha) **sustituyendo** solo ese día si ya existía, y devuelva el número total de filas de la
tabla. Borra la tabla antes de empezar y aplícala, en orden, a `DIAS`.

Guarda `resultado_s2` como tupla con el conteo tras cada carga.
""",
          ["`F.to_date(\"fecha_hora\") == F.lit(fecha)`.",
           "`mode(\"overwrite\").option(\"replaceWhere\", f\"dia = DATE'{fecha}'\")`.",
           "Si un día se repite, el total no debe crecer."],
          "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Borra las tablas de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B20_evaluacion.pdf`).
""")
nb.code('''
for t in ["b20e_app", "b20e_diarias"]:
    spark.sql(f"DROP TABLE IF EXISTS {tabla(t)}")
print("Tablas de práctica eliminadas")
''')

nb.guardar(DESTINO)
