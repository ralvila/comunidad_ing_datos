"""
Construye el cuaderno de ejercicios del Bloque 8 (Lakeflow Connect, JDBC y APIs REST): niveles medio, difícil y
súper difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B08
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_08_lakeflow_connect" / "B08_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b08.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (5, 20, 7670),
    'm2': (3, 20, 6),
    'm3': ('id < 333 or id is null', 'id >= 333 AND id < 666', 'id >= 666'),
    'd1': (100001, 101707, (427, 427, 427, 426)),
    'd2': (4, (0.01, 0.02, 0.04)),
    's1': (6, 1707, 101707),
    's2': ('L', 'A', 'F', 'U', 'K', 'J', 'L'),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 8 · Cuaderno de ejercicios: Lakeflow Connect, JDBC y APIs REST

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**.

1. Ejecuta las celdas de preparación (definen las APIs simuladas `api_tiendas()`, `api_pedidos()` y `ApiInestable`).
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B08_teoria_lakeflow_connect`.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B08)
nb.code('TA = tabla("b08e_pedidos_api")\nspark.sql(f"DROP TABLE IF EXISTS {TA}")\nprint(TA)')
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Recorrer todas las páginas", """
Llama a `api_tiendas(pagina, tamano=4)` empezando en la página 1 y siguiendo `next_page` hasta que sea `None`.

Guarda `resultado_m1 = (llamadas, tiendas_recibidas, suma_de_metros_cuadrados)`.
""", ["Un bucle `while pagina:` con `pagina = resp[\"next_page\"]`.",
      "Acumula `resp[\"data\"]` en una lista."],
                   "resultado_m1", ESPERADO["m1"])

cuaderno.ejercicio("m2", "🟡", "Aterrizar la respuesta cruda", """
Repite la descarga con `tamano=7`, pero guarda **cada página** como un archivo JSON Lines en
`f"{RUTA_SALIDA}/ej_tiendas/pagina_NNN.json"`. Después lee la carpeta con Spark.

Guarda `resultado_m2 = (archivos, filas_leidas, paises_distintos)`.
""", ["`json.dumps(registro, ensure_ascii=False)` por línea, unidas con `\"\\\\n\"`.",
      "`Path(carpeta).mkdir(parents=True, exist_ok=True)` antes de escribir.",
      "`spark.read.json(carpeta)` y `F.col(\"_metadata.file_name\")` o `len(list(Path(carpeta).glob(\"*.json\")))`."],
                   "resultado_m2", ESPERADO["m2"])

cuaderno.ejercicio("m3", "🟡", "Los rangos de una lectura JDBC", """
Escribe `rangos_jdbc(columna, inferior, superior, n)` que devuelva las cláusulas `WHERE` que genera Spark para una
lectura JDBC en paralelo (mira la sección 6 de la teoría):

* `paso = superior // n - inferior // n`;
* la primera: `"<col> < <v> or <col> is null"`; las del medio: `"<col> >= <a> AND <col> < <b>"`; la última:
  `"<col> >= <a>"`.

Guarda `resultado_m3 = tuple(rangos_jdbc("id", 0, 1000, 3))`.
""", ["Lleva un valor `actual` que empieza en `inferior` y suma `paso` en cada vuelta.",
      "Primera partición: sin límite inferior. Última: sin límite superior."],
                   "resultado_m3", ESPERADO["m3"])

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "Límites realistas", """
Simula la tabla de la base de datos con `pedidos_bd = spark.createDataFrame(api_pedidos(0, 10_000)["data"])`.
Calcula el mínimo y el máximo de `id_pedido` y usa `inferior = mínimo`, `superior = máximo + 1` y `n = 4` con tu
`rangos_jdbc`. Cuenta cuántas filas caen en cada partición.

Guarda `resultado_d1 = (minimo, maximo, tupla_de_filas_por_particion)`.
""", ["`pedidos_bd.agg(F.min(\"id_pedido\"), F.max(\"id_pedido\")).first()`.",
      "`pedidos_bd.filter(clausula).count()` para cada cláusula."],
                   "resultado_d1", ESPERADO["d1"])

cuaderno.ejercicio("d2", "🔴", "Reintentos con espera exponencial", """
Escribe `con_reintentos(funcion, intentos, espera)` que llame a `funcion()` y, si lanza `ConnectionError`, espere
`espera` segundos (que se **duplica** en cada fallo) y lo vuelva a intentar, hasta `intentos` veces. Debe devolver
`(respuesta, intentos_usados, tupla_de_esperas)`.

Pruébala con `ApiInestable(fallos=3).get`, `intentos=5` y `espera=0.01`.

Guarda `resultado_d2 = (intentos_usados, tupla_de_esperas)`.
""", ["Guarda cada espera en una lista antes de `time.sleep(espera)` y de duplicarla.",
      "Si se agotan los intentos, vuelve a lanzar la excepción (`raise`)."],
                   "resultado_d2", ESPERADO["d2"])

nb.md("""
---
## 🔴 Ejercicio D3 · Preguntas de razonamiento (sin comprobación automática)

1. ¿Qué piezas componen un conector de base de datos de Lakeflow Connect y para qué sirve cada una?
2. ¿Por qué `lowerBound` y `upperBound` no filtran filas? ¿Qué pasa con las filas fuera del rango?
3. ¿Dónde guardarías el *token* de una API y cómo lo leerías en el notebook?
4. ¿En qué se diferencia una consulta con Lakehouse Federation de una ingesta con JDBC?
""")
nb.md("✍️ **Tus respuestas (D3):**\n\n1. \n2. \n3. \n4. ")

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Ingesta incremental con cursor", """
Escribe una ingesta que traiga **todos** los pedidos de `api_pedidos(desde_id, limite=300)` a la tabla `TA`,
llamando a la API mientras devuelva datos y calculando el cursor inicial desde la propia tabla (`MAX(id_pedido)`, o 0
si no existe). Cada página se añade a `TA` en modo `append`. Después ejecútala **otra vez** (no debe traer nada).

Guarda `resultado_s1 = (llamadas_con_datos_en_la_primera_ejecucion, filas_en_TA, ultimo_id)`.
""", ["`spark.catalog.tableExists(TA)` te dice si ya existe la tabla.",
      "`spark.createDataFrame(datos).write.mode(\"append\").saveAsTable(TA)`.",
      "La segunda ejecución debe hacer una sola llamada (vacía) y no escribir."],
                   "resultado_s1", ESPERADO["s1"])

cuaderno.ejercicio("s2", "🟣", "Elige el método de ingesta", """
Para cada escenario, elige la opción adecuada:

* `"A"` Auto Loader · `"L"` Lakeflow Connect (conector gestionado) · `"J"` JDBC en un notebook con un Job ·
  `"F"` Lakehouse Federation · `"U"` subida de archivos · `"K"` Structured Streaming desde Kafka

1. Sincronizar cada hora los objetos de **Salesforce** en el *lakehouse*.
2. Llegan **millones de archivos JSON** al día a un bucket de S3.
3. Un analista quiere **consultar una vez** una tabla de PostgreSQL **sin copiarla**.
4. Te envían por correo un **Excel** de presupuestos que se carga **una sola vez**.
5. Los clics de la web se publican en un **tema de Kafka**.
6. Una base de datos interna **sin conector gestionado**; basta una extracción nocturna de una tabla pequeña.
7. Replicar **inserciones, actualizaciones y borrados** de un **SQL Server** de producción casi en tiempo real.

Guarda `resultado_s2` como una tupla de 7 letras en el orden de los escenarios.
""", ["Regla práctica: conector gestionado primero; Auto Loader para archivos; código propio como último recurso.",
      "Federación = consultar sin copiar.",
      "El CDC de bases de datos con conector es trabajo del gateway de Lakeflow Connect."],
                   "resultado_s2", ESPERADO["s2"])

nb.md("""
---
## 🏁 ¿Terminaste?

Borra la tabla y la carpeta de práctica y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B08_evaluacion.pdf`).
""")
nb.code('''
spark.sql(f"DROP TABLE IF EXISTS {TA}")
shutil.rmtree(RUTA_SALIDA, ignore_errors=True)
print("🧹 Tabla y carpeta de práctica eliminadas")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
