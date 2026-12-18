"""Construye la guía teórica en PDF del Bloque 19 (Declarative Automation Bundles y CLI)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_19 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_19_bundles" / "B19_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 19<br/>Declarative Automation Bundles", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B19_teoria_bundles</b>, que escribe un bundle real y muestra su configuración "
            "resuelta para cada target. Objetivos del examen 5.2, 5.3 y 5.4."))

el.append(P("1. ¿Qué es un bundle?", "h1"))
el.append(P("Un <b>bundle</b> describe como código (YAML) los recursos de Databricks y el código que usan, para "
            "desplegarlos igual en varios entornos" + L("Bundles", DBX + "dev-tools/bundles/") + ". Nombre actual: "
            "<b>Declarative Automation Bundles</b>; antes, <b>Databricks Asset Bundles (DABs)</b>."))
el.append(codigo('''
ventas_etl/
  databricks.yml           # configuración principal, en la raíz
  resources/ventas.job.yml # recursos: <nombre>.<tipo>.yml
  src/bronce.py            # código
  .databricks/             # estado local (no va a Git)
'''))

el.append(P("2. databricks.yml", "h1"))
el.append(codigo('''
bundle:
  name: ventas_etl
include:
  - resources/*.yml
variables:
  esquema:
    default: ventas_dev
targets:
  dev:
    mode: development
    default: true
  prod:
    mode: production
    workspace:
      root_path: /Workspace/Shared/.bundle/${bundle.name}/${bundle.target}
    variables:
      esquema: ventas
    run_as:
      service_principal_name: <id-de-aplicacion>
'''))
el += tabla(["Sección", "Uso"], [
    ["bundle", "name (obligatorio), git, deployment"],
    ["include", "Archivos o patrones con más configuración"],
    ["variables", "Variables propias: description, default, lookup, type: complex"],
    ["workspace", "host, profile, root_path"],
    ["resources", "jobs, pipelines, dashboards, schemas, volumes, apps..."],
    ["targets", "Entornos que sobrescriben todo lo anterior"],
    ["run_as / permissions", "Identidad de ejecución y permisos de lo desplegado"],
], anchos=[1.6, 4.4])
el.append(P("Sustituciones: ${bundle.name}, ${bundle.target}, ${workspace.current_user.userName}, "
            "${workspace.root_path}, ${var.x}, ${resources.jobs.clave.id}. Raíz por defecto: "
            "/Workspace/Users/&lt;usuario&gt;/.bundle/&lt;bundle&gt;/&lt;target&gt;" +
            L("Configuration", DBX + "dev-tools/bundles/settings") + "."))

el.append(SALTO())
el.append(P("3. Recursos", "h1"))
el.append(codigo('''
resources:
  jobs:
    ventas_diario:                 # clave dentro del bundle
      name: ventas_diario          # nombre en el workspace
      parameters:
        - name: esquema
          default: ${var.esquema}
      tasks:
        - task_key: bronce
          notebook_task:
            notebook_path: ../src/bronce.py   # relativa a ESTE archivo
'''))
el += lista([
    "Mismos campos que la API de Jobs; sin clúster definido, las tareas usan serverless" +
    L("Resources", DBX + "dev-tools/bundles/resources") + ".",
    "Las rutas relativas se resuelven respecto al YAML donde están escritas.",
    "Pipelines: catalog, schema, serverless, libraries (glob); un job los lanza con pipeline_task y "
    "${resources.pipelines.clave.id}.",
])

el.append(P("4. Variables y precedencia", "h1"))
el.append(figura(fig["precedencia"], "Figura 1. Precedencia de los valores de una variable.", 16))
el.append(codigo('''
databricks bundle deploy -t prod --var="esquema=ventas_v2"   # 1
export BUNDLE_VAR_esquema=ventas_v2                          # 2
.databricks/bundle/prod/variable-overrides.json              # 3
'''))
el.append(P("Sin valor en ningún origen, validate falla. lookup obtiene el ID de un objeto por su nombre (warehouse, "
            "cluster_policy...)" + L("Variables", DBX + "dev-tools/bundles/variables") + "."))

el.append(SALTO())
el.append(P("5. Targets y modos", "h1"))
el.append(figura(fig["targets"], "Figura 2. Un bundle desplegado en tres targets.", 16))
el += tabla(["development", "production"], [
    ["Prefijo [dev usuario] y etiqueta dev", "Nombres tal cual"],
    ["Programaciones y disparadores en pausa", "Programaciones activas"],
    ["Pipelines development: true", "Valida development: false"],
    ["Concurrencia y --cluster-id permitidos", "Sin sobrescribir el clúster"],
    ["Sin bloqueo de despliegue", "run_as y permissions; root_path no personal; git.branch"],
], anchos=[3.0, 3.0])
el.append(P("Lo que se escribe en un target se fusiona con la definición base" +
            L("Deployment modes", DBX + "dev-tools/bundles/deployment-modes") + "."))

el.append(P("6. La CLI", "h1"))
el.append(figura(fig["ciclo"], "Figura 3. Ciclo de vida de un bundle.", 16))
el += tabla(["Comando", "Qué hace"], [
    ["bundle init default-python", "Proyecto desde plantilla"],
    ["bundle validate -t dev", "Comprueba y muestra la config resuelta (--output json)"],
    ["bundle deploy -t dev", "Sube archivos; crea o actualiza recursos (no ejecuta)"],
    ["bundle run -t dev clave", "Ejecuta un job o pipeline desplegado"],
    ["bundle summary -t dev", "Lista lo desplegado"],
    ["bundle destroy -t dev", "Borra lo desplegado por el target"],
    ["bundle generate job --existing-job-id N", "Trae un job existente al bundle"],
], anchos=[2.8, 3.2])
el.append(P("Autenticación: perfil (databricks auth login) o variables DATABRICKS_HOST + token o credenciales de "
            "service principal" + L("Bundle commands", DBX + "dev-tools/cli/bundle-commands") + "."))

el.append(SALTO())
el.append(P("7. CI/CD", "h1"))
el.append(codigo('''
on:
  push:
    branches: [main]
steps:
  - uses: actions/checkout@v4
  - uses: databricks/setup-cli@main
  - run: databricks bundle deploy -t prod
    env:
      DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
      DATABRICKS_CLIENT_ID: ${{ secrets.SP_CLIENT_ID }}
      DATABRICKS_CLIENT_SECRET: ${{ secrets.SP_CLIENT_SECRET }}
'''))
el.append(P("Pull request → validate y pruebas; merge a main → deploy a prod con service principal" +
            L("CI/CD", DBX + "dev-tools/ci-cd/") + "."))

el.append(P("8. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Variables para catálogo, esquema y warehouse · dev en modo development · prod con run_as de "
                       "service principal · validate en cada pull request · .databricks/ en .gitignore."))
el.append(caja("mal", "Editar a mano un job desplegado (se sobrescribe) · secretos en el YAML · copiar YAML por "
                      "entorno en vez de targets · desplegar prod desde un portátil."))
el.append(caja("examen", "--var > BUNDLE_VAR_ > overrides > target > default. development: prefijo y pausa. "
                         "validate no despliega; deploy no ejecuta; run por clave; destroy borra."))

el.append(P("9. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Paquete", "Bundle", "Proyecto con recursos y código"],
    ["Destino / entorno", "Target", "Dónde y cómo se despliega"],
    ["Desplegar", "Deploy", "Crear o actualizar recursos"],
    ["Sobrescritura", "Override", "Valor que reemplaza otro"],
    ["Plantilla", "Template", "Punto de partida de bundle init"],
    ["Entidad de servicio", "Service principal", "Identidad no humana para automatizar"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("10. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>What are Declarative Automation Bundles?</i> " + LK("docs.databricks.com", DBX + "dev-tools/bundles/"),
    "Databricks. <i>Bundle configuration</i>. " + LK("docs.databricks.com", DBX + "dev-tools/bundles/settings"),
    "Databricks. <i>Bundle examples</i>. " + LK("github.com/databricks/bundle-examples",
                                                 "https://github.com/databricks/bundle-examples"),
])

construir(DESTINO, el, "Bloque 19 - Declarative Automation Bundles", "Bloque 19 · Bundles")
