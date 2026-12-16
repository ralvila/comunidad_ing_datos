"""Construye la guía teórica en PDF del Bloque 2 (cómputo)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak

from comun import DBX
from figuras_bloque_02 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_02_computo" / "B02_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 2<br/>Cómputo en Databricks", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B02_teoria_computo</b>. Cubre el objetivo 1.2 del examen: <i>características, "
            "limitaciones, modelos de costo y elección del cómputo según la carga de trabajo</i>, y prepara la sección "
            "6 (fallos de clusters, bibliotecas y memoria)."))
el.append(caja("nota", "Free Edition solo ofrece cómputo serverless. Los clusters clásicos se estudian con teoría y "
                       "definiciones JSON; es suficiente para las preguntas del examen, que piden <b>elegir</b> y "
                       "<b>configurar</b>, no administrar máquinas."))

el.append(P("1. Familias de cómputo", "h1"))
el.append(P("El cómputo son las máquinas que ejecutan tu código; los datos siguen en el almacenamiento de objetos" +
            L("Compute", DBX + "compute/") + "."))
el.append(figura(fig["familias"], "Figura 1. Serverless frente a clásico.", 16))
el += tabla(["Tipo", "Se usa para", "Costo relativo por DBU"], [
    ["Serverless para notebooks", "Trabajo interactivo en Python y SQL", "Alto, pero solo mientras se usa"],
    ["Serverless para jobs", "Tareas de Lakeflow Jobs", "Medio; Standard más barato que Performance optimized"],
    ["Serverless para pipelines", "Lakeflow Spark Declarative Pipelines", "Medio"],
    ["All-purpose (clásico)", "Notebooks interactivos compartidos", "Alto + máquinas + horas ociosas"],
    ["Jobs compute (clásico)", "Jobs de producción; se crea y destruye con el Job", "Bajo + máquinas"],
    ["SQL warehouse", "SQL, dashboards, Genie, BI externo", "Según tipo (serverless, pro, classic)"],
], anchos=[1.9, 2.6, 1.9])

el.append(SALTO())
el.append(P("2. Serverless", "h1"))
el.append(P("Databricks mantiene capacidad lista y la asigna en segundos" + L("Serverless compute",
                                                                              DBX + "compute/serverless/") +
            ". No eliges runtime, nodos ni workers. Las dependencias se declaran en el <b>entorno</b> (panel "
            "Environment o <i>environment</i> de la tarea) con una <b>versión de entorno</b> fija para que las "
            "ejecuciones sean reproducibles."))
el += lista([
    "<b>Performance optimized</b> (por defecto en Jobs): arranque rápido, más DBU.",
    "<b>Standard</b>: arranque de 4 a 6 minutos y menos DBU; para Jobs que pueden esperar" +
    L("Run jobs with serverless compute", DBX + "jobs/run-serverless-jobs") + ".",
])
el.append(P("Limitaciones que afectan al código" + L("Serverless limitations", DBX + "compute/serverless/limitations"),
            "h2"))
el += tabla(["Limitación", "Alternativa"], [
    ["Solo Spark Connect: sin sparkContext ni RDD", "API de DataFrames"],
    ["Sin Spark UI clásica ni logs de Spark", "Query profile"],
    ["Sin vistas temporales globales", "Vistas temporales de sesión o tablas"],
    ["Streaming: solo availableNow (u once)", "Clásico o pipelines para streaming continuo"],
    ["Casi ninguna configuración de Spark modificable", "Dejar que Databricks optimice"],
    ["Sin init scripts, bibliotecas de cluster, pools ni políticas de cómputo", "Entorno serverless, %pip"],
    ["Sin R ni Scala en notebooks", "Python y SQL"],
], anchos=[3.2, 2.8])

el.append(SALTO())
el.append(P("3. Clusters clásicos", "h1"))
el.append(figura(fig["cluster"], "Figura 2. Driver, workers y autoescalado.", 15))
el += tabla(["Opción", "Recomendación"], [
    ["Databricks Runtime", "La última LTS (hoy, 18 LTS). Runtime ML solo para ML, GPU o AutoML."],
    ["Modo de acceso", "<b>Standard</b> (antes shared): multiusuario con Lakeguard y Unity Catalog. "
                       "<b>Dedicated</b> (antes single user): para RDD, R, GPU, ML runtime."],
    ["Autoescalado", "Mínimo y máximo de workers; útil en cargas variables."],
    ["Auto-terminación", "Siempre en all-purpose (por ejemplo, 30 minutos)."],
    ["Photon", "Acelera SQL y DataFrames con joins, agregaciones y escaneos grandes."],
    ["Spot", "Workers spot y driver bajo demanda en cargas tolerantes a interrupciones."],
    ["Tamaño de nodos", "ETL con muchos joins: menos workers y más grandes (menos shuffle)."],
    ["Configuración", "Evita fijar spark.executor.memory, init scripts y montajes de DBFS."],
], anchos=[1.6, 4.4])
el.append(P("Fuente: Compute configuration recommendations" +
            L("Best practices", DBX + "compute/cluster-config-best-practices") + "."))
el.append(codigo('''
{
  "cluster_name": "equipo-datos-interactivo",
  "spark_version": "18.0.x-scala2.13",
  "node_type_id": "i3.xlarge",
  "autoscale": {"min_workers": 2, "max_workers": 8},
  "autotermination_minutes": 30,
  "data_security_mode": "USER_ISOLATION",
  "runtime_engine": "PHOTON",
  "policy_id": "ABC123"
}
'''))
el.append(caja("examen", "All-purpose = interactivo, compartido, más caro por DBU. Jobs compute = se crea al iniciar "
                         "el Job y se destruye al terminar, más barato. Ejecutar producción en all-purpose es la mala "
                         "práctica más preguntada."))
el.append(P("Fallos típicos (se amplían en el Bloque 20)", "h2"))
el += tabla(["Síntoma", "Causa probable"], [
    ["El cluster no arranca", "Capacidad insuficiente del tipo de instancia, cuotas de la nube, red o permisos"],
    ["ModuleNotFoundError / errores tras instalar", "Conflicto de versiones con el runtime; versión no fijada"],
    ["OutOfMemoryError, executor lost, spill", "Particiones grandes, collect() al driver, nodos pequeños"],
], anchos=[2.4, 3.6])

el.append(SALTO())
el.append(P("4. SQL warehouses", "h1"))
el.append(P("Cómputo para SQL con Photon, usado por el SQL Editor, dashboards, Genie, alertas y herramientas de BI por "
            "JDBC/ODBC" + L("SQL warehouses", DBX + "compute/sql-warehouse/") + "."))
el += tabla(["Tipo", "Dónde corre", "Arranque"], [
    ["Serverless (recomendado)", "Cuenta de Databricks", "Segundos"],
    ["Pro", "Tu cuenta de la nube", "Minutos"],
    ["Classic", "Tu cuenta de la nube", "Minutos"],
], anchos=[2.2, 2.2, 1.6])
el.append(figura(fig["warehouse"], "Figura 3. Tamaño (latencia) frente a número de clusters (concurrencia).", 14))
el.append(caja("examen", "Consultas lentas con pocos usuarios → subir el <b>tamaño</b>. Consultas en cola con muchos "
                         "usuarios → subir el <b>máximo de clusters</b>."))

el.append(SALTO())
el.append(P("5. Pools, políticas y costos", "h1"))
el += lista([
    "<b>Instance pools</b>: máquinas en espera; los clusters arrancan más rápido. Pagas a la nube las máquinas "
    "ociosas, pero no DBU" + L("Pools", DBX + "compute/pools") + ".",
    "<b>Políticas de cómputo</b>: reglas JSON que limitan la configuración (tipos de nodo, máximo de workers, "
    "auto-terminación obligatoria, etiquetas). Predefinidas: Personal, Shared, Power User y Job Compute" +
    L("Compute policies", DBX + "admin/clusters/policies") + ".",
    "<b>DBU</b>: unidad de facturación por hora de procesamiento. Clásico = DBU + máquinas; serverless = solo DBU "
    "(incluye infraestructura)" + L("Pricing", "https://www.databricks.com/product/pricing") + ".",
    "Para atribuir costos: etiquetas, políticas de uso serverless y la tabla del sistema system.billing.usage.",
])
el.append(P("Ejemplo con tarifas ficticias: Job de 10 DBU/h, 1 h al día, 30 días.", "p"))
el += tabla(["Escenario", "DBU al mes", "Costo DBU (ficticio)"], [
    ["Jobs compute (0,15 USD/DBU)", "300", "45 USD + máquinas"],
    ["All-purpose (0,55 USD/DBU)", "300", "165 USD + máquinas"],
    ["All-purpose encendido 24 h", "7.200", "3.960 USD + máquinas"],
], anchos=[2.6, 1.4, 2.0])

el.append(SALTO())
el.append(P("6. Cómo elegir el cómputo", "h1"))
el.append(figura(fig["decision"], "Figura 4. Árbol de decisión.", 16))
el += tabla(["Carga", "Cómputo"], [
    ["Exploración en notebooks", "Serverless para notebooks"],
    ["Job ETL programado", "Serverless para jobs (Standard si puede esperar) o jobs compute"],
    ["Pipeline declarativo", "Serverless para pipelines"],
    ["Dashboards y muchos usuarios SQL", "SQL warehouse serverless"],
    ["RDD, R, Scala, GPU, ML runtime, init scripts", "Cluster clásico dedicated"],
    ["Jobs clásicos cortos y frecuentes", "Jobs compute con instance pool"],
], anchos=[2.8, 3.2])

el.append(SALTO())
el.append(P("7. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Serverless por defecto · producción en jobs compute o serverless · runtime LTS · bibliotecas "
                       "con versión fijada · auto-terminación y autoescalado con máximo · políticas y etiquetas."))
el.append(caja("mal", "All-purpose gigante 24/7 · configuraciones de memoria a mano · bibliotecas sin versión · "
                      "runtime ML \"por si acaso\"."))
el += lista([
    "Serverless: arranque en segundos, sin administración, pago por uso; sin RDD (Spark Connect).",
    "Standard (shared) vs dedicated (single user).",
    "SQL warehouse: tamaño → latencia; clusters → concurrencia.",
    "Pools → arranque rápido; políticas → límites; Photon → SQL y DataFrames más rápidos.",
])

el.append(PageBreak())
el.append(P("8. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Cómputo sin servidor", "Serverless compute", "Cómputo gestionado por Databricks"],
    ["Cluster de uso general", "All-purpose compute", "Cluster interactivo compartido"],
    ["Cómputo de trabajos", "Jobs compute", "Cluster efímero para un Job"],
    ["Modo de acceso", "Access mode", "Standard (multiusuario) o dedicated"],
    ["Autoescalado", "Autoscaling", "Añadir o quitar workers según la carga"],
    ["Auto-terminación", "Auto termination", "Apagado por inactividad"],
    ["Grupo de instancias", "Instance pool", "Máquinas en espera para arrancar rápido"],
    ["Política de cómputo", "Compute policy", "Reglas que limitan la configuración"],
    ["Unidad de Databricks", "DBU", "Unidad de facturación"],
], anchos=[1.8, 1.8, 2.4])
el.append(P("9. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Compute</i>. " + LK("docs.databricks.com", DBX + "compute/"),
    "Databricks. <i>Serverless compute limitations</i>. " + LK("docs.databricks.com",
                                                               DBX + "compute/serverless/limitations"),
    "Databricks. <i>Compute configuration recommendations</i>. " +
    LK("docs.databricks.com", DBX + "compute/cluster-config-best-practices"),
    "Databricks. <i>SQL warehouse types</i>. " + LK("docs.databricks.com", DBX + "compute/sql-warehouse/warehouse-types"),
    "Databricks. <i>Run your Lakeflow Jobs with serverless compute</i>. " +
    LK("docs.databricks.com", DBX + "jobs/run-serverless-jobs"),
    "Databricks. <i>Pricing</i>. " + LK("databricks.com", "https://www.databricks.com/product/pricing"),
])

construir(DESTINO, el, "Bloque 2 - Cómputo en Databricks", "Bloque 2 · Cómputo en Databricks")
