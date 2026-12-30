from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(3, "importar_datos", "Importar datos al lakehouse",
    "Carga desde la interfaz, volúmenes, read_files, COPY INTO, Auto Loader, Lakeflow Connect, API, Delta Sharing y Marketplace",
    "elegir el método de ingesta correcto y cargar tú mismo un archivo sin ayuda del equipo de ingeniería.",
    ["Subir un archivo desde la **interfaz** y convertirlo en tabla.",
     "Explicar cuándo usar S3, **Auto Loader**, **COPY INTO**, **Lakeflow Connect**, API, **Delta Sharing** o Marketplace.",
     "Explicar qué es la **idempotencia** y por qué evita duplicados.",
     "Leer archivos CSV y JSON con SQL."],
    ["Mapa de métodos de ingesta.", "Carga desde la interfaz.", "Leer archivos con SQL.", "COPY INTO e idempotencia.",
     "Auto Loader y Lakeflow Connect.", "Delta Sharing y Marketplace."],
    {3: "métodos de ingesta y carga de un archivo desde la interfaz"})
b.prep("Dejamos tres archivos pequeños en el volumen `datos/b03`: dos CSV de ventas de una feria y un JSON de visitas. "
       "La vista `feria_origen` lee esos CSV como texto y conserva el nombre del archivo del que salió cada fila.", sql="""
CREATE OR REPLACE TEMP VIEW feria_origen AS
SELECT _metadata.file_name AS archivo, CAST(split_part(value, ';', 1) AS INT) AS id,
       split_part(value, ';', 2) AS producto,
       CAST(NULLIF(split_part(value, ';', 3), '') AS INT) AS unidades, CAST(split_part(value, ';', 4) AS INT) AS valor
FROM text.`/Volumes/workspace/curso_analista/datos/b03/feria/`
WHERE value NOT LIKE 'id;%'""", py='''
import os
carpeta = f"{RUTA_DATOS}/b03"
os.makedirs(f"{carpeta}/feria", exist_ok=True)
archivos = {
    "feria/dia1.csv": "id;producto;unidades;valor\\n1;Café en grano 500 g;3;114000\\n2;Mochila arhuaca;1;210000\\n3;Panela orgánica;5;45000\\n",
    "feria/dia2.csv": "id;producto;unidades;valor\\n4;Café en grano 500 g;2;76000\\n5;Ruana de lana;1;240000\\n6;Taza cerámica;;24000\\n",
    "visitas.json": '{"dia": "2026-06-01", "visitas": 320, "origen": {"canal": "redes"}}\\n{"dia": "2026-06-02", "visitas": 415, "origen": {"canal": "web"}}\\n'}
for nombre, texto in archivos.items():
    with open(f"{carpeta}/{nombre}", "w", encoding="utf-8") as f:
        f.write(texto)
print(sorted(os.listdir(f"{carpeta}/feria")), "y visitas.json en", carpeta)
''')
b.limpiar("DROP TABLE IF EXISTS b03_feria", "DROP TABLE IF EXISTS b03_visitas")

b.sec("El mapa: ¿de dónde vienen los datos y cada cuánto?", """
Dos preguntas deciden casi siempre el método: **¿dónde están los datos?** y **¿con qué frecuencia llegan?**

| Método | Úsalo cuando | Quién lo opera |
|---|---|---|
| **Carga desde la interfaz** | Tienes un archivo suelto en tu computador | Analista |
| **`COPY INTO`** | Llegan archivos nuevos a S3 o a un volumen y quieres cargarlos por lotes con SQL, sin duplicar | Analista o ingeniería |
| **Auto Loader** | Llegan muchos archivos de forma continua | Ingeniería |
| **Lakeflow Connect** | Los datos están en Salesforce, Workday, SQL Server u otra aplicación con conector administrado | Ingeniería |
| **API** | El sistema solo ofrece una API REST, o una aplicación envía los datos | Desarrollo o ingeniería |
| **Delta Sharing** | Otra organización comparte tablas contigo | Administración |
| **Marketplace** | Quieres datos de un proveedor externo | Analista o administración |
| **Lakehouse Federation** | Quieres **consultar** otra base sin mover los datos (Bloque 6) | Analista o administración |

Lee la documentación general en{{Data ingestion|https://docs.databricks.com/aws/en/ingestion/}}.
""")
b.fig(arbol, "Elegir el método de ingesta.", [
    ("Un Excel que te llegó por correo, una sola vez", "Carga desde la interfaz"),
    ("CSV nuevos cada noche en S3, carga con SQL", "COPY INTO"),
    ("Miles de archivos por hora, cerca del tiempo real", "Auto Loader"),
    ("Oportunidades de Salesforce, sin escribir código", "Lakeflow Connect"),
    ("Tablas de un socio que también usa Databricks", "Delta Sharing"),
    ("Datos de clima de un proveedor", "Marketplace")])
b.casos("¿es el método correcto?",
    ("Un analista recibe un CSV de 5 MB que usará una sola vez y propone un pipeline con Auto Loader.", "no",
     "Es demasiado para un archivo único. La carga desde la interfaz toma un minuto."),
    ("Llegan 20 000 archivos JSON por hora a S3.", "si",
     "Es el caso de Auto Loader: detecta archivos nuevos de forma incremental y escala a millones."),
    ("Un proveedor entrega sus datos por Delta Sharing y proponen exportarlos a CSV y subirlos cada día.", "no",
     "Al exportar pierdes frescura y duplicas datos. Consulta directamente el catálogo compartido."))

b.sec("Subir un archivo desde la interfaz", """
Es la tarea de ingesta que se espera de un analista{{Create or modify a table using file upload|https://docs.databricks.com/aws/en/ingestion/create-or-modify-table}}:

1. En la barra lateral, **New** → **Add or upload data** → **Create or modify a table**.
2. Arrastra el archivo a la zona de carga.
3. Elige un cómputo activo para ver la vista previa (50 filas).
4. Elige **catálogo**, **esquema** y nombre de la tabla.
5. Decide entre **Create new table** y **Overwrite existing table**.
6. Revisa el separador, si la primera fila es encabezado y los tipos de columna.
7. Pulsa **Create**. El resultado es una tabla Delta gestionada.

| Límite o detalle | Valor |
|---|---|
| Archivos por carga | Hasta 10, con menos de 2 GB en total |
| Formatos | CSV, TSV, JSON, Avro, Parquet, Excel y texto |
| Comprimidos (zip, tar) | No se admiten |
| Varios archivos | Se apilan en una sola tabla; Excel, uno a la vez |
| Permiso necesario | Poder crear tablas en el esquema de destino y usar el cómputo |

Si solo quieres **guardar** el archivo, sin crear una tabla, súbelo a un **volumen**: **New** → **Add or upload data** →
**Upload files to a volume**.

### Laboratorio en la interfaz

Descarga `dia1.csv` del volumen (Catalog → `workspace` → `curso_analista` → Volumes → `datos` → `b03` → `feria`), súbelo como
la tabla `feria_manual` y corrige el separador a `;`. Comprueba en la vista previa que haya cuatro columnas.
""")
b.casos("¿sirve la carga desde la interfaz?",
    ("Un archivo `ventas.zip` de 40 MB.", "no", "No admite comprimidos. Descomprímelo antes de subirlo."),
    ("Quieres que el archivo se cargue solo todas las mañanas.", "no", "La carga desde la interfaz es manual. Usa `COPY INTO` programado, o Auto Loader."),
    ("Un CSV donde el código postal `05001` aparece como 5001 en la vista previa.", "depende",
     "Sí sirve, pero cambia el tipo de la columna a `STRING` antes de crear la tabla para conservar el cero."))

b.sec("Leer archivos con SQL", """
Cuando el archivo ya está en un volumen o en S3, puedes consultarlo sin cargarlo. En Databricks la forma recomendada es la
función **`read_files`**, que detecta el esquema{{read_files table-valued function|https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files}}:
""")
b.sql("""
SELECT * FROM read_files('/Volumes/workspace/curso_analista/datos/b03/feria/',
                         format => 'csv', header => true, sep => ';')""", dbx=True)
b.md("Otra forma, que también funciona en Spark de código abierto, es crear una vista temporal sobre los archivos:")
b.sql("""
CREATE OR REPLACE TEMP VIEW feria_csv
USING csv OPTIONS (path '/Volumes/workspace/curso_analista/datos/b03/feria/',
                   header 'true', sep ';', inferSchema 'true');
SELECT * FROM feria_csv ORDER BY id""")
b.sql("""
-- JSON: cada línea es un documento; origen es un campo anidado
CREATE OR REPLACE TEMP VIEW visitas_json
USING json OPTIONS (path '/Volumes/workspace/curso_analista/datos/b03/visitas.json');
SELECT dia, visitas, origen.canal AS canal FROM visitas_json ORDER BY dia""")
b.md("""
Para dejar los datos en una tabla gobernada usa `CREATE TABLE ... AS SELECT` (**CTAS**). Aprovecha para corregir nombres y tipos:
""")
b.sql("""
CREATE OR REPLACE TABLE b03_feria COMMENT 'Ventas de la feria artesanal' AS
SELECT CAST(id AS INT) AS id_venta, producto, CAST(unidades AS INT) AS unidades, CAST(valor AS INT) AS valor
FROM feria_csv;
SELECT * FROM b03_feria ORDER BY id_venta""")

b.sec("COPY INTO y la idempotencia", """
**`COPY INTO`** carga archivos en una tabla Delta que ya existe y **recuerda cuáles cargó**{{COPY INTO|https://docs.databricks.com/aws/en/sql/language-manual/delta-copy-into}}:

```sql
CREATE TABLE IF NOT EXISTS feria_ventas;          -- tabla vacía; el esquema llega con la carga

COPY INTO feria_ventas
FROM '/Volumes/workspace/curso_analista/datos/b03/feria/'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'sep' = ';', 'inferSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');
```

Una operación es **idempotente** si repetirla deja el mismo resultado. Si ejecutas `COPY INTO` dos veces, la segunda carga
**cero filas**. `INSERT INTO`, en cambio, duplica:
""")
b.sql("""
INSERT INTO b03_feria SELECT CAST(id AS INT), producto, CAST(unidades AS INT), CAST(valor AS INT) FROM feria_csv;
SELECT COUNT(*) AS filas, COUNT(DISTINCT id_venta) AS ventas_reales FROM b03_feria""")
b.md("""
Se cargó dos veces y ahora hay 12 filas para 6 ventas. Con `COPY INTO` seguirían siendo 6. La opción
`COPY_OPTIONS ('force' = 'true')` desactiva esa protección y vuelve a cargar todo.
""")
b.fig(columnas, "Repetir la carga: qué pasa con cada método.", [
    ("INSERT INTO", ["Agrega todo otra vez", "Duplica filas", "No es idempotente"]),
    ("COPY INTO", ["Omite archivos ya cargados", "No duplica", "Idempotente"]),
    ("Auto Loader", ["Guarda su avance en un checkpoint", "No duplica", "Idempotente y continuo"]),
    ("INSERT OVERWRITE", ["Reemplaza el contenido", "No duplica", "Pierde lo que no esté en la fuente"])], alto=2.5)
b.casos("¿la carga se puede repetir sin duplicar?",
    ("Un job con `COPY INTO` falló y se vuelve a ejecutar.", "si", "Los archivos ya cargados se omiten."),
    ("Alguien ejecuta dos veces `INSERT INTO ventas SELECT * FROM archivo`.", "no", "Quedan filas duplicadas."),
    ("Un archivo ya cargado se corrige y se sube con el mismo nombre.", "depende",
     "`COPY INTO` no lo carga de nuevo aunque cambie, salvo con `force = true`. Es mejor subirlo con otro nombre y corregir los datos con `MERGE`."))

b.sec("Auto Loader, Lakeflow Connect, API y Delta Sharing", """
**Auto Loader** procesa archivos nuevos de forma incremental y detecta cambios de esquema. En SQL se usa con una *streaming
table*{{What is Auto Loader?|https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/}}:

```sql
CREATE OR REFRESH STREAMING TABLE feria_continua AS
SELECT * FROM STREAM read_files('/Volumes/workspace/curso_analista/datos/b03/feria/', format => 'csv', sep => ';');
```

| | COPY INTO | Auto Loader |
|---|---|---|
| Volumen de archivos | Miles | Millones |
| Frecuencia | Por lotes, cuando lo ejecutas | Incremental, continuo o programado |
| Cambios de esquema | Limitado (`mergeSchema`) | Detección y evolución |
| Perfil | Analista, SQL | Ingeniería, SQL o Python |

**Lakeflow Connect** trae datos de aplicaciones (Salesforce, Workday, ServiceNow, SharePoint...) y bases de datos con
**conectores administrados**: configuras el origen y el destino, y Databricks opera la carga incremental{{Lakeflow Connect|https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/}}.

**API**: cuando no hay conector, un notebook o una aplicación llama a la API del sistema de origen y escribe en una tabla o en
un volumen.

**Delta Sharing** es un protocolo abierto para compartir datos **vivos, sin copiarlos**, entre organizaciones{{What is Delta Sharing / OpenSharing?|https://docs.databricks.com/aws/en/opensharing/}}:

* **Proveedor** (*provider*): crea un **share** con tablas y lo asigna a un **recipient**.
* **Receptor** (*recipient*): si usa Databricks con Unity Catalog, monta el *share* como un catálogo de **solo lectura**. Si no usa
  Databricks, puede leerlo con pandas, Spark, Power BI y otras herramientas.
""")
b.fig(flujo, "Delta Sharing: el proveedor comparte, el receptor consulta sin copiar.",
      ["Proveedor", "Share (tablas)", "Recipient", "Catálogo de solo lectura", "Tu consulta SQL"],
      detalle=["dueño de los datos", "qué se comparte", "con quién", "siempre actualizado", "SELECT ... JOIN"])
b.casos("¿Delta Sharing?",
    ("Un socio que no usa Databricks necesita ver tu tabla de inventario actualizada.", "si",
     "El protocolo es abierto: el receptor no necesita Databricks."),
    ("El socio debe poder corregir filas de tu tabla.", "no", "Los datos compartidos son de solo lectura."),
    ("Quieres que un analista de tu mismo workspace lea una tabla.", "no", "Dentro del mismo metastore basta un `GRANT SELECT`."))

b.consejos(
    ["Usa el método más sencillo que cumpla el requisito.", "Prefiere cargas idempotentes: `COPY INTO` o Auto Loader.",
     "Revisa el separador, el encabezado y los tipos en la vista previa antes de crear la tabla.",
     "Guarda los identificadores con ceros iniciales como `STRING`."],
    ["Repetir un `INSERT INTO` después de un fallo y duplicar datos.", "Subir archivos comprimidos a la carga desde la interfaz.",
     "Pedir un pipeline para un archivo de una sola vez.", "Copiar a diario datos que ya se comparten con Delta Sharing."],
    ["*Incrementally*, *new files* y *millions of files* apuntan a **Auto Loader**.",
     "*Idempotent* y *batch SQL* apuntan a **COPY INTO**.", "*Managed connectors* y *SaaS* apuntan a **Lakeflow Connect**.",
     "*Live data without copying* con otra organización apunta a **Delta Sharing**.",
     "La carga desde la interfaz admite hasta 10 archivos y menos de 2 GB en total."])

b.resuelto("🟢", "Un vistazo al archivo", "Cuenta las filas de `feria_csv` y suma `valor`.",
    "La vista temporal lee los dos CSV de la carpeta como si fueran uno solo.",
    "SELECT COUNT(*) AS filas, SUM(valor) AS total FROM feria_csv")
b.resuelto("🟡", "Quitar duplicados de la carga", "`b03_feria` quedó con filas repetidas. Vuelve a crearla sin duplicados.",
    "`SELECT DISTINCT` elimina filas idénticas. `CREATE OR REPLACE` reescribe la tabla y conserva su historial.",
    "CREATE OR REPLACE TABLE b03_feria AS SELECT DISTINCT * FROM b03_feria;\nSELECT COUNT(*) AS filas FROM b03_feria")
b.resuelto("🔴", "¿De qué archivo vino cada fila?", "Muestra cuántas filas aportó cada archivo CSV.",
    "La columna oculta `_metadata` guarda la ruta, el nombre y el tamaño del archivo de origen. Hay que pedirla de forma explícita al leer los archivos, como hace la vista `feria_origen` de la preparación.",
    "SELECT archivo, COUNT(*) AS filas FROM feria_origen GROUP BY archivo ORDER BY archivo")
b.resuelto("🟣", "Carga idempotente con MERGE", "Carga `feria_csv` en `b03_feria` de modo que repetir la operación no duplique filas y actualice los valores que cambien.",
    "`MERGE` compara por la llave: actualiza si existe e inserta si no. Es la alternativa cuando un archivo puede traer correcciones.",
    """
MERGE INTO b03_feria t
USING (SELECT CAST(id AS INT) AS id_venta, producto, CAST(unidades AS INT) AS unidades,
              CAST(valor AS INT) AS valor FROM feria_csv) s
ON t.id_venta = s.id_venta
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
SELECT COUNT(*) AS filas FROM b03_feria""")

LEE = "CREATE OR REPLACE TEMP VIEW feria_csv\nUSING csv OPTIONS (path '/Volumes/workspace/curso_analista/datos/b03/feria/',\n                   header 'true', sep ';', inferSchema 'true');\n"
VIS = "CREATE OR REPLACE TEMP VIEW visitas_json\nUSING json OPTIONS (path '/Volumes/workspace/curso_analista/datos/b03/visitas.json');\n"
b.ejercicio("m1", "Leer una carpeta de CSV", """Crea la vista `feria_csv` sobre la carpeta
`/Volumes/workspace/curso_analista/datos/b03/feria/` (separador `;`, con encabezado) y calcula las unidades y el valor total por
producto. Columnas: `producto`, `unidades`, `valor`. Las unidades vacías cuentan como 0.""",
["Usa `CREATE OR REPLACE TEMP VIEW ... USING csv OPTIONS (path ..., header 'true', sep ';', inferSchema 'true')`.", "`COALESCE(SUM(unidades), 0)`."],
LEE + "CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT producto, COALESCE(SUM(unidades), 0) AS unidades, SUM(valor) AS valor FROM feria_csv GROUP BY producto")
b.ejercicio("m2", "Un campo anidado", """Lee `/Volumes/workspace/curso_analista/datos/b03/visitas.json` y muestra `dia`, `canal` y `visitas`.""",
["`USING json OPTIONS (path '...')`.", "El campo anidado se lee con punto: `origen.canal`."],
VIS + "CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT dia, origen.canal AS canal, visitas FROM visitas_json")
b.ejercicio("m3", "El método para cada caso", """Elige el método con exactamente uno de estos textos: `Interfaz`, `COPY INTO`, `Auto Loader`,
`Lakeflow Connect`, `Delta Sharing`. Columnas: `caso`, `metodo`.

1. Un Excel de presupuesto que llega una vez al año.
2. Un millón de archivos diarios de sensores.
3. Casos de soporte que viven en ServiceNow.
4. La tabla de precios que mantiene un proveedor en su propio Databricks.
5. Tres CSV nuevos cada semana en un volumen; el equipo solo sabe SQL.""",
["Fíjate en la frecuencia y en dónde viven los datos."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT * FROM VALUES (1, 'Interfaz'), (2, 'Auto Loader'), (3, 'Lakeflow Connect'), (4, 'Delta Sharing'),\n  (5, 'COPY INTO') AS t(caso, metodo)")
b.ejercicio("d1", "Trazabilidad del archivo", """Con la vista `feria_origen` (ya creada), muestra el nombre del archivo, el número de filas y cuántas filas tienen
`unidades` nulo. Columnas: `archivo`, `filas`, `sin_unidades`.""", ["Agrupa por `archivo`.", "`COUNT_IF(unidades IS NULL)`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT archivo, COUNT(*) AS filas, COUNT_IF(unidades IS NULL) AS sin_unidades\nFROM feria_origen GROUP BY archivo")
b.ejercicio("d2", "De archivo a tabla", """Crea la tabla `b03_visitas` a partir del JSON con `dia` como `DATE`, `canal` y `visitas` como `INT`.
La vista `r_d2` debe mostrar `dia`, `canal`, `visitas` de esa tabla.""", ["CTAS con `CAST(dia AS DATE)`."],
"CREATE OR REPLACE TABLE b03_visitas AS\nSELECT CAST(dia AS DATE) AS dia, origen.canal AS canal, CAST(visitas AS INT) AS visitas FROM visitas_json;\nCREATE OR REPLACE TEMP VIEW r_d2 AS SELECT dia, canal, visitas FROM b03_visitas")
b.ejercicio("s1", "Simula COPY INTO", """La tabla de control dice que `dia1.csv` ya se cargó. Con `feria_origen`, muestra solo las filas
de archivos **pendientes**. Columnas: `archivo`, `id`, `valor`.

```sql
SELECT 'dia1.csv' AS archivo   -- archivos ya cargados
```""", ["Usa `LEFT ANTI JOIN` entre las filas y la lista de archivos cargados.", "Une por la columna `archivo`."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
SELECT f.archivo, f.id, f.valor
FROM feria_origen f
LEFT ANTI JOIN (SELECT 'dia1.csv' AS archivo) c ON f.archivo = c.archivo""")
b.ejercicio("s2", "Validar contra el catálogo", """Compara la feria con `productos`: para cada venta calcula la diferencia entre `valor` y
`unidades * precio` de lista. Si `unidades` es nulo, dedúcelas como `valor / precio`. Columnas: `id`, `producto`, `unidades`,
`diferencia`.""", ["Une por el nombre del producto.", "`COALESCE(unidades, valor / precio)`."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
SELECT f.id, f.producto, COALESCE(f.unidades, f.valor / p.precio) AS unidades,
       f.valor - COALESCE(f.unidades, f.valor / p.precio) * p.precio AS diferencia
FROM feria_csv f JOIN productos p ON f.producto = p.producto""")

q = b.q
q("Métodos", "Un analista recibe por correo un CSV de 3 MB que usará una sola vez. ¿Cuál es el método más adecuado?", ("Subirlo desde la interfaz y crear una tabla", "Es rápido y no requiere automatización."),
  ("Configurar Auto Loader en un pipeline", "Es excesivo para un archivo único."), ("Crear un share de Delta Sharing", "Sirve para compartir, no para subir."), ("Pedir un conector de Lakeflow Connect", "Es para aplicaciones y bases de datos."))
q("Métodos", "Cada hora llegan miles de archivos JSON a S3 y deben procesarse solo los nuevos. ¿Qué usas?", ("Auto Loader", "Detecta archivos nuevos de forma incremental y escala."),
  ("La carga desde la interfaz", "Es manual."), ("INSERT INTO con todos los archivos", "Volvería a cargar todo."), ("Databricks Marketplace", "No ingiere tus archivos."))
q("Métodos", "¿Qué opción ofrece conectores administrados para Salesforce o Workday?", ("Lakeflow Connect", "Databricks opera la carga incremental."),
  ("COPY INTO", "Carga archivos."), ("Delta Sharing", "Comparte tablas entre organizaciones."), ("read_files", "Lee archivos."))
q("Métodos", "Un sistema interno solo ofrece una API REST y no hay conector. ¿Qué opción es razonable?", ("Un notebook programado que llame a la API y escriba en una tabla", "Es ingesta basada en API."),
  ("Lakehouse Federation contra la API", "La federación se conecta a bases de datos, no a API REST."), ("COPY INTO con la URL de la API", "COPY INTO lee archivos del almacenamiento."), ("Una alerta de Databricks SQL", "No ingiere datos."))
q("Métodos", "¿Qué método consulta una base externa sin mover los datos?", ("Lakehouse Federation", "Consulta en el origen mediante un catálogo foráneo."),
  ("COPY INTO", "Copia los datos a Delta."), ("Auto Loader", "Copia los archivos a una tabla."), ("Carga desde la interfaz", "Crea una tabla nueva."))
q("Interfaz", "¿Qué objeto resulta de «Create or modify a table» al subir un CSV?", ("Una tabla Delta gestionada", "Se crea en el catálogo y esquema elegidos."),
  ("Una vista temporal", "No es temporal."), ("Un dashboard con los datos", "Solo crea la tabla."), ("Un share de solo lectura", "No comparte datos."))
q("Interfaz", "¿Cuántos archivos admite la carga desde la interfaz en una operación?", ("Hasta 10, con menos de 2 GB en total", "Es el límite documentado."),
  ("Solo 1, de hasta 100 MB", "Admite varios."), ("Hasta 1000, sin límite de tamaño", "Tiene límites."), ("Hasta 50, de hasta 10 GB cada uno", "Supera el límite."))
q("Interfaz", "¿Cuál de estos archivos NO se puede subir directamente para crear una tabla?", ("ventas.zip", "No se admiten comprimidos zip o tar."),
  ("ventas.csv", "CSV se admite."), ("ventas.xlsx", "Excel se admite."), ("ventas.parquet", "Parquet se admite."))
q("Interfaz", "Al subir un CSV, todas las columnas aparecen juntas en una sola. ¿Qué ajustas?", ("El separador de columnas", "Probablemente usa `;` en vez de `,`."),
  ("El tamaño del SQL warehouse", "No afecta la lectura."), ("El nombre del catálogo", "No tiene relación."), ("El dueño de la tabla", "No tiene relación."))
q("Interfaz", "El código `00123` se convierte en `123` al importar. ¿Cómo lo evitas?", ("Cambiando el tipo de la columna a STRING antes de crear la tabla", "Un número no guarda ceros iniciales."),
  ("Subiendo el archivo dos veces", "No cambia el tipo."), ("Activando la caché de resultados", "No tiene relación."), ("Marcando la tabla como certificada", "Es solo informativo."))
q("Interfaz", "¿Dónde subes un PDF que quieres conservar en Unity Catalog sin convertirlo en tabla?", ("En un volumen", "Los volúmenes guardan archivos de cualquier tipo."),
  ("En una metric view", "Define métricas."), ("En un SQL warehouse", "Es cómputo."), ("En information_schema", "Es de solo lectura."))
q("Idempotencia", "¿Qué significa que una carga sea idempotente?", ("Repetirla produce el mismo resultado, sin duplicados.", "Se puede reintentar con tranquilidad."),
  ("Se ejecuta en paralelo en varios clústeres.", "Eso es paralelismo."), ("Solo puede ejecutarse una vez al día.", "No limita la frecuencia."), ("Valida todos los tipos de datos.", "Eso es control de esquema."))
q("Idempotencia", "Ejecutas el mismo COPY INTO dos veces, sin archivos nuevos. ¿Qué pasa la segunda vez?", ("Se cargan 0 filas.", "Recuerda los archivos ya cargados."),
  ("Se duplican las filas.", "Eso haría INSERT INTO."), ("Falla con error de archivo repetido.", "Simplemente los omite."), ("Se vacía la tabla y se carga de nuevo.", "No reemplaza el contenido."))
q("Idempotencia", "¿Qué opción de COPY INTO vuelve a cargar archivos ya procesados?", ("COPY_OPTIONS ('force' = 'true')", "Desactiva el control de archivos cargados."),
  ("COPY_OPTIONS ('mergeSchema' = 'true')", "Permite agregar columnas nuevas."), ("FORMAT_OPTIONS ('header' = 'true')", "Indica que hay encabezado."), ("FORMAT_OPTIONS ('sep' = ';')", "Define el separador."))
q("Idempotencia", "Un job con INSERT INTO falló después de escribir y se reintentó. ¿Qué riesgo hay?", ("Filas duplicadas", "INSERT INTO agrega sin comprobar."),
  ("Pérdida del historial de la tabla", "El historial se conserva."), ("Cambio de tabla gestionada a externa", "No cambia el tipo."), ("Pérdida de permisos", "No los modifica."))
q("COPY INTO", "¿Qué hace esta sentencia?", ("Carga en la tabla solo los CSV nuevos de la carpeta", "COPY INTO es incremental por archivo."),
  ("Exporta la tabla ventas a archivos CSV", "Es al contrario."), ("Crea una vista sobre los archivos", "Escribe en una tabla."), ("Reemplaza la tabla con los CSV de la carpeta", "Agrega, no reemplaza."),
  codigo="COPY INTO ventas\nFROM '/Volumes/prod/ventas/entrada/'\nFILEFORMAT = CSV\nFORMAT_OPTIONS ('header' = 'true')")
q("COPY INTO", "¿Qué ventaja tiene Auto Loader sobre COPY INTO?", ("Escala a millones de archivos y maneja la evolución del esquema", "Está pensado para ingesta incremental continua."),
  ("Funciona sin permisos de lectura", "Necesita permisos."), ("Admite archivos ya cargados con force", "Eso es de COPY INTO."), ("Permite subir archivos desde el computador", "Eso es la interfaz."))
q("Leer archivos", "¿Qué función de Databricks SQL lee archivos y detecta su esquema?", ("read_files", "Es una función con valores de tabla."),
  ("open_file", "No existe."), ("table_changes", "Lee cambios de una tabla Delta."), ("ai_query", "Llama a un modelo."))
q("Leer archivos", "¿Qué hace esta sentencia?", ("Crea una tabla Delta con los datos del CSV", "Es un CTAS sobre read_files."),
  ("Crea una vista temporal sobre el CSV", "Crea una tabla."), ("Solo valida el formato del CSV", "Escribe los datos."), ("Sube el CSV al volumen", "El archivo ya está ahí."),
  codigo="CREATE TABLE ventas AS\nSELECT * FROM read_files('/Volumes/prod/ventas/entrada/v.csv',\n                         format => 'csv', header => true)")
q("Leer archivos", "¿Cómo lees el campo anidado `canal` dentro de `origen` en una columna de tipo STRUCT?", ("origen.canal", "Se usa notación de punto."),
  ("origen->canal", "No es sintaxis de Databricks SQL."), ("origen['0']", "Los índices numéricos son para arreglos."), ("canal(origen)", "No es una función."))
q("Delta Sharing", "¿Qué caracteriza a Delta Sharing?", ("Comparte datos vivos entre organizaciones sin copiarlos", "Es un protocolo abierto."),
  ("Envía por correo un CSV programado", "No envía archivos."), ("Exige que ambas partes usen Databricks", "El receptor puede usar otras herramientas."), ("Permite que el receptor edite los datos", "Es de solo lectura."))
q("Delta Sharing", "En Delta Sharing, ¿qué es un recipient?", ("La persona u organización que recibe el acceso", "Se le asigna un share."),
  ("La carpeta donde se copian los datos", "No se copian datos."), ("El conjunto de tablas compartidas", "Eso es el share."), ("El SQL warehouse del proveedor", "No es cómputo."))
q("Delta Sharing", "Un socio sin Databricks debe leer tu tabla actualizada. ¿Qué propones?", ("Delta Sharing con acceso abierto", "El protocolo tiene clientes para pandas, Spark, Power BI y otros."),
  ("Crear un usuario administrador para el socio", "Es inseguro."), ("GRANT SELECT al correo del socio", "El socio no está en tu cuenta."), ("Enviarle el _delta_log", "No sirve por sí solo."))
q("Delta Sharing", "¿Cómo ve un share quien lo recibe en Databricks con Unity Catalog?", ("Como un catálogo de solo lectura", "Se consulta con SQL normal."),
  ("Como una carpeta en Workspace", "No son archivos de trabajo."), ("Como una alerta", "No es una notificación."), ("Como una tabla gestionada propia", "No es dueño de los datos."))
q("Métodos", "¿Qué dos preguntas ayudan más a elegir el método de ingesta?", ("Dónde están los datos y con qué frecuencia llegan", "Deciden entre interfaz, archivos, conector o compartición."),
  ("Qué gráfico se usará y con qué colores", "Es una decisión posterior."), ("Qué editor prefiere el analista y su sistema operativo", "No influye."), ("Cuántas columnas tiene la tabla y su nombre", "Influye muy poco."))
b.glosario(("Ingesta", "Ingestion", "Traer datos a la plataforma"), ("Idempotente", "Idempotent", "Se puede repetir sin cambiar el resultado"),
    ("Conector administrado", "Managed connector", "Integración que opera Databricks"), ("Volumen", "Volume", "Lugar de Unity Catalog para archivos"),
    ("Recurso compartido", "Share", "Conjunto de objetos que comparte un proveedor"), ("Receptor", "Recipient", "Quien recibe el acceso a un share"),
    ("Evolución del esquema", "Schema evolution", "Adaptación a columnas nuevas"))
b.resumen("Archivo suelto: interfaz (hasta 10 archivos y menos de 2 GB; sin zip).",
    "COPY INTO: SQL por lotes e idempotente. Auto Loader: incremental y a gran escala.",
    "Lakeflow Connect: conectores administrados para aplicaciones y bases de datos.",
    "Delta Sharing y Marketplace: datos vivos de solo lectura, sin copiarlos.",
    "INSERT INTO repetido duplica filas; MERGE por llave no.")
