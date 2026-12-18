"""Construye la guía teórica en PDF del Bloque 5 (consultar archivos e ingesta por lotes)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_05 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_05_ingesta_batch" / "B05_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 5<br/>Consultar archivos e ingesta por lotes", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B05_teoria_ingesta_batch</b>. Aquí aprendes a leer los archivos crudos de la "
            "zona de aterrizaje y a convertirlos en tablas bronce, primero con recargas completas (CTAS) y después de "
            "forma incremental con COPY INTO. Es la base de la sección 2 del examen (Data Ingestion and Loading, "
            "21 %), que continúa con Structured Streaming (Bloque 6) y Auto Loader (Bloque 7)."))

el.append(P("1. Archivos en volúmenes", "h1"))
el.append(P("En Unity Catalog los archivos viven en <b>volúmenes</b>: /Volumes/catalogo/esquema/volumen/ruta" +
            L("Volumes", DBX + "volumes/") + ". Un volumen <b>gestionado</b> guarda los archivos en el "
            "almacenamiento de Unity Catalog; uno <b>externo</b> apunta a una ruta de tu nube. Se exploran con "
            "dbutils.fs.ls, el comando SQL LIST o Catalog Explorer, y se pueden subir archivos desde la interfaz."))

el.append(P("2. Consultar archivos directamente", "h1"))
el.append(codigo('''
SELECT * FROM json.`/Volumes/workspace/curso_de/datos/landing/pedidos/`;
SELECT * FROM parquet.`/ruta/`;
SELECT * FROM text.`/ruta/`;          -- una fila por línea (columna value)
SELECT * FROM binaryFile.`/ruta/`;    -- bytes y metadatos
'''))
el += lista([
    "Ideal para formatos autodescriptivos (JSON, Parquet, Avro, Delta).",
    "Con csv.`ruta` no hay opciones: sin cabecera, las columnas salen como _c0, _c1...",
    "Una carpeta lee todos sus archivos; se admiten comodines (pedidos_2025-01-0*.json)" +
    L("Query data in files", DBX + "query/") + ".",
])

el.append(SALTO())
el.append(P("3. read_files", "h1"))
el.append(figura(fig["lectura"], "Figura 1. read_files devuelve los datos, la columna oculta _metadata y _rescued_data.",
                 16))
el.append(codigo('''
SELECT * FROM read_files(
  '/Volumes/workspace/curso_de/datos/landing/pagos/pagos.csv',
  format => 'csv', header => true, sep => ';',
  dateFormat => 'dd/MM/yyyy', schemaHints => 'fecha DATE, monto STRING');
'''))
el += tabla(["Opción", "Para qué"], [
    ["format", "json, csv, xml, parquet, avro, orc, text, binaryFile"],
    ["header, sep, quote, escape", "Opciones de CSV"],
    ["dateFormat, timestampFormat", "Patrones de fecha y hora"],
    ["multiLine", "Registros JSON o CSV de varias líneas"],
    ["schema", "Esquema explícito en DDL"],
    ["schemaHints", "Tipos de algunas columnas; el resto se infiere"],
    ["inferColumnTypes", "true por defecto; con false, en CSV todo es STRING"],
    ["rescuedDataColumn", "Nombre de la columna de rescate (_rescued_data)"],
], anchos=[2.2, 3.8])
el.append(P("Fuente: read_files" + L("read_files", DBX + "sql/language-manual/functions/read_files") + ". La coma "
            "decimal no tiene opción: se lee como texto y se convierte con CAST(replace(monto, ',', '.') AS "
            "DECIMAL(12,2)). En PySpark el equivalente es spark.read.format(...).option(...).load(ruta), con "
            "mode PERMISSIVE, DROPMALFORMED o FAILFAST para los registros corruptos."))

el.append(SALTO())
el.append(P("4. _metadata y _rescued_data", "h1"))
el += tabla(["Columna", "Qué contiene"], [
    ["_metadata.file_path / file_name", "Ruta y nombre del archivo de origen"],
    ["_metadata.file_size", "Tamaño en bytes"],
    ["_metadata.file_modification_time", "Fecha de modificación"],
    ["_rescued_data", "JSON con los valores que no encajan en el esquema (columnas nuevas, tipos incorrectos)"],
], anchos=[2.4, 3.6])
el += lista([
    "_metadata es oculta: aparece solo si la seleccionas" +
    L("File metadata column", DBX + "ingestion/file-metadata-column") + ".",
    "input_file_name() está obsoleta y no funciona en Unity Catalog.",
    "_rescued_data evita perder datos en silencio cuando el origen cambia.",
])
el.append(caja("examen", "Pregunta típica: ¿cómo guardas el nombre del archivo de origen en la tabla bronce? "
                         "SELECT *, _metadata.file_name AS archivo_origen FROM read_files(...)."))

el.append(SALTO())
el.append(P("5. CTAS: la capa bronce con recarga completa", "h1"))
el.append(codigo('''
CREATE OR REPLACE TABLE pedidos_bronce AS
SELECT *, _metadata.file_name AS archivo_origen, current_timestamp() AS fecha_ingesta
FROM read_files('/Volumes/.../landing/pedidos/', format => 'json');
'''))
el += lista([
    "Infiere el esquema y crea la tabla Delta en un paso. Es idempotente, pero relee todo cada vez.",
    "INSERT OVERWRITE refresca una tabla existente; INSERT INTO añade (y duplica si se reintenta).",
    "En bronce se guardan los datos tal como llegan: la limpieza va en plata.",
    "No se pueden crear tablas con LOCATION dentro de un volumen.",
])

el.append(SALTO())
el.append(P("6. COPY INTO: incremental e idempotente", "h1"))
el.append(figura(fig["copy"], "Figura 2. COPY INTO solo carga los archivos que no ha visto.", 16))
el.append(codigo('''
CREATE TABLE IF NOT EXISTS pedidos_copy;      -- vacía, sin esquema
COPY INTO pedidos_copy
FROM (SELECT *, _metadata.file_name AS archivo FROM '/Volumes/.../entrada/')
FILEFORMAT = JSON
PATTERN = 'pedidos_2025-01-1*.json'           -- o FILES = ('a.json', 'b.json')
FORMAT_OPTIONS ('inferSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');        -- 'force' = 'true' recarga todo
'''))
el += lista([
    "Guarda en los metadatos de la tabla qué archivos cargó: un reintento no duplica" +
    L("COPY INTO", DBX + "ingestion/cloud-object-storage/copy-into/") + ".",
    "Evita duplicar archivos, no registros: si un pedido se repite en dos archivos, ambos se cargan.",
    "Recomendado para miles de archivos; para millones o flujo continuo, Auto Loader.",
])

el.append(SALTO())
el.append(P("7. Datos no estructurados", "h1"))
el += lista([
    "text: una fila por línea; wholetext: una fila por archivo; extrae campos con regexp_extract.",
    "binaryFile: bytes (content), path, length y modificationTime; útil para imágenes y PDF" +
    L("Binary file", DBX + "query/formats/binary") + ".",
])

el.append(P("8. ¿Qué método uso?", "h1"))
el.append(figura(fig["metodos"], "Figura 3. Métodos de ingesta de archivos.", 16))
el += tabla(["Método", "Incremental", "Cuándo"], [
    ["Consulta directa / read_files", "No", "Explorar"],
    ["CTAS / INSERT OVERWRITE", "No", "Pocos datos, recargas completas"],
    ["COPY INTO", "Sí", "Miles de archivos, SQL programado"],
    ["Auto Loader", "Sí", "Millones de archivos, casi tiempo real (Bloque 7)"],
    ["Lakeflow Connect", "Sí", "Bases de datos y SaaS (Bloque 8)"],
], anchos=[2.2, 1.2, 2.6])

el.append(SALTO())
el.append(P("9. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "read_files en lugar de csv.`ruta` · _metadata.file_name y fecha de ingesta en bronce · "
                       "schemaHints para columnas delicadas · cargas idempotentes."))
el.append(caja("mal", "INSERT INTO diario sobre la carpeta completa · CAST directo de coma decimal · "
                      "input_file_name() · limpiar en bronce."))

el.append(SALTO())
el.append(P("10. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Zona de aterrizaje", "Landing zone", "Carpeta con los archivos crudos"],
    ["Volumen", "Volume", "Carpeta gobernada por Unity Catalog"],
    ["Función de tabla", "Table-valued function", "Función que devuelve filas (read_files)"],
    ["Pistas de esquema", "Schema hints", "Tipos fijados para algunas columnas"],
    ["Datos rescatados", "Rescued data", "Valores que no encajan en el esquema"],
    ["Metadatos de archivo", "File metadata", "Columna oculta _metadata"],
    ["Idempotente", "Idempotent", "Repetir no cambia el resultado"],
    ["Carga incremental", "Incremental load", "Solo lo nuevo"],
], anchos=[2.0, 1.8, 2.2])
el.append(P("11. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>read_files table-valued function</i>. " +
    LK("docs.databricks.com", DBX + "sql/language-manual/functions/read_files"),
    "Databricks. <i>Get started using COPY INTO</i>. " +
    LK("docs.databricks.com", DBX + "ingestion/cloud-object-storage/copy-into/"),
    "Databricks. <i>File metadata column</i>. " + LK("docs.databricks.com", DBX + "ingestion/file-metadata-column"),
    "Databricks. <i>Ingest data into a Databricks lakehouse</i>. " + LK("docs.databricks.com", DBX + "ingestion/"),
])

construir(DESTINO, el, "Bloque 5 - Consultar archivos e ingesta por lotes",
          "Bloque 5 · Consultar archivos e ingesta por lotes")
