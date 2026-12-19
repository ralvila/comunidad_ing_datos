"""Construye el notebook de teoría del Bloque 21 · Despliegue: bundles, CLI, REST API y CI/CD."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B21
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 21
nb = Notebook()
cabecera(nb, N, "3 horas", [
    "Leer y escribir un `databricks.yml`: **recursos**, **variables**, **artifacts** y **targets**.",
    "Distinguir los modos **development** y **production** y usar `run_as` con *service principals*.",
    "Usar los comandos `bundle init / validate / plan / deploy / run / destroy / deployment bind / generate`.",
    "Automatizar con la **CLI** y la **REST API**, incluidos los Git folders.",
    "Diseñar un flujo de **CI/CD** con ramas, *pull requests* y GitHub Actions.",
], [
    "Preparación del entorno",
    "Qué es un bundle",
    "Anatomía de databricks.yml",
    "Targets, variables y sustituciones",
    "Modos development y production",
    "Comandos del ciclo de vida",
    "Recursos que ya existen: generate y bind",
    "CLI y REST API",
    "Git folders y CI/CD",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b21", PREP_B21, """
Sin una cuenta de Databricks con la CLI configurada no podemos desplegar de verdad, así que la preparación trae un
`databricks.yml` completo (`BUNDLE_YML`) y un **emulador** con las mismas reglas que la CLI para lo que importa en el
examen: `validar` (como `bundle validate`), `resolver` (la configuración final de un target), `plan` y `desplegar`
(como `bundle plan` y `deploy`), `vincular` (`deployment bind`), `destruir` (`destroy`) y `api(...)` (REST API con la
forma real de las respuestas). `ESTADO` es el "workspace": lo desplegado en cada target.

Al final de cada sección verás el **comando real** equivalente.
""")

# 2
nb.md(f"""
## 2. Qué es un bundle

Un **bundle** (*Declarative Automation Bundles*, antes *Databricks Asset Bundles*, DABs) describe en archivos YAML,
versionados en Git, los **recursos** de un proyecto (jobs, pipelines, dashboards, apps, modelos, esquemas,
volúmenes…) y **cómo desplegarlos** en cada entorno{sup(1)}. La CLI los valida, construye los artefactos (wheels),
sube los archivos y crea o actualiza los recursos.

* **Infraestructura como código**: la misma definición para dev, staging y prod, revisada en *pull requests*.
* El estado de lo desplegado se guarda en el workspace (dentro de `root_path`): el siguiente `deploy` **actualiza**,
  no duplica.
* Se puede desplegar desde la CLI local, desde el CI o desde el propio workspace.
""" + refs([(1, "What are Declarative Automation Bundles?", DBX + "dev-tools/bundles/")]))
casos(nb, N, "herramienta")

# 3
nb.md("""
## 3. Anatomía de databricks.yml

| Mapeo | Para qué |
|---|---|
| `bundle` | `name` (obligatorio), versión de la CLI, configuración de Git |
| `include` | Otros YAML del bundle (`resources/*.yml`) |
| `variables` | Valores parametrizables con `default` y `description` |
| `artifacts` | Qué construir antes de desplegar (por ejemplo un wheel) |
| `resources` | `jobs`, `pipelines`, `dashboards`, `apps`, `schemas`, `volumes`… con su configuración de API |
| `workspace` | `host`, `root_path`, `file_path` |
| `run_as`, `permissions` | Identidad de ejecución y permisos de los recursos |
| `targets` | Entornos (`dev`, `prod`) que **sobrescriben** lo anterior |

La configuración de cada recurso es la misma que su **REST API** (un job del bundle tiene `tasks`, `schedule`,
`environments`… como en la Jobs API 2.2 del Bloque 14). Las rutas son **relativas al archivo YAML**.
""")
nb.code('''
b = cargar()
print("Recursos:", {tipo: list(r) for tipo, r in b["resources"].items()})
print("Targets:", list(b["targets"]), "| variables:", list(b["variables"]))
print("Errores de validación:", validar(b) or "ninguno")
''')
nb.code('''
roto = cargar()
roto["resources"]["jobs"]["ventas_diarias"]["tasks"][1]["depends_on"] = [{"task_key": "ingesta"}]
roto["resources"]["pipelines"]["ventas_plata"]["schema"] = "${var.esquema}"
del roto["targets"]["prod"]["run_as"], roto["targets"]["prod"]["permissions"]
for e in validar(roto):
    print("❌", e)
''')
nb.md("> Comando real: `databricks bundle validate -t prod` (y `-o json` para ver la configuración resuelta).")

# 4
nb.md(f"""
## 4. Targets, variables y sustituciones

* Un **target** fusiona sus mapeos sobre los de nivel superior: `workspace`, `resources`, `run_as`, `permissions`…
* **Variables**: `${{var.nombre}}`. Valor por orden de prioridad: `--var="nombre=valor"` en la CLI → variable de
  entorno `BUNDLE_VAR_nombre` → `variables` del target → `default`. Sin valor, el despliegue falla{sup(2)}.
* **Sustituciones** del propio bundle: `${{bundle.name}}`, `${{bundle.target}}`,
  `${{workspace.current_user.userName}}`, `${{workspace.current_user.short_name}}`, `${{resources.jobs.x.id}}`.
* `default: true` marca el target que se usa sin `-t`.
""" + refs([(2, "Substitutions and variables", DBX + "dev-tools/bundles/variables")]))
nb.code('''
for t in ("dev", "prod"):
    f = resolver(b, t)
    job, pipe = f["resources"]["jobs"]["ventas_diarias"], f["resources"]["pipelines"]["ventas_plata"]
    print(f"── {t}")
    print("  catálogo del pipeline:", pipe["catalog"], "| parámetro del job:", job["parameters"][0]["default"])
    print("  root_path:", f["workspace"]["root_path"])
print("Con --var:", resolver(b, "dev", variables={"catalogo": "sandbox_ana"})["resources"]["pipelines"]["ventas_plata"]["catalog"])
''')

# 5
nb.md(f"""
## 5. Modos development y production

| | `mode: development` | `mode: production` |
|---|---|---|
| Nombres | Prefijo `[dev <usuario>]` y etiqueta `dev` | Sin cambios |
| Programaciones y triggers | **En pausa** | Activos |
| Ejecuciones concurrentes | Permitidas | Las del job |
| Pipelines | `development: true` | Valida `development: false` |
| Cluster | Se puede forzar con `--cluster-id` | No se permite |
| Git | — | Valida que la rama sea `git.branch` (o `--force`) |
| Identidad | Tu usuario | Recomienda `run_as` con **service principal** |

Sin service principal, production exige `run_as` y `permissions` explícitos y que las rutas no apunten a un
usuario{sup(3)}. Los `presets` permiten ajustar estos comportamientos.
""" + refs([(3, "Bundle deployment modes", DBX + "dev-tools/bundles/deployment-modes")]))
nb.code('''
dev = resolver(b, "dev")
prod = resolver(b, "prod")
for nombre, f in (("dev", dev), ("prod", prod)):
    j = f["resources"]["jobs"]["ventas_diarias"]
    print(f"{nombre:4s} nombre={j['name']!r:40s} programación={j['schedule']['pause_status']:8s} "
          f"run_as={f.get('run_as', {}).get('service_principal_name', '(usuario)')}")
try:
    resolver(b, "prod", rama="feature/nuevo-kpi")
except ValueError as e:
    print("❌", e)
''')
casos(nb, N, "modo")

# 6
nb.md("""
## 6. Comandos del ciclo de vida

| Comando | Qué hace |
|---|---|
| `databricks bundle init [plantilla]` | Crea un proyecto desde una plantilla (`default-python`, `default-sql`, `dbt-sql`…) |
| `databricks bundle validate -t dev` | Comprueba la sintaxis y las referencias |
| `databricks bundle plan -t dev` | Muestra qué se crearía, actualizaría o borraría |
| `databricks bundle deploy -t dev` | Construye artefactos, sube archivos y crea o actualiza recursos |
| `databricks bundle run -t dev ventas_diarias` | Ejecuta un job o pipeline del bundle (`--params`, `--full-refresh`) |
| `databricks bundle summary` | Recursos desplegados con sus enlaces |
| `databricks bundle destroy -t dev` | Borra lo desplegado (`--auto-approve` en CI) |

El despliegue es **idempotente**: volver a desplegar sin cambios no hace nada; cambiar el YAML actualiza el recurso
existente; quitar un recurso del YAML lo **borra** en el siguiente `deploy`.
""")
nb.code('''
print("1.ª vez:", desplegar(b, "dev"))
print("Sin cambios:", plan(b, "dev"))
b2 = cargar()
b2["resources"]["jobs"]["ventas_diarias"]["schedule"]["quartz_cron_expression"] = "0 30 5 * * ?"
del b2["resources"]["pipelines"]["ventas_plata"]
print("Tras editar:", desplegar(b2, "dev"))
print("IDs en dev:", {k: v["id"] for k, v in ESTADO["dev"].items()})
''')

# 7
nb.md("""
## 7. Recursos que ya existen: generate y bind

Si un job se creó a mano en la interfaz, no hace falta borrarlo para pasar a bundles:

1. `databricks bundle generate job --existing-job-id 123` escribe su YAML (y descarga sus notebooks).
2. `databricks bundle deployment bind ventas_diarias 123 -t prod` vincula la clave del bundle con el job existente:
   el siguiente `deploy` lo **actualiza** en lugar de crear otro (conserva su historial de ejecuciones).
3. `deployment unbind` deshace el vínculo sin borrar el recurso.
""")
nb.code('''
existente = resolver(b, "prod")["resources"]["jobs"]["ventas_diarias"]
vincular("prod", "jobs.ventas_diarias", 123, {**existente, "name": "ventas (creado a mano)"})
print(plan(b, "prod"))
print(desplegar(b, "prod"), "→ id del job en prod:", ESTADO["prod"]["jobs.ventas_diarias"]["id"])
''')

# 8
nb.md(f"""
## 8. CLI y REST API

Todo lo que hace la interfaz está en la **REST API** (`https://<workspace>/api/...`), y la **CLI** de Databricks y
el **SDK** de Python la envuelven{sup(4)}:

| Tarea | REST API | CLI |
|---|---|---|
| Listar jobs | `GET /api/2.2/jobs/list` | `databricks jobs list` |
| Ejecutar un job | `POST /api/2.2/jobs/run-now` `{{"job_id": ..., "job_parameters": {{...}}}}` | `databricks jobs run-now 123` |
| Estado de una ejecución | `GET /api/2.2/jobs/runs/get?run_id=...` | `databricks jobs get-run 456` |
| Iniciar un pipeline | `POST /api/2.0/pipelines/{{id}}/updates` | `databricks pipelines start-update <id>` |
| Cambiar la rama de un Git folder | `PATCH /api/2.0/repos/{{id}}` `{{"branch": "main"}}` | `databricks repos update <id> --branch main` |

Autenticación: OAuth (usuario: U2M; **service principal: M2M**) o tokens personales. En automatización, service
principal con OAuth o federación de identidad (OIDC) desde el CI.
""" + refs([(4, "Databricks REST API reference", "https://docs.databricks.com/api/workspace/introduction")]))
nb.code('''
jobs = api("GET", "/api/2.2/jobs/list", target="prod")["jobs"]
print(jobs)
run = api("POST", "/api/2.2/jobs/run-now", {"job_id": jobs[0]["job_id"], "job_parameters": {"catalogo": "prod_ventas"}},
          target="prod")
print(run, "→", api("GET", "/api/2.2/jobs/runs/get", {"run_id": run["run_id"]})["state"])
print(api("POST", "/api/2.2/jobs/run-now", {"job_id": 999}, target="prod"))
''')
nb.code('''
USAR_API_REAL = False   # True en Databricks para listar tus jobs con el SDK
if EN_DATABRICKS and USAR_API_REAL:
    from databricks.sdk import WorkspaceClient
    w = WorkspaceClient()
    for j in itertools.islice(w.jobs.list(), 5):
        print(j.job_id, j.settings.name)
else:
    print("Con el SDK: WorkspaceClient().jobs.run_now(job_id=..., job_parameters={...})")
''')

# 9
nb.md("""
## 9. Git folders y CI/CD

**Git folders** (antes *Repos*) clonan un repositorio en el workspace: ramas, *commit*, *push*, *pull* y *merge*
desde la interfaz. Son el lugar para **desarrollar**; el despliegue a producción lo hace el **CI/CD** con bundles.

Un flujo típico:

1. Cada persona trabaja en una rama en su Git folder y despliega su copia con `bundle deploy -t dev`.
2. Abre un *pull request*: el CI ejecuta las pruebas (Bloque 19) y `bundle validate`.
3. Al fusionar en `main`: el CI despliega a `staging`, corre pruebas de integración y despliega a `prod`
   (`mode: production`, `run_as` service principal, `git.branch: main`).

```yaml
# .github/workflows/deploy.yml
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: prod
    steps:
      - uses: actions/checkout@v4
      - uses: databricks/setup-cli@main
      - run: databricks bundle validate -t prod
      - run: databricks bundle deploy -t prod --auto-approve
        env:
          DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
          DATABRICKS_CLIENT_ID: ${{ secrets.SP_CLIENT_ID }}
          DATABRICKS_CLIENT_SECRET: ${{ secrets.SP_CLIENT_SECRET }}
```
""")
nb.code('''
print(api("PATCH", "/api/2.0/repos/4242", {"branch": "main"}))
print("Destruir dev (entorno temporal):", destruir("dev"))
''')
casos(nb, N, "cicd")

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Un bundle por proyecto en Git; targets dev / staging / prod.
* Producción con `mode: production`, `run_as` de un service principal, `git.branch` y permisos explícitos.
* `validate` en cada PR y despliegue desde el CI, nunca desde un portátil.
* Recursos existentes: `generate` + `deployment bind`.

**❌ Malas prácticas**

* Editar a mano en la interfaz recursos gestionados por un bundle (el siguiente `deploy` los sobrescribe).
* Tokens personales en el CI.
* Valores de entorno escritos a mano en cada recurso en lugar de variables.
* `destroy` en entornos permanentes.

**🎯 Tips para el examen**

* `databricks.yml`: `bundle`, `variables`, `artifacts`, `resources`, `targets`, `run_as`, `permissions`.
* development: prefijo `[dev usuario]`, programaciones en pausa; production: rama, run_as, sin `--cluster-id`.
* Orden de variables: `--var` → `BUNDLE_VAR_x` → target → default.
* `validate`, `plan`, `deploy`, `run`, `destroy`, `generate`, `deployment bind`.
* Jobs API 2.2: `jobs/run-now`, `runs/get`; Repos API: `PATCH /api/2.0/repos/{id}`.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Un target de staging", """
Añade un target `staging` (modo production, rama `main`, catálogo `stg_ventas`, mismo service principal) y muestra el
catálogo del pipeline y la programación del job.
""", """
Los targets solo declaran lo que cambia; el resto se hereda del nivel superior.
""", '''
b3 = cargar()
b3["targets"]["staging"] = {**b3["targets"]["prod"], "variables": {"catalogo": "stg_ventas"}}
f = resolver(b3, "staging")
print(f["resources"]["pipelines"]["ventas_plata"]["catalog"], f["resources"]["jobs"]["ventas_diarias"]["schedule"])
''')
resuelto(nb, "🟡", 2, "Variable obligatoria", """
Declara una variable `warehouse_id` **sin default**, úsala en el job y comprueba qué pasa al resolver `dev` sin valor
y con `--var`.
""", """
Sin `default`, el valor debe llegar por el target, `--var` o `BUNDLE_VAR_warehouse_id`.
""", '''
b4 = cargar()
b4["variables"]["warehouse_id"] = {"description": "SQL warehouse"}
b4["resources"]["jobs"]["ventas_diarias"]["tags"] = {"warehouse": "${var.warehouse_id}"}
try:
    resolver(b4, "dev")
except ValueError as e:
    print("❌", e)
print(resolver(b4, "dev", variables={"warehouse_id": "abc123"})["resources"]["jobs"]["ventas_diarias"]["tags"])
''')
resuelto(nb, "🔴", 3, "Qué hará el despliegue", """
Con dev desplegado, añade una tarea `publicar` que dependa de `transformar` y muestra el plan.
""", """
Cambiar un recurso existente = `update`; el job conserva su id y su historial.
""", '''
desplegar(b, "dev")
b5 = cargar()
b5["resources"]["jobs"]["ventas_diarias"]["tasks"].append(
    {"task_key": "publicar", "depends_on": [{"task_key": "transformar"}], "notebook_task": {"notebook_path": "../src/publicar.ipynb"}})
print(validar(b5) or "válido", "→", [c for c in plan(b5, "dev") if c[0] != "skip"])
''')
resuelto(nb, "🟣", 4, "Lanzar y seguir desde fuera", """
Con la REST API emulada, lanza en prod el job `ventas_diarias` con `catalogo = prod_ventas` y devuelve su
`result_state`.
""", """
Busca el id en `jobs/list` por nombre: los ids cambian entre workspaces, los nombres del bundle no.
""", '''
desplegar(b, "prod")
jid = next(j["job_id"] for j in api("GET", "/api/2.2/jobs/list", target="prod")["jobs"]
           if j["settings"]["name"] == "ventas-diarias")
rid = api("POST", "/api/2.2/jobs/run-now", {"job_id": jid, "job_parameters": {"catalogo": "prod_ventas"}}, target="prod")
print(api("GET", "/api/2.2/jobs/runs/get", {"run_id": rid["run_id"]})["state"]["result_state"])
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Un bundle describe recursos y entornos en YAML versionado; la CLI valida, planifica, despliega y ejecuta.",
    "Targets fusionan configuración; variables por --var, BUNDLE_VAR_, target o default.",
    "development: prefijo y programaciones en pausa; production: rama, run_as de service principal, permisos.",
    "Recursos existentes: generate y deployment bind. REST API, CLI y SDK para todo lo demás.",
    "CI/CD: pruebas y validate en el PR; deploy a staging y prod desde main con un service principal.",
])
nb.guardar(notebook_teoria(N))
