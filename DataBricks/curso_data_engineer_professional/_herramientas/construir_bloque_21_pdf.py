"""Construye la guía teórica en PDF del Bloque 21 (bundles, CLI, REST API y CI/CD)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_21 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(21) / "B21_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 21<br/>Despliegue: bundles, CLI, REST API y CI/CD",
              "Declarative Automation Bundles, targets, modos, comandos, API y Git folders",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B21_teoria_despliegue</b>, que valida, resuelve, planifica y despliega un "
            "databricks.yml real con un emulador que sigue las reglas de la CLI, y usa la REST API con la forma real "
            "de sus respuestas. Cubre los objetivos 8.3 y 8.4."))

el.append(P("1. El bundle", "h1"))
el.append(figura(fig["bundle"], "Figura 1. Una definición, varios entornos.", 16))
el.append(codigo('''
bundle: {name: ventas}
variables:
  catalogo: {default: dev_ventas}
resources:
  jobs:
    ventas_diarias:
      name: ventas-diarias
      tasks:
        - task_key: ingestar
          notebook_task: {notebook_path: ../src/ingestar.ipynb}
targets:
  dev:  {mode: development, default: true}
  prod:
    mode: production
    git: {branch: main}
    variables: {catalogo: prod_ventas}
    run_as: {service_principal_name: <application-id>}
'''))
el += lista([
    "Declarative Automation Bundles (antes Databricks Asset Bundles): jobs, pipelines, dashboards, apps, esquemas, "
    "volúmenes… con la misma configuración que su REST API" + L("Bundles", DBX + "dev-tools/bundles/") + ".",
    "Variables: --var → BUNDLE_VAR_x → target → default" + L("Variables", DBX + "dev-tools/bundles/variables") + ".",
    "Sustituciones: ${bundle.name}, ${bundle.target}, ${workspace.current_user.short_name}, ${resources.jobs.x.id}.",
])

el.append(SALTO())
el.append(P("2. Modos", "h1"))
el += tabla(["", "development", "production"], [
    ["Nombres", "[dev usuario] + etiqueta dev", "Sin cambios"],
    ["Programaciones", "En pausa", "Activas"],
    ["Pipelines", "development: true", "Valida development: false"],
    ["--cluster-id", "Permitido", "No permitido"],
    ["Git", "—", "Valida git.branch (o --force)"],
    ["Identidad", "Tu usuario", "run_as service principal (o run_as + permissions)"],
], anchos=[1.6, 2.4, 3.0])
el.append(P("Fuente" + L("Deployment modes", DBX + "dev-tools/bundles/deployment-modes") +
            ". Los presets ajustan estos comportamientos."))

el.append(P("3. Comandos", "h1"))
el += tabla(["Comando", "Qué hace"], [
    ["bundle init", "Proyecto desde plantilla (default-python, default-sql…)"],
    ["bundle validate", "Sintaxis y referencias"],
    ["bundle plan", "Qué se crearía, actualizaría o borraría"],
    ["bundle deploy -t prod", "Construye, sube y crea/actualiza; quitar del YAML = borrar"],
    ["bundle run -t dev clave", "Ejecuta un job o pipeline (--params, --full-refresh)"],
    ["bundle destroy", "Borra lo desplegado"],
    ["bundle generate job --existing-job-id", "YAML de un job existente"],
    ["bundle deployment bind / unbind", "Vincula / desvincula un recurso existente"],
], anchos=[3.0, 4.0])

el.append(SALTO())
el.append(P("4. REST API y CLI", "h1"))
el += tabla(["Tarea", "REST API", "CLI"], [
    ["Listar jobs", "GET /api/2.2/jobs/list", "databricks jobs list"],
    ["Ejecutar", "POST /api/2.2/jobs/run-now", "databricks jobs run-now"],
    ["Estado", "GET /api/2.2/jobs/runs/get", "databricks jobs get-run"],
    ["Pipeline", "POST /api/2.0/pipelines/{id}/updates", "databricks pipelines start-update"],
    ["Git folder", "PATCH /api/2.0/repos/{id}", "databricks repos update"],
], anchos=[1.4, 3.0, 2.6])
el.append(P("Autenticación: OAuth U2M (personas) y M2M (service principals) o federación OIDC desde el CI" +
            LK(" REST API", "https://docs.databricks.com/api/workspace/introduction") + "."))

el.append(P("5. Git folders y CI/CD", "h1"))
el.append(figura(fig["cicd"], "Figura 2. De la rama a producción.", 16))
el.append(codigo('''
- uses: databricks/setup-cli@main
- run: databricks bundle validate -t prod
- run: databricks bundle deploy -t prod --auto-approve
  env:
    DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
    DATABRICKS_CLIENT_ID: ${{ secrets.SP_CLIENT_ID }}
    DATABRICKS_CLIENT_SECRET: ${{ secrets.SP_CLIENT_SECRET }}
'''))
el.append(caja("examen", "databricks.yml y sus mapeos · development vs production · orden de variables · validate/plan/"
                         "deploy/run/destroy/generate/bind · Jobs API 2.2 · Repos API · service principal en CI."))
el.append(caja("bien", "Bundle en Git · prod con run_as SP y git.branch · validate en PR · deploy desde el CI."))
el.append(caja("mal", "Editar en la interfaz recursos del bundle · tokens personales en CI · destroy en entornos "
                      "permanentes · valores de entorno sin variables."))
el += seccion_casos_pdf(21, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Paquete de despliegue", "Bundle", "Recursos y entornos descritos en YAML"],
    ["Entorno de destino", "Target", "dev, staging, prod: sobrescribe configuración"],
    ["Entidad de servicio", "Service principal", "Identidad no humana para automatizar"],
    ["Integración continua", "CI/CD", "Pruebas y despliegues automáticos desde Git"],
    ["Vincular", "Bind", "Hacer que el bundle gestione un recurso existente"],
], anchos=[1.9, 1.8, 2.7])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>What are Declarative Automation Bundles?</i> " + LK("docs.databricks.com", DBX + "dev-tools/bundles/"),
    "Databricks. <i>Bundle deployment modes</i>. " + LK("docs.databricks.com", DBX + "dev-tools/bundles/deployment-modes"),
    "Databricks. <i>bundle command group</i>. " + LK("docs.databricks.com", DBX + "dev-tools/cli/bundle-commands"),
    "Databricks. <i>REST API reference</i>. " + LK("docs.databricks.com", "https://docs.databricks.com/api/workspace/introduction"),
])

construir(DESTINO, el, "Bloque 21 - Despliegue: bundles, CLI, REST API y CI/CD", "Bloque 21 · Despliegue con bundles y CI/CD")
