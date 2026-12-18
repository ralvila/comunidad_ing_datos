"""Construye la guía teórica en PDF del Bloque 7 (Auto Loader)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_07 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_07_auto_loader" / "B07_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731
AL = DBX + "ingestion/cloud-object-storage/auto-loader/"

el = []
el += portada("Bloque 7<br/>Auto Loader", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B07_teoria_auto_loader</b>. Auto Loader es la forma recomendada por Databricks "
            "para ingerir archivos de forma incremental, y una de las piezas más preguntadas de la sección 2 del "
            "examen (Data Ingestion and Loading, 21 %)."))

el.append(P("1. Qué es Auto Loader", "h1"))
el.append(figura(fig["arquitectura"], "Figura 1. Auto Loader descubre archivos nuevos, guarda el esquema y el "
                                      "progreso, y escribe en Delta.", 16))
el.append(P("Es una fuente de Structured Streaming, <b>format(\"cloudFiles\")</b>, que procesa solo los archivos "
            "nuevos de una carpeta, con garantía exactly-once y escalable a miles de millones de archivos" +
            L("What is Auto Loader?", AL) + "."))
el.append(codigo('''
(spark.readStream.format("cloudFiles")
      .option("cloudFiles.format", "json")
      .option("cloudFiles.schemaLocation", "/Volumes/.../esquemas/pedidos")
      .option("cloudFiles.inferColumnTypes", "true")
      .load("/Volumes/.../entrada/pedidos")
 .writeStream
      .option("checkpointLocation", "/Volumes/.../checkpoints/pedidos")
      .option("mergeSchema", "true")
      .trigger(availableNow=True)
      .toTable("pedidos_bronce"))
'''))

el.append(SALTO())
el.append(P("2. Inferencia del esquema", "h1"))
el += lista([
    "La primera vez lee una muestra (hasta 50 GB o 1.000 archivos), infiere el esquema y lo guarda en "
    "cloudFiles.schemaLocation/_schemas.",
    "JSON, CSV y XML: todo STRING (incluso campos anidados) salvo cloudFiles.inferColumnTypes = true.",
    "Parquet, Avro y ORC: los tipos del archivo.",
    "cloudFiles.schemaHints fija algunas columnas: 'monto STRING, fecha DATE'.",
    "Añade automáticamente la columna _rescued_data" + L("Schema inference and evolution", AL + "schema") + ".",
])

el.append(P("3. Evolución del esquema", "h1"))
el.append(figura(fig["evolucion"], "Figura 2. Modos de cloudFiles.schemaEvolutionMode.", 16))
el += tabla(["Modo", "Al aparecer una columna nueva"], [
    ["addNewColumns (por defecto)", "Falla con UnknownFieldException tras actualizar el esquema; al reiniciar sigue"],
    ["rescue", "No falla ni evoluciona; los datos nuevos van a _rescued_data"],
    ["failOnNewColumns", "Falla y no actualiza el esquema"],
    ["none (si das el esquema)", "Ignora las columnas nuevas"],
], anchos=[2.2, 3.8])
el.append(caja("examen", "addNewColumns hace fallar la consulta a propósito: el reinicio aplica el nuevo esquema. "
                         "En producción lo automatizan los reintentos de un Job o los pipelines declarativos. Para "
                         "escribir la columna nueva en Delta hace falta mergeSchema en el writeStream."))

el.append(SALTO())
el.append(P("4. Opciones y descubrimiento de archivos", "h1"))
el += tabla(["Opción", "Para qué"], [
    ["cloudFiles.maxFilesPerTrigger / maxBytesPerTrigger", "Tamaño de cada micro-lote"],
    ["cloudFiles.includeExistingFiles", "Procesar los archivos que ya estaban (true por defecto)"],
    ["pathGlobFilter", "Filtrar por nombre"],
    ["cloudFiles.cleanSource", "Mover o borrar los archivos procesados"],
    ["cloudFiles.useManagedFileEvents", "Usar eventos de archivo de Unity Catalog"],
], anchos=[3.0, 3.0])
el += lista([
    "<b>Listado de carpetas</b> (por defecto): sencillo, sin configuración.",
    "<b>Eventos de archivo</b>: la nube notifica cada archivo nuevo; escala mejor con volúmenes enormes" +
    L("File detection modes", AL + "file-detection-modes") + ".",
])

el.append(P("5. Auto Loader en SQL", "h1"))
el.append(codigo('''
CREATE OR REFRESH STREAMING TABLE pedidos_bronce AS
SELECT *, _metadata.file_name AS archivo_origen
FROM STREAM read_files('/Volumes/.../landing/pedidos/', format => 'json');
'''))
el.append(P("STREAM read_files es Auto Loader por debajo. La streaming table gestiona su checkpoint y su esquema" +
            L("Streaming tables", DBX + "tables/streaming") + "; se usa en pipelines declarativos (Bloque 14) y en "
            "Databricks SQL."))

el.append(SALTO())
el.append(P("6. Auto Loader frente a COPY INTO", "h1"))
el += tabla(["", "COPY INTO", "Auto Loader"], [
    ["Interfaz", "Comando SQL", "cloudFiles o STREAM read_files"],
    ["Escala", "Miles de archivos", "Millones o más"],
    ["Registro de archivos", "Metadatos de la tabla", "Checkpoint (RocksDB)"],
    ["Esquema", "mergeSchema", "Inferencia, hints, evolución, rescate"],
    ["Latencia", "Por lotes", "Por lotes o casi tiempo real"],
], anchos=[1.6, 2.2, 2.2])

el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "schemaLocation y checkpoint propios por flujo · inferColumnTypes o schemaHints · mergeSchema "
                       "si aceptas evolución · _metadata.file_name y _rescued_data en bronce."))
el.append(caja("mal", "Borrar el esquema o el checkpoint para arreglar fallos · COPY INTO para millones de archivos · "
                      "ignorar _rescued_data."))

el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Cargador automático", "Auto Loader", "Fuente cloudFiles"],
    ["Ubicación del esquema", "Schema location", "Donde se guarda el esquema inferido"],
    ["Evolución del esquema", "Schema evolution", "Aceptar columnas nuevas"],
    ["Pistas de esquema", "Schema hints", "Tipos fijados"],
    ["Eventos de archivo", "File events", "Notificaciones de archivos nuevos"],
    ["Listado de carpetas", "Directory listing", "Modo de descubrimiento por defecto"],
], anchos=[2.0, 1.8, 2.2])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>What is Auto Loader?</i> " + LK("docs.databricks.com", AL),
    "Databricks. <i>Configure schema inference and evolution in Auto Loader</i>. " +
    LK("docs.databricks.com", AL + "schema"),
    "Databricks. <i>Auto Loader options</i>. " + LK("docs.databricks.com", AL + "options"),
    "Databricks. <i>Streaming tables</i>. " + LK("docs.databricks.com", DBX + "tables/streaming"),
])

construir(DESTINO, el, "Bloque 7 - Auto Loader", "Bloque 7 · Auto Loader")
