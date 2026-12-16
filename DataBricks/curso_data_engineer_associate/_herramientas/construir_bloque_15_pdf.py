"""Construye la guía teórica en PDF del Bloque 15 (calidad de datos)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_15 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_15_calidad_datos" / "B15_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 15<br/>Calidad de datos", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B15_teoria_calidad_datos</b>. Objetivo del examen 3.7 (calidad de datos) y "
            "parte del 3.1 (limpieza en plata)."))

el.append(P("1. Dimensiones de la calidad", "h1"))
el += tabla(["Dimensión", "Pregunta", "Ejemplo"], [
    ["Completitud", "¿Faltan valores?", "Clientes sin email"],
    ["Validez", "¿Formato y rango correctos?", "Fechas en dos formatos"],
    ["Unicidad", "¿Hay duplicados?", "Pedidos repetidos"],
    ["Consistencia", "¿Coincide entre sistemas?", "canal en mayúsculas"],
    ["Integridad referencial", "¿Existe lo referenciado?", "Pagos sin pedido"],
    ["Actualidad", "¿Llega a tiempo?", "Retraso de la carga"],
], anchos=[1.8, 2.2, 2.0])
el.append(P("Perfila antes de escribir reglas: pestaña <b>Data profile</b> de display() o "
            "<font face='Courier'>dbutils.data.summarize(df)</font>" +
            L("Data profiles", DBX + "notebooks/notebook-outputs#data-profiles") + "."))

el.append(SALTO())
el.append(P("2. Reglas y cuarentena", "h1"))
el.append(figura(fig["cuarentena"], "Figura 1. Patrón de cuarentena.", 16))
el.append(codigo('''
REGLAS = {"email_informado": "email IS NOT NULL",
          "segmento_valido": "segmento IN ('estandar', 'plata', 'oro')"}
fallos = F.filter(F.array(*[F.when(~F.coalesce(F.expr(e), F.lit(False)), F.lit(n))
                            for n, e in REGLAS.items()]), lambda x: x.isNotNull())
ev = df.withColumn("reglas_fallidas", fallos)
ev.filter(F.size("reglas_fallidas") == 0).write.saveAsTable("plata")
ev.filter(F.size("reglas_fallidas") > 0).write.saveAsTable("cuarentena")
'''))
el.append(caja("alerta", "Una regla que da NULL (edad BETWEEN 18 AND 100 con edad nula) no es verdadera: decide qué "
                         "significa y escríbelo explícito con coalesce o IS NULL OR ..."))

el.append(SALTO())
el.append(P("3. Restricciones de Delta y schema enforcement", "h1"))
el += tabla(["Restricción", "Cómo", "¿Se aplica?"], [
    ["NOT NULL", "Columna NOT NULL o ALTER COLUMN c SET NOT NULL", "Sí"],
    ["CHECK", "ALTER TABLE t ADD CONSTRAINT n CHECK (expr)", "Sí"],
    ["PRIMARY / FOREIGN KEY", "ALTER TABLE t ADD CONSTRAINT pk PRIMARY KEY (c)", "No: informativas (UC)"],
], anchos=[1.7, 3.0, 1.3])
el += lista([
    "Si una fila incumple, <b>falla toda la transacción</b> (no se escribe nada)" +
    L("Constraints", DBX + "tables/constraints") + ".",
    "Al añadir un CHECK se validan las filas existentes; si alguna incumple, el ALTER TABLE falla.",
    "Las restricciones se ven en SHOW TBLPROPERTIES (delta.constraints.*).",
    "<b>Schema enforcement</b>: Delta rechaza columnas nuevas o tipos incompatibles; mergeSchema las permite a "
    "propósito" + L("Schema enforcement", DBX + "tables/schema-enforcement") + ".",
])

el.append(P("4. Expectativas en pipelines", "h1"))
el.append(figura(fig["acciones"], "Figura 2. Qué pasa con una fila mala en cada mecanismo.", 15))
el.append(codigo('''
CONSTRAINT email_ok EXPECT (email IS NOT NULL) ON VIOLATION DROP ROW

@dp.expect_all(REGLAS_AVISO)              # warn
@dp.expect_all_or_drop(REGLAS_CRITICAS)   # descarta si falla cualquiera
@dp.expect_or_fail("id_ok", "id IS NOT NULL")
'''))
el.append(P("Las métricas (filas correctas y fallidas por expectativa) quedan en el <b>event log</b>" +
            L("Expectations", DBX + "ldp/expectations") + "."))

el.append(SALTO())
el.append(P("5. Monitoreo de calidad", "h1"))
el.append(P("<b>Data quality monitoring</b> en Unity Catalog: detección de anomalías de actualidad y completitud por "
            "esquema, y perfilado de datos (antes Lakehouse Monitoring) con métricas, deriva, dashboard y alertas" +
            L("Data quality monitoring", DBX + "data-quality-monitoring/") + "."))

el.append(P("6. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Perfilar primero · reglas como SQL en un solo lugar · limpiar lo corregible y poner en "
                       "cuarentena el resto · CHECK y NOT NULL para lo que nunca debe pasar · medir siempre."))
el.append(caja("mal", "Borrar filas malas sin rastro · FAIL UPDATE para reglas que fallan a menudo · confiar en "
                      "PRIMARY KEY para evitar duplicados · mergeSchema siempre activado."))
el.append(caja("examen", "warn = escribe y cuenta; DROP ROW = descarta y cuenta; FAIL UPDATE = falla. CHECK de Delta: "
                         "falla toda la transacción. PK/FK informativas."))

el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Cuarentena", "Quarantine", "Tabla con las filas que no cumplen"],
    ["Expectativa", "Expectation", "Regla de calidad de un pipeline"],
    ["Restricción", "Constraint", "Regla que Delta aplica al escribir"],
    ["Perfilado", "Profiling", "Estadísticas de cada columna"],
    ["Aplicación del esquema", "Schema enforcement", "Rechazo de esquemas distintos"],
    ["Deriva", "Drift", "Cambio de la distribución en el tiempo"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Constraints on Databricks</i>. " + LK("docs.databricks.com", DBX + "tables/constraints"),
    "Databricks. <i>Manage data quality with pipeline expectations</i>. " + LK("docs.databricks.com", DBX + "ldp/expectations"),
    "Databricks. <i>Data quality monitoring</i>. " + LK("docs.databricks.com", DBX + "data-quality-monitoring/"),
    "DAMA International. <i>DAMA-DMBOK: Data Management Body of Knowledge</i> (2.ª ed.), cap. 13. Technics, 2017.",
])

construir(DESTINO, el, "Bloque 15 - Calidad de datos", "Bloque 15 · Calidad de datos")
