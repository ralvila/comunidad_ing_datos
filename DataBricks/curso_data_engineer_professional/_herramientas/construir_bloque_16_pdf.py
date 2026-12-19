"""Construye la guía teórica en PDF del Bloque 16 (tablas del sistema)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_16 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(16) / "B16_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 16<br/>Tablas del sistema", "Costo, ejecuciones, auditoría, linaje y consultas en SQL",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B16_teoria_tablas_sistema</b>, que consulta copias de las tablas del sistema con las "
            "mismas columnas (o las reales, si tienes acceso). Cubre los objetivos 4.1 y 8.1."))

el.append(P("1. El catálogo system", "h1"))
el += tabla(["Esquema", "Tablas", "Responde a"], [
    ["billing", "usage, list_prices", "Costo"],
    ["lakeflow", "jobs, job_tasks, job_run_timeline, job_task_run_timeline, pipelines, pipeline_update_timeline",
     "Ejecuciones"],
    ["access", "audit, table_lineage, column_lineage", "Quién hizo qué; linaje"],
    ["compute", "clusters, node_types, warehouses, warehouse_events", "Cómputo"],
    ["query", "history", "Consultas"],
    ["storage", "predictive_optimization_operations_history", "Mantenimiento"],
], anchos=[1.3, 3.6, 1.7])
el += lista([
    "Solo lectura; retraso de horas; la mayoría regionales con 395 días; billing global e indefinida" +
    L("System tables", DBX + "admin/system-tables/") + ".",
    "lakeflow.jobs y pipelines: una fila por cambio (change_time, delete_time): toma la última por id.",
])

el.append(SALTO())
el.append(P("2. Costo", "h1"))
el.append(figura(fig["costo"], "Figura 1. El join correcto para calcular costos.", 16))
el.append(codigo('''
SELECT u.usage_metadata.job_id, SUM(u.usage_quantity *
       CAST(p.pricing.effective_list.default AS DOUBLE)) AS usd
FROM system.billing.usage u JOIN system.billing.list_prices p
  ON u.sku_name = p.sku_name AND u.cloud = p.cloud
 AND u.usage_end_time >= p.price_start_time
 AND (p.price_end_time IS NULL OR u.usage_end_time < p.price_end_time)
GROUP BY ALL;
'''))
el += lista([
    "usage_metadata: job_id, job_run_id, warehouse_id, cluster_id, dlt_pipeline_id. identity_metadata.run_as" +
    L("Billing", DBX + "admin/system-tables/billing") + ".",
    "custom_tags para repartir por equipo; billing_origin_product y product_features para el tipo.",
    "Unir solo por SKU duplica filas si el precio cambió.",
])

el.append(P("3. Ejecuciones", "h1"))
el.append(figura(fig["timeline"], "Figura 2. job_run_timeline tiene una fila por hora de ejecución.", 16))
el.append(P("Agrupa por run_id; result_state solo en la última fila" + L("Jobs tables", DBX + "admin/system-tables/jobs") +
            ". Une con lakeflow.jobs (última versión) para el nombre."))

el.append(SALTO())
el.append(P("4. Auditoría, linaje y consultas", "h1"))
el += lista([
    "access.audit: event_time, user_identity.email, service_name, action_name, request_params, response.status_code, "
    "source_ip_address. Registra acciones, no datos.",
    "access.table_lineage / column_lineage: origen, destino, entity_type, entity_id. Recorre destinos para el impacto.",
    "query.history: executed_by, statement_text, execution_status, total_duration_ms, read_bytes.",
])
el.append(P("5. Permisos", "h1"))
el.append(codigo('''
GRANT USE CATALOG ON CATALOG system TO `finops`;
GRANT USE SCHEMA ON SCHEMA system.billing TO `finops`;
GRANT SELECT ON TABLE system.billing.usage TO `finops`;
'''))
el.append(P("Por defecto solo los admins de la cuenta; un admin de la cuenta y del metastore concede. Vistas para dar "
            "acceso parcial."))
el.append(caja("examen", "Join de costo por SKU + nube + vigencia · job_run_timeline por horas · lakeflow.jobs SCD · "
                         "audit con service_name/action_name/status_code · solo lectura y con retraso."))
el.append(caja("bien", "Etiquetas obligatorias · vistas para cada equipo · alertas sobre costo y auditoría."))
el.append(caja("mal", "Join solo por SKU · contar filas como ejecuciones · SELECT a todo system · esperar tiempo real."))
el += seccion_casos_pdf(16, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Uso facturable", "Billable usage", "Consumo en DBU por SKU"],
    ["Precio de lista", "List price", "Precio público de cada SKU con su vigencia"],
    ["Registro de auditoría", "Audit log", "Acciones de los usuarios en la cuenta"],
    ["Linaje", "Lineage", "Qué tabla se leyó para escribir cuál"],
    ["Etiqueta personalizada", "Custom tag", "Clave-valor para repartir costos"],
], anchos=[1.8, 1.9, 2.3])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Monitor account activity with system tables</i>. " + LK("docs.databricks.com", DBX + "admin/system-tables/"),
    "Databricks. <i>Billable usage system table reference</i>. " + LK("docs.databricks.com", DBX + "admin/system-tables/billing"),
    "Databricks. <i>Jobs system table reference</i>. " + LK("docs.databricks.com", DBX + "admin/system-tables/jobs"),
])

construir(DESTINO, el, "Bloque 16 - Tablas del sistema", "Bloque 16 · Tablas del sistema para costo, auditoría y carga")
