"""Construye la guía teórica en PDF del Bloque 1 (plataforma y workspace)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from comun import DBX, GUIA
from figuras_bloque_01 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_01_plataforma_workspace" / "B01_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 1<br/>Plataforma y workspace de Databricks", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Esta guía acompaña al notebook <b>B01_teoria_plataforma</b>. El notebook es para practicar con código; "
            "esta guía es para leer, repasar y volver a ella antes del examen. Los números en azul remiten a notas al "
            "pie con enlaces a la documentación oficial."))
el.append(P("Sobre el examen", "h2"))
el += tabla(["Dato", "Valor"], [
    ["Certificación", "Databricks Certified Data Engineer Associate"],
    ["Preguntas", "45 puntuadas de opción múltiple (puede haber hasta 10 adicionales sin puntaje)"],
    ["Tiempo y costo", "90 minutos · 200 USD · en línea o en centro de pruebas"],
    ["Idiomas", "Inglés, japonés, portugués de Brasil y coreano"],
    ["Vigencia", "2 años; se renueva con el examen vigente o el examen de renovación"],
    ["Experiencia recomendada", "6 meses con la plataforma Databricks"],
], anchos=[1.6, 4.4])
el += tabla(["Sección del examen", "Peso", "Bloques"], [
    ["1. Databricks Intelligence Platform", "6 %", "1, 2, 3"],
    ["2. Data Ingestion and Loading", "21 %", "5, 6, 7, 8, 9"],
    ["3. Data Transformation and Modeling", "22 %", "4, 9, 10, 11, 12, 13, 14, 15, 21"],
    ["4. Working with Lakeflow Jobs", "16 %", "16, 17"],
    ["5. Implementing CI/CD", "10 %", "18, 19"],
    ["6. Troubleshooting, Monitoring and Optimization", "10 %", "2, 20, 21"],
    ["7. Governance and Security", "15 %", "22, 23, 24"],
], anchos=[3.4, 0.8, 1.8])
el.append(P("Fuente: guía oficial del examen, agosto de 2026" + L("Exam guide", GUIA) + ". Este bloque cubre el "
            "objetivo 1.1: <i>componentes principales de la plataforma, Delta Lake y Unity Catalog</i>."))

# 1
el.append(SALTO())
el.append(P("1. Del data warehouse al lakehouse", "h1"))
el.append(P("Un <b>ingeniero de datos</b> construye los <i>pipelines</i> que llevan datos desde los sistemas de origen "
            "(aplicaciones, bases de datos, APIs, archivos) hasta un lugar donde analistas, científicos de datos y "
            "aplicaciones de IA pueden usarlos con confianza. Para entender Databricks hay que conocer las dos "
            "arquitecturas que lo precedieron."))
el.append(figura(fig["evolucion"], "Figura 1. Evolución de las arquitecturas de datos.", 16))
el += tabla(["Arquitectura", "Fortalezas", "Debilidades"], [
    ["Data warehouse", "SQL rápido, transacciones, gobierno maduro", "Caro, formato cerrado, solo datos "
     "estructurados, poco útil para ML"],
    ["Data lake", "Almacenamiento barato, cualquier formato, abierto", "Sin transacciones ni esquema; calidad "
     "difícil de garantizar (<i>data swamp</i>)"],
    ["Lakehouse", "Una sola copia en formato abierto, con ACID, esquema, gobierno y rendimiento",
     "Necesita una capa de tabla y un catálogo bien diseñados"],
], anchos=[1.4, 2.3, 2.3])
el.append(P("El <b>lakehouse</b>" + L("Armbrust et al. (2021), Lakehouse: A New Generation of Open Platforms (CIDR)",
                                     "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf") +
            " guarda los datos una sola vez, en archivos abiertos (Parquet) en el almacenamiento de la nube, y les "
            "añade una <b>capa de tabla transaccional</b> (Delta Lake) y un <b>catálogo de gobierno</b> (Unity "
            "Catalog). Sobre esa base trabajan ETL, BI, streaming, ML e IA" +
            L("What is a data lakehouse?", DBX + "lakehouse/") + "."))
el.append(caja("examen", "Si una pregunta habla de <i>ACID sobre el data lake</i>, <i>formatos abiertos</i>, "
                         "<i>una sola copia de los datos para BI y ML</i> o <i>eliminar silos</i>, la respuesta "
                         "apunta al lakehouse."))

# 2
el.append(SALTO())
el.append(P("2. La Databricks Data Intelligence Platform", "h1"))
el.append(P("Databricks llama a su producto <b>Data Intelligence Platform</b>: un lakehouse más una capa de IA "
            "generativa que aprende la semántica de tus datos (nombres, comentarios, uso, linaje) para ayudarte a "
            "encontrarlos, consultarlos y optimizarlos" + L("What is Databricks?", DBX + "introduction/") + "."))
el.append(figura(fig["plataforma"], "Figura 2. Componentes principales de la plataforma.", 16))
el += tabla(["Componente", "Para qué sirve"], [
    ["Delta Lake", "Formato de tabla abierto: Parquet + registro de transacciones. ACID, time travel, MERGE, "
                   "evolución de esquema."],
    ["Unity Catalog", "Gobierno unificado de datos e IA: permisos, linaje, auditoría, descubrimiento, volúmenes."],
    ["Lakeflow Connect", "Ingesta: carga de archivos, conectores estándar (Auto Loader, COPY INTO) y conectores "
                         "gestionados a bases de datos y aplicaciones SaaS."],
    ["Lakeflow Spark Declarative Pipelines", "Pipelines declarativos en SQL o Python: streaming tables, vistas "
                                             "materializadas, expectativas de calidad, AUTO CDC."],
    ["Lakeflow Jobs", "Orquestación: tareas, dependencias, programación, disparadores, reintentos, alertas."],
    ["Databricks SQL", "SQL warehouses, editor SQL, consultas, alertas; base de BI."],
    ["AI/BI", "Dashboards y Genie (preguntas en lenguaje natural)."],
    ["Apache Spark + Photon", "Motor distribuido; Photon es el motor vectorizado de Databricks escrito en C++."],
    ["Databricks Assistant", "Asistente de IA en notebooks y editor SQL."],
], anchos=[1.8, 4.2])
el.append(caja("alerta", "Nombres antiguos que aún aparecen: <b>Delta Live Tables (DLT)</b> = Lakeflow Spark "
                         "Declarative Pipelines; <b>Workflows</b> = Lakeflow Jobs; <b>Databricks Asset Bundles</b> = "
                         "Declarative Automation Bundles; <b>Repos</b> = Git folders."))

# 3
el.append(SALTO())
el.append(P("3. Arquitectura de Databricks", "h1"))
el.append(P("Una <b>cuenta</b> de Databricks agrupa usuarios, grupos, facturación y <b>metastores</b> de Unity "
            "Catalog (uno por región). Cada <b>workspace</b> es un entorno de trabajo asociado a un metastore. Dentro "
            "de la arquitectura se distinguen dos planos" +
            L("High-level architecture", DBX + "getting-started/high-level-architecture") + ":"))
el.append(figura(fig["arquitectura"], "Figura 3. Control plane, compute plane y almacenamiento.", 16))
el += lista([
    "<b>Control plane</b>: servicios que gestiona Databricks en su propia cuenta: la aplicación web, la API REST, "
    "el programador de Jobs, el código de los notebooks y los resultados de las consultas.",
    "<b>Compute plane serverless</b>: el cómputo corre en la cuenta de Databricks, en la misma región del workspace "
    "y aislado por workspace. Arranca en segundos y no hay que administrarlo.",
    "<b>Compute plane clásico</b>: las máquinas virtuales (driver y workers) corren en <b>tu</b> cuenta de la nube, "
    "dentro de tu red virtual.",
    "<b>Almacenamiento</b>: los datos de las tablas y volúmenes viven en almacenamiento de objetos (S3, ADLS, GCS). "
    "En workspaces serverless (como Free Edition) se usa un almacenamiento por defecto gestionado.",
])
el.append(caja("examen", "Los datos <b>no</b> viven en el cluster. Si apagas o borras un cluster, las tablas siguen "
                         "existiendo en el almacenamiento de objetos. Cómputo y almacenamiento escalan y se pagan por "
                         "separado."))

# 4
el.append(SALTO())
el.append(P("4. Arquitectura medallion", "h1"))
el.append(P("La <b>arquitectura medallion</b>" + L("Medallion architecture", DBX + "lakehouse/medallion") +
            " organiza el lakehouse en capas de calidad creciente. Cada capa es un conjunto de tablas Delta; cada "
            "salto entre capas es un paso del pipeline (arquitectura <i>multi-hop</i>)."))
el.append(figura(fig["medallion"], "Figura 4. Landing → bronce → plata → oro.", 16))
el += tabla(["Capa", "Contenido", "Transformaciones"], [
    ["Landing", "Archivos tal como llegan del origen (volumen)", "Ninguna"],
    ["Bronce", "Datos crudos + metadatos de ingesta (archivo, hora)", "Mínimas: conservar todo para reprocesar"],
    ["Plata", "Datos limpios y conformados", "Tipos, nulos, duplicados, aplanar estructuras, joins de referencia"],
    ["Oro", "Datos agregados para el negocio", "Agregaciones, KPIs, modelos dimensionales"],
], anchos=[1.0, 2.6, 2.4])
el.append(P("Ejemplo con los pedidos de <i>TiendaDatos</i> (archivos JSON con un array <i>items</i>):"))
el.append(codigo('''
# Bronce: todo, sin transformar, con auditoría
bronce = (spark.read.json(f"{RUTA_LANDING}/pedidos/")
          .select("*", F.col("_metadata.file_name").alias("archivo_origen"),
                  F.current_timestamp().alias("fecha_ingesta")))
bronce.write.mode("overwrite").saveAsTable("pedidos_bronce")

# Plata: sin duplicados, una fila por ítem, canal normalizado, cantidades válidas
plata = (spark.table("pedidos_bronce").dropDuplicates(["id_pedido"])
         .withColumn("item", F.explode("items"))
         .select("id_pedido", F.lower("canal").alias("canal"), "estado", "item.*")
         .filter("cantidad > 0"))

-- Oro (SQL): ingresos por día y canal
CREATE OR REPLACE TABLE ventas_diarias_oro AS
SELECT CAST(fecha_hora AS DATE) AS dia, canal, ROUND(SUM(importe), 2) AS ingresos
FROM items_plata WHERE estado = 'completado' GROUP BY ALL;
'''))
el.append(caja("bien", "Conserva bronce sin corregir. Si descubres un error en la limpieza, reconstruyes plata y oro "
                       "desde bronce sin volver a pedir los datos al sistema de origen."))

# 5
el.append(SALTO())
el.append(P("5. El workspace", "h1"))
el.append(P("El <b>workspace</b>" + L("Navigate the workspace", DBX + "workspace/") +
            " es el entorno web donde trabajas. Secciones de la barra lateral:"))
el += tabla(["Sección", "Uso"], [
    ["Workspace", "Carpetas con notebooks, archivos y Git folders; carpeta personal /Workspace/Users/&lt;correo&gt;"],
    ["Catalog", "Catalog Explorer: catálogos, esquemas, tablas, volúmenes, funciones, permisos y linaje"],
    ["Jobs &amp; Pipelines", "Crear y monitorear Lakeflow Jobs y pipelines declarativos"],
    ["Compute", "Clusters, SQL warehouses, pools y políticas"],
    ["SQL Editor, Queries, Dashboards, Genie, Alerts", "Databricks SQL y AI/BI"],
    ["Data Ingestion", "Subir archivos y crear conectores de Lakeflow Connect"],
    ["Marketplace", "Datos y modelos compartidos con Delta Sharing"],
], anchos=[2.0, 4.0])
el.append(caja("nota", "El <b>código</b> vive en el workspace (/Workspace/...); los <b>datos</b> en volúmenes "
                       "de Unity Catalog (/Volumes/catalogo/esquema/volumen/...), gobernados con permisos."))

# 6
el.append(SALTO())
el.append(P("6. Notebooks", "h1"))
el.append(P("Un notebook tiene un idioma por defecto y se conecta a un cómputo con el botón <b>Connect</b>" +
            L("Databricks notebooks", DBX + "notebooks/") + ". Los <b>comandos mágicos</b> cambian el "
            "comportamiento de una celda:"))
el += tabla(["Comando", "Qué hace"], [
    ["%python · %sql · %scala · %r", "Idioma de esa celda (no del notebook completo)"],
    ["%md", "Texto en Markdown"],
    ["%sh", "Comandos de shell en el driver"],
    ["%fs", "Atajo de dbutils.fs (por ejemplo, %fs ls /Volumes/...)"],
    ["%pip install paquete==versión", "Biblioteca con alcance de la sesión del notebook"],
    ["%run ./otro_notebook", "Ejecuta otro notebook en el mismo contexto (comparte variables)"],
], anchos=[2.4, 3.6])
el.append(P("<b>display(df)</b> muestra una tabla interactiva con visualizaciones; <b>df.show()</b> imprime texto "
            "plano. Tras una celda %sql, el resultado queda en Python como el DataFrame <i>_sqldf</i>."))
el.append(P("dbutils", "h2"))
el += tabla(["Módulo", "Para qué"], [
    ["dbutils.fs", "ls, head, cp, mv, rm, mkdirs, put sobre volúmenes y almacenamiento"],
    ["dbutils.widgets", "Parámetros: text, dropdown, combobox, multiselect; get devuelve texto"],
    ["dbutils.notebook", "run(ruta, timeout, parámetros) en un contexto aparte; exit(valor) devuelve texto"],
    ["dbutils.secrets", "get(scope, key): credenciales sin escribirlas en el código"],
    ["dbutils.jobs.taskValues", "Pasar valores entre tareas de un Job"],
], anchos=[1.8, 4.2])
el.append(P("Fuente: Databricks Utilities reference" + L("dbutils", DBX + "dev-tools/databricks-utils") + "."))
el += tabla(["", "%run", "dbutils.notebook.run"], [
    ["Contexto", "El mismo: comparte variables y funciones", "Uno nuevo: no comparte variables"],
    ["Parámetros", "No", "Sí (llegan como widgets)"],
    ["Valor de retorno", "No", "Sí: lo pasado a dbutils.notebook.exit"],
], anchos=[1.3, 2.3, 2.4])

# 7
el.append(SALTO())
el.append(P("7. Databricks Free Edition", "h1"))
el.append(P("Es la versión gratuita para aprender" + L("Free Edition limitations",
                                                       DBX + "getting-started/free-edition-limitations") +
            ". Incluye Unity Catalog, notebooks, Jobs, pipelines, Databricks SQL y AI/BI, con estos límites:"))
el += tabla(["Límite", "Impacto"], [
    ["Solo cómputo serverless", "No se crean clusters clásicos; se estudian en teoría (Bloque 2)"],
    ["Un SQL warehouse 2X-Small", "Suficiente para el curso"],
    ["5 tareas de Jobs concurrentes; un pipeline activo por tipo", "Suficiente para el curso"],
    ["Sin conectores CDC de bases de datos en Lakeflow Connect", "Se estudian en teoría (Bloque 8)"],
    ["Cuotas diarias", "Si se superan, el cómputo se detiene hasta el día siguiente"],
    ["Una cuenta, un workspace, un metastore", "Sin consola de cuenta"],
], anchos=[2.8, 3.2])

# 8
el.append(SALTO())
el.append(P("8. Buenas prácticas, malas prácticas y consejos", "h1"))
el.append(caja("bien", "Capas medallion con bronce intacto · datos en Unity Catalog (tablas y volúmenes) y código "
                       "en Git folders · nombres de tres niveles en producción · columnas de auditoría en bronce · "
                       "notebooks parametrizados con widgets."))
el.append(caja("mal", "Copias del mismo dato en un lake y un warehouse · limpiar en el sitio sin conservar lo "
                      "crudo · datos en la raíz de DBFS o en carpetas del workspace · contraseñas en el código."))
el.append(P("Consejos para el examen", "h2"))
el += lista([
    "Control plane = servicios de Databricks; compute plane = donde se procesan los datos.",
    "Serverless corre en la cuenta de Databricks; el cómputo clásico, en tu cuenta de la nube.",
    "Bronce = crudo + auditoría; plata = limpio; oro = agregado.",
    "%run comparte contexto; dbutils.notebook.run acepta parámetros y devuelve un valor.",
    "Lakeflow = Connect (ingesta) + Spark Declarative Pipelines (transformación) + Jobs (orquestación).",
])

el.append(PageBreak())
el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Lago de datos", "Data lake", "Archivos de cualquier formato en almacenamiento barato"],
    ["Almacén de datos", "Data warehouse", "Base de datos analítica para datos estructurados"],
    ["Plano de control", "Control plane", "Servicios gestionados por Databricks"],
    ["Plano de cómputo", "Compute plane", "Donde se procesan los datos"],
    ["Zona de aterrizaje", "Landing zone", "Carpeta donde llegan los archivos crudos"],
    ["Capas bronce, plata, oro", "Bronze, silver, gold", "Capas de la arquitectura medallion"],
    ["Espacio de trabajo", "Workspace", "Entorno web con notebooks, datos y cómputo"],
    ["Comando mágico", "Magic command", "Prefijo % que cambia el comportamiento de una celda"],
    ["Volumen", "Volume", "Objeto de Unity Catalog para archivos"],
    ["Linaje", "Lineage", "Rastro de qué datos y procesos producen cada tabla"],
], anchos=[1.8, 1.8, 2.4])

el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Exam guide: Data Engineer Associate (agosto 2026)</i>. " + LK("databricks.com", GUIA),
    "Databricks. <i>What is a data lakehouse?</i> " + LK("docs.databricks.com", DBX + "lakehouse/"),
    "Databricks. <i>High-level architecture</i>. " + LK("docs.databricks.com",
                                                        DBX + "getting-started/high-level-architecture"),
    "Databricks. <i>Medallion architecture</i>. " + LK("docs.databricks.com", DBX + "lakehouse/medallion"),
    "Databricks. <i>Databricks Utilities</i>. " + LK("docs.databricks.com", DBX + "dev-tools/databricks-utils"),
    "Armbrust, M. et al. (2021). <i>Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing "
    "and Advanced Analytics</i>. CIDR. " + LK("cidrdb.org",
                                              "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf"),
    "Databricks Academy. <i>Data Engineering with Databricks</i> (curso recomendado por la guía oficial).",
])

construir(DESTINO, el, "Bloque 1 - Plataforma y workspace", "Bloque 1 · Plataforma y workspace")
