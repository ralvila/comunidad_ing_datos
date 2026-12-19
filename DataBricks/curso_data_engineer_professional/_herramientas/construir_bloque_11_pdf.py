"""Construye la guía teórica en PDF del Bloque 11 (expectations, cuarentena y event log)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_11 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(11) / "B11_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 11<br/>Expectations y event log", "Calidad, cuarentena y salud de los pipelines",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B11_teoria_expectations_event_log</b>, que aplica reglas de calidad a pedidos con "
            "errores, separa una cuarentena, provoca un fallo con expect_or_fail y analiza el event log. Cubre los "
            "objetivos 3.x (calidad en pipelines) y 4.3 (salud de los pipelines)."))

el.append(P("1. Tres acciones", "h1"))
el.append(figura(fig["acciones"], "Figura 1. Qué pasa con la fila que no cumple.", 16))
el += tabla(["Python", "SQL", "Fila que no cumple"], [
    ["@dp.expect(n, c)", "CONSTRAINT n EXPECT (c)", "Se escribe; queda la métrica"],
    ["@dp.expect_or_drop", "... ON VIOLATION DROP ROW", "Se descarta; queda la métrica"],
    ["@dp.expect_or_fail", "... ON VIOLATION FAIL UPDATE", "La actualización falla sin confirmar nada"],
], anchos=[1.8, 2.4, 2.4])
el += lista([
    "Un NULL en la condición cuenta como fallo: usa coalesce o IS NOT NULL de forma explícita.",
    "La condición solo ve la fila; para reglas entre tablas, haz el join en una vista y valida ahí.",
    "expect_all, expect_all_or_drop y expect_all_or_fail reciben un diccionario; cada regla con su métrica" +
    L("Expectations", DBX + "ldp/expectations") + ".",
    "Expectations no son restricciones CHECK de Delta: CHECK rechaza toda la escritura y no da métricas.",
])
el.append(codigo('''
REGLAS = {"monto_positivo": "monto > 0",
          "moneda_valida": "moneda IN ('COP', 'USD', 'PEN')"}

@dp.table
@dp.expect("email_con_arroba", "email LIKE '%@%'")
@dp.expect_all_or_drop(REGLAS)
@dp.expect_or_fail("id_informado", "id_pedido IS NOT NULL")
def pedidos_plata():
    return spark.readStream.table("pedidos_bronce")
'''))

el.append(SALTO())
el.append(P("2. Cuarentena", "h1"))
el.append(figura(fig["cuarentena"], "Figura 2. Plata y cuarentena salen de las mismas reglas.", 16))
el.append(codigo('''
TODAS = " AND ".join(f"({c})" for c in REGLAS.values())

@dp.table
def pedidos_cuarentena():
    return (spark.readStream.table("pedidos_bronce")
            .filter(f"NOT ({TODAS})"))
'''))
el += lista([
    "La condición de la cuarentena es exactamente la inversa: plata + cuarentena = bronce.",
    "Guarda el motivo (un array con las reglas incumplidas) para corregir y reenviar" +
    L("Patrones", DBX + "ldp/expectation-patterns") + ".",
    "Alternativa: una sola tabla con una columna es_valido y vistas encima.",
])

el.append(P("3. Cuando una regla detiene el pipeline", "h1"))
el.append(P("Con expect_or_fail, una sola fila mala hace fallar la actualización y no se confirma nada (ni las filas "
            "buenas). El checkpoint no avanza, así que al corregir el origen o cambiar la acción (por configuración "
            "del pipeline, sin tocar el código) el lote se procesa entero."))
el.append(caja("alerta", "expect_or_fail es para lo excepcional y grave. Si el error llega todos los días, el pipeline "
                         "se cae todos los días: usa drop y vigila la tasa."))

el.append(SALTO())
el.append(P("4. El event log", "h1"))
el += tabla(["event_type", "Para qué"], [
    ["create_update / update_progress", "Inicio y estados de cada actualización (RUNNING, COMPLETED, FAILED)"],
    ["flow_progress", "Filas, backlog y data_quality.expectations (passed / failed por regla)"],
    ["flow_definition / dataset_definition", "Esquema y linaje (input_datasets, output_dataset)"],
    ["planning_information", "Por qué una MV se refrescó completa o de forma incremental"],
    ["user_action", "Quién inició, cambió o borró el pipeline"],
    ["cluster_resources / autoscale", "Recursos y escalado (pipelines con clúster)"],
], anchos=[2.4, 4.2])
el.append(codigo('''
SELECT e.name, SUM(e.passed_records) passed, SUM(e.failed_records) failed
FROM (SELECT explode(from_json(
        details:flow_progress.data_quality.expectations,
        'array<struct<name:string, dataset:string,
                      passed_records:bigint, failed_records:bigint>>')) e
      FROM event_log('<id del pipeline>')
      WHERE event_type = 'flow_progress')
GROUP BY ALL;
'''))
el += lista([
    "event_log() acepta el id del pipeline o TABLE(una_tabla_del_pipeline).",
    "Publica el event log en Unity Catalog para darle acceso a otros equipos" +
    L("Event log", DBX + "ldp/monitor-event-logs") + ".",
    "El event log guarda métricas y errores, no las filas descartadas.",
])

el.append(P("5. Salud del pipeline", "h1"))
el += lista([
    "Notificaciones del pipeline ante fallos (correo, destinos de notificación).",
    "Alertas de Databricks SQL sobre la tasa de fallos por regla del event log (Bloque 15).",
    "Duración (update_progress) y backlog (flow_progress.metrics.backlog_bytes).",
    "Vista global en las tablas de sistema system.lakeflow (Bloque 16).",
])
el.append(caja("examen", "expect avisa · expect_or_drop descarta · expect_or_fail falla la actualización. Métricas de "
                         "calidad: event_type = 'flow_progress'. Linaje: flow_definition. Errores: level = 'ERROR'."))
el.append(caja("bien", "Reglas en un diccionario reutilizado en plata y cuarentena · fail solo para lo grave · alertas "
                       "sobre la tasa de fallos · event log en Unity Catalog."))
el.append(caja("mal", "fail para errores diarios · cuarentena escrita a mano · buscar filas en el event log · revisar "
                      "la interfaz a mano cada mañana."))
el += seccion_casos_pdf(11, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Expectativa", "Expectation", "Regla de calidad con nombre sobre cada fila"],
    ["Cuarentena", "Quarantine", "Tabla con las filas que no cumplen y su motivo"],
    ["Registro de eventos", "Event log", "Tabla con todo lo que pasa en un pipeline"],
    ["Linaje", "Lineage", "De qué tablas se alimenta cada tabla"],
    ["Acumulado pendiente", "Backlog", "Datos que el streaming aún no procesó"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Manage data quality with pipeline expectations</i>. " + LK("docs.databricks.com", DBX + "ldp/expectations"),
    "Databricks. <i>Expectation recommendations and advanced patterns</i>. " +
    LK("docs.databricks.com", DBX + "ldp/expectation-patterns"),
    "Databricks. <i>Pipeline event log</i>. " + LK("docs.databricks.com", DBX + "ldp/monitor-event-logs"),
])

construir(DESTINO, el, "Bloque 11 - Expectations y event log", "Bloque 11 · Expectations, cuarentena y event log")
