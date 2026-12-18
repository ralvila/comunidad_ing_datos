"""Construye el notebook de teoría del Bloque 19 · Declarative Automation Bundles y CLI."""
from pathlib import Path

from codigo_bloques import PREP_B19
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_19_bundles" / "B19_teoria_bundles.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 19 · Declarative Automation Bundles y la CLI de Databricks

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Intermedio
**Tiempo estimado:** 3 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender qué es un **bundle** (antes *Databricks Asset Bundles*, DABs) y para qué sirve.
2. Leer y escribir `databricks.yml` y los archivos de **recursos** (jobs y pipelines).
3. Parametrizar con **variables** y conocer su **precedencia** (`--var`, `BUNDLE_VAR_`, archivo de sobrescritura,
   target, default).
4. Desplegar en varios entornos con **targets** y los modos **development** y **production**.
5. Usar la **CLI**: `bundle init`, `validate`, `deploy`, `run`, `summary`, `destroy` y `generate`.
6. Montar un flujo de **CI/CD** que valida y despliega el bundle automáticamente.

## 🧭 Relación con el examen

* Sección **5 · CI/CD (10 %)**: variables y sobrescrituras de bundles (5.2), despliegue en varios entornos (5.3) y
  CLI `validate`/`deploy` (5.4). Los Git folders (5.1) están en el Bloque 18.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es un bundle?
3. Estructura de un proyecto
4. `databricks.yml` por dentro
5. Recursos: jobs y pipelines
6. Variables y su precedencia
7. Targets y modos de despliegue
8. La CLI: del `init` al `destroy`
9. Bundles desde la interfaz del workspace
10. CI/CD con bundles
11. Buenas prácticas, malas prácticas y tips para el examen
12. Ejercicios con soluciones explicadas
13. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación define:

* `CARPETA_BUNDLES`: dónde escribimos los proyectos de bundle (en Databricks, dentro de tu carpeta de usuario, para
  que puedas abrirlos y desplegarlos desde la interfaz).
* `escribir_bundle(carpeta, archivos)`: crea un proyecto a partir de un diccionario `{ruta: contenido}`.
* `validar_bundle(carpeta, target, variables, entorno, usuario)`: una **imitación didáctica** de
  `databricks bundle validate` que devuelve la configuración **resuelta** (con variables sustituidas, targets
  aplicados y el efecto del modo *development*). Así ves exactamente lo que el comando calcula.
* `cli_disponible()`: indica si la CLI de Databricks está instalada donde ejecutas el notebook.
""")
nb.code('PREFIJO = "b19"')
nb.code(PREP_B19)

# 2
nb.md(f"""
## 2. ¿Qué es un bundle?

Un **bundle** es un proyecto que describe, **como código**, los recursos de Databricks (jobs, pipelines, dashboards,
volúmenes, esquemas, apps...) junto con el código fuente que usan{sup(1)}. Su nombre actual es **Declarative
Automation Bundles**; antes se llamaban **Databricks Asset Bundles** (DABs), nombre que verás en mucho material.

| Sin bundles | Con bundles |
|---|---|
| Creas el job a mano en la interfaz | El job está en un archivo YAML versionado en Git |
| Copias el job para producción y cambias cosas a mano | Un mismo proyecto, varios **targets** (dev, prod...) |
| Nadie sabe qué cambió ni cuándo | Cada cambio es un commit revisado en un *pull request* |
| Despliegue manual y con errores | `databricks bundle deploy -t prod` desde CI/CD |

La idea es **infraestructura como código** aplicada a Databricks: el bundle es la fuente de verdad, y la CLI crea o
actualiza los recursos para que coincidan con lo declarado (por debajo usa Terraform o, en versiones recientes, un
motor de despliegue directo).

Ciclo típico: **init → editar → validate → deploy → run → (destroy)**.
""" + refs([(1, "What are Declarative Automation Bundles?", DBX + "dev-tools/bundles/")]))

# 3
nb.md(f"""
## 3. Estructura de un proyecto

La plantilla por defecto (`databricks bundle init default-python`) genera algo así{sup(2)}:

```
ventas_etl/
├── databricks.yml          ← configuración principal (obligatoria, en la raíz)
├── resources/
│   └── ventas.job.yml      ← definición de recursos (convención: <nombre>.<tipo>.yml)
├── src/
│   ├── bronce.py           ← código: notebooks, scripts, SQL...
│   └── plata.py
└── .databricks/            ← estado local de la CLI (NO se sube a Git)
```

Creamos un proyecto así. Los notebooks `src/*.py` usan el formato *notebook source* de Databricks y reciben el
catálogo y el esquema como parámetros del job.
""" + refs([(2, "Bundle project templates", DBX + "dev-tools/bundles/templates")]))
nb.code('''
BUNDLE = CARPETA_BUNDLES / "ventas_etl"

DATABRICKS_YML = """
bundle:
  name: ventas_etl

include:
  - resources/*.yml

variables:
  catalogo:
    description: Catálogo de destino
    default: <CATALOGO>
  esquema:
    description: Esquema de destino
    default: b19_ventas_dev
  aviso:
    description: Correo que recibe los fallos
    default: equipo-datos@empresa.example

targets:
  dev:
    mode: development
    default: true

  prod:
    mode: production
    workspace:
      root_path: /Workspace/Shared/.bundle/${bundle.name}/${bundle.target}
    variables:
      esquema: b19_ventas
    run_as:
      user_name: ${workspace.current_user.userName}
    permissions:
      - level: CAN_VIEW
        group_name: users
""".replace("<CATALOGO>", CATALOGO)

JOB_YML = """
resources:
  jobs:
    ventas_diario:
      name: ventas_diario
      schedule:
        quartz_cron_expression: "0 0 6 * * ?"
        timezone_id: America/Bogota
        pause_status: UNPAUSED
      parameters:
        - name: catalogo
          default: ${var.catalogo}
        - name: esquema
          default: ${var.esquema}
      email_notifications:
        on_failure:
          - ${var.aviso}
      tasks:
        - task_key: bronce
          notebook_task:
            notebook_path: ../src/bronce.py
        - task_key: plata
          depends_on:
            - task_key: bronce
          notebook_task:
            notebook_path: ../src/plata.py
"""

BRONCE_PY = """# Databricks notebook source
catalogo = dbutils.widgets.get("catalogo")
esquema = dbutils.widgets.get("esquema")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalogo}.{esquema}")
spark.sql(f\\"\\"\\"CREATE OR REPLACE TABLE {catalogo}.{esquema}.ventas_bronce AS
SELECT * FROM VALUES (1, 'tienda', 120.0), (2, 'web', 80.5), (3, 'web', 42.0) AS t(id, canal, total)\\"\\"\\")
"""

PLATA_PY = """# Databricks notebook source
catalogo = dbutils.widgets.get("catalogo")
esquema = dbutils.widgets.get("esquema")
spark.sql(f\\"\\"\\"CREATE OR REPLACE TABLE {catalogo}.{esquema}.ventas_por_canal AS
SELECT canal, SUM(total) AS total FROM {catalogo}.{esquema}.ventas_bronce GROUP BY canal\\"\\"\\")
"""

archivos = escribir_bundle(BUNDLE, {
    "databricks.yml": DATABRICKS_YML,
    "resources/ventas.job.yml": JOB_YML,
    "src/bronce.py": BRONCE_PY,
    "src/plata.py": PLATA_PY,
    ".gitignore": ".databricks/\\n",
})
print("Proyecto en", BUNDLE)
for a in archivos:
    print("  ", a)
''')

# 4
nb.md(f"""
## 4. `databricks.yml` por dentro

Las secciones de nivel superior más usadas{sup(3)}:

| Sección | Para qué |
|---|---|
| `bundle` | `name` (obligatorio) y opciones como `git`, `deployment` |
| `include` | Lista de archivos o patrones (*glob*) con más configuración, p. ej. `resources/*.yml` |
| `variables` | Variables propias con `description`, `default` o `lookup` |
| `workspace` | `host`, `profile`, `root_path`... (dónde se despliega) |
| `resources` | Los recursos: `jobs`, `pipelines`, `dashboards`, `schemas`, `volumes`, `apps`... |
| `targets` | Entornos (dev, staging, prod) que **sobrescriben** cualquier sección anterior |
| `run_as` / `permissions` | Identidad que ejecuta los jobs y permisos sobre lo desplegado |
| `artifacts` / `sync` | Construcción de *wheels* y qué archivos se suben |

**Sustituciones** (se escriben `${{...}}`):

| Sustitución | Valor |
|---|---|
| `${{bundle.name}}`, `${{bundle.target}}` | Nombre del bundle y target activo |
| `${{workspace.current_user.userName}}` | Correo de quien despliega |
| `${{workspace.current_user.short_name}}` | Parte corta del usuario (se usa en el prefijo de desarrollo) |
| `${{workspace.root_path}}`, `${{workspace.file_path}}` | Carpeta del despliegue y de los archivos subidos |
| `${{var.<nombre>}}` | Valor de una variable propia |
| `${{resources.jobs.<clave>.id}}` | ID de otro recurso del bundle (p. ej., un job que lanza otro) |

Si no indicas `root_path`, el bundle se despliega en
`/Workspace/Users/<tu usuario>/.bundle/<nombre del bundle>/<target>`, y el código queda en su subcarpeta `files`.
""" + refs([(3, "Bundle configuration", DBX + "dev-tools/bundles/settings")]))
nb.code('''
print((BUNDLE / "databricks.yml").read_text())
''')

# 5
nb.md(f"""
## 5. Recursos: jobs y pipelines

Cada recurso tiene una **clave** (`ventas_diario`) que lo identifica **dentro del bundle**; el `name` es lo que ves
en el workspace. Los campos son los mismos de la API de Jobs (Bloques 16 y 17){sup(4)}: `tasks`, `schedule`,
`trigger`, `parameters`, `email_notifications`... Sin `job_clusters` ni `new_cluster`, las tareas usan **cómputo
serverless**.

**Rutas**: las rutas relativas se resuelven **respecto al archivo YAML donde están escritas**. Por eso, desde
`resources/ventas.job.yml`, el notebook es `../src/bronce.py`. Al desplegar, la ruta pasa a ser
`<root_path>/files/src/bronce` (sin extensión, porque es un notebook).

Un pipeline declarativo (Bloque 14) en un bundle:

```yaml
resources:
  pipelines:
    ventas_pipeline:
      name: ventas_pipeline
      catalog: ${{var.catalogo}}
      schema: ${{var.esquema}}
      serverless: true
      libraries:
        - glob:
            include: ../src/pipeline/**
```

Y un job que lanza ese pipeline usa `pipeline_task` con `pipeline_id: ${{resources.pipelines.ventas_pipeline.id}}`.

Veamos el job **resuelto** para el target por defecto (dev), como lo mostraría `bundle validate`:
""" + refs([(4, "Bundle resources", DBX + "dev-tools/bundles/resources")]))
nb.code('''
dev = validar_bundle(BUNDLE)
job = dev["resources"]["jobs"]["ventas_diario"]
print("Target:", dev["bundle"]["target"], "| modo:", dev["bundle"]["mode"])
print("root_path:", dev["workspace"]["root_path"])
print("Nombre del job:", job["name"])
print("Programación:", job["schedule"]["pause_status"])
print("Etiquetas:", job["tags"])
print("Parámetros:", {p["name"]: p["default"] for p in job["parameters"]})
for t in job["tasks"]:
    print("  tarea", t["task_key"], "→", t["notebook_task"]["notebook_path"])
''')

# 6
nb.md(f"""
## 6. Variables y su precedencia

Las variables se declaran en `variables` y se usan con `${{var.nombre}}`{sup(5)}. Un valor puede llegar desde
varios sitios; gana el de **más arriba**:

| Prioridad | Origen | Ejemplo |
|---|---|---|
| 1 (gana) | Opción `--var` de la CLI | `databricks bundle deploy --var="esquema=pruebas"` |
| 2 | Variable de entorno `BUNDLE_VAR_<nombre>` | `export BUNDLE_VAR_esquema=pruebas` |
| 3 | Archivo `.databricks/bundle/<target>/variable-overrides.json` | `{{"esquema": "pruebas"}}` |
| 4 | `variables` dentro del target | `targets.prod.variables.esquema: ventas` |
| 5 | `default` de la declaración | `default: ventas_dev` |

Si una variable no tiene valor en ningún sitio, `validate` falla. Además, una variable puede obtener su valor con
**`lookup`**: busca por nombre un objeto del workspace y usa su ID, por ejemplo
`lookup: {{warehouse: "Serverless Starter Warehouse"}}` o `lookup: {{cluster_policy: "..."}}`.

Las variables **complejas** (`type: complex`) guardan estructuras (p. ej., una definición de clúster).
""" + refs([(5, "Substitutions and variables in bundles", DBX + "dev-tools/bundles/variables")]))
nb.code('''
def esquema(conf):
    return conf["variables"]["esquema"]

print("dev (default)               :", esquema(validar_bundle(BUNDLE, "dev")))
print("prod (variable del target)  :", esquema(validar_bundle(BUNDLE, "prod")))

ruta = BUNDLE / ".databricks" / "bundle" / "prod" / "variable-overrides.json"
ruta.parent.mkdir(parents=True, exist_ok=True)
ruta.write_text(json.dumps({"esquema": "desde_archivo"}))
print("prod + archivo de sobrescritura:", esquema(validar_bundle(BUNDLE, "prod")))
print("... + BUNDLE_VAR_esquema    :", esquema(validar_bundle(BUNDLE, "prod",
                                                             entorno={"BUNDLE_VAR_esquema": "desde_entorno"})))
print("... + --var                 :", esquema(validar_bundle(BUNDLE, "prod", variables={"esquema": "desde_cli"},
                                                             entorno={"BUNDLE_VAR_esquema": "desde_entorno"})))
ruta.unlink()
''')

# 7
nb.md(f"""
## 7. Targets y modos de despliegue

Un **target** es un entorno de despliegue. Todo lo que pongas dentro de un target **sobrescribe** (se fusiona con)
la configuración de nivel superior: variables, `workspace`, recursos completos o solo algunos campos. Uno de los
targets se marca con `default: true` y se usa cuando no pasas `-t`.

Los **modos**{sup(6)} cambian el comportamiento del despliegue:

| `mode: development` | `mode: production` |
|---|---|
| Antepone `[dev <usuario>]` al nombre de jobs y pipelines y les pone la etiqueta `dev` | Nombres tal cual |
| **Pausa** todas las programaciones y disparadores | Programaciones activas |
| Pipelines con `development: true` | Valida que los pipelines **no** estén en desarrollo |
| Permite ejecuciones concurrentes y `--cluster-id` | No permite sobrescribir el clúster |
| Desactiva el bloqueo de despliegue | Recomienda *service principals* (`run_as`); si el despliegue no usa uno, exige que `root_path` no sea de un usuario y que haya `run_as` y `permissions` |
| — | Si el target tiene `git.branch`, comprueba que estás en esa rama |

Así, varios desarrolladores pueden desplegar el **mismo** bundle en el mismo workspace sin pisarse (cada uno en su
carpeta, con su prefijo y con las programaciones pausadas), y producción queda en una carpeta compartida.
""" + refs([(6, "Declarative Automation Bundles deployment modes", DBX + "dev-tools/bundles/deployment-modes")]))
nb.code('''
for t in ("dev", "prod"):
    c = validar_bundle(BUNDLE, t)
    j = c["resources"]["jobs"]["ventas_diario"]
    print(f"[{t}] nombre={j['name']!r} | programación={j['schedule']['pause_status']} | esquema={c['variables']['esquema']}")
    print(f"      root_path={c['workspace']['root_path']}")
    print(f"      notebook bronce={j['tasks'][0]['notebook_task']['notebook_path']}")
''')
nb.md("Si pides un target que no existe, el comando falla antes de tocar nada:")
nb.code('''
try:
    validar_bundle(BUNDLE, "staging")
except ValueError as e:
    print("❌", e)
''')

# 8
nb.md(f"""
## 8. La CLI: del `init` al `destroy`

La **CLI de Databricks** (`databricks`) es un binario que instalas en tu computador o en el servidor de CI/CD{sup(7)}.
Se autentica con un **perfil** (`databricks auth login --host <url>` crea uno con OAuth) o con variables de entorno
(`DATABRICKS_HOST` y `DATABRICKS_TOKEN`, o `DATABRICKS_CLIENT_ID` y `DATABRICKS_CLIENT_SECRET` para un service
principal).

| Comando | Qué hace |
|---|---|
| `databricks bundle init [plantilla]` | Crea un proyecto desde una plantilla (`default-python`, `default-sql`, `dbt-sql`, `lakeflow-pipelines`...) |
| `databricks bundle validate -t dev` | Comprueba sintaxis y referencias y muestra la configuración resuelta (`--output json`) |
| `databricks bundle deploy -t dev` | Sube los archivos y crea o **actualiza** los recursos del target |
| `databricks bundle run -t dev ventas_diario` | Ejecuta un recurso desplegado por su **clave** (job o pipeline) |
| `databricks bundle summary -t dev` | Lista los recursos desplegados con sus URL |
| `databricks bundle destroy -t dev` | Borra **todo** lo desplegado por ese target |
| `databricks bundle generate job --existing-job-id 123` | Convierte un job hecho en la interfaz en YAML del bundle |
| `databricks bundle deployment bind <clave> <id>` | Asocia un recurso del bundle a uno que ya existe |

Detalles que suelen preguntar:

* `validate` **no** crea nada; `deploy` sí, pero **no ejecuta** los jobs (para eso está `run`).
* `deploy` es **idempotente**: si no cambió nada, no cambia nada; si borras un recurso del YAML, lo borra del
  workspace en el siguiente despliegue.
* `--var="nombre=valor"` funciona en `validate`, `deploy`, `run` y `destroy`.
* `-t` (o `--target`) elige el target; sin él se usa el `default: true`.
""" + refs([(7, "Bundle commands", DBX + "dev-tools/cli/bundle-commands")]))
nb.code('''
import subprocess

if cli_disponible():
    r = subprocess.run(["databricks", "bundle", "validate", "-t", "dev"], cwd=BUNDLE, capture_output=True, text=True)
    print(r.stdout or r.stderr)
else:
    print("La CLI no está instalada aquí. En tu computador, dentro de la carpeta del bundle:")
    for cmd in ("databricks bundle validate -t dev",
                "databricks bundle deploy -t dev",
                "databricks bundle run -t dev ventas_diario",
                "databricks bundle summary -t dev",
                "databricks bundle destroy -t dev"):
        print("   $", cmd)
''')
nb.md("""
Lo que `bundle validate --output json` devuelve es la configuración resuelta. Nuestra imitación da algo
equivalente; aquí el fragmento del job en prod:
""")
nb.code('''
prod = validar_bundle(BUNDLE, "prod")
print(json.dumps({"bundle": prod["bundle"], "workspace": prod["workspace"], "run_as": prod.get("run_as"),
                  "jobs": {"ventas_diario": {k: prod["resources"]["jobs"]["ventas_diario"][k]
                                             for k in ("name", "schedule", "parameters")}}},
                 indent=2, ensure_ascii=False))
''')

# 9
nb.md(f"""
## 9. Bundles desde la interfaz del workspace

No necesitas tu computador para probar un bundle: el workspace detecta cualquier carpeta que tenga un
`databricks.yml` (también dentro de un Git folder) y ofrece un panel de **despliegues**{sup(8)}:

1. Abre en el navegador del workspace la carpeta `curso_de_bundles/ventas_etl` (la creó la preparación en tu carpeta
   de usuario).
2. Abre `databricks.yml`: aparece el icono del cohete (**Deployments**).
3. Elige el target **dev** y pulsa **Deploy**. Verás el job `[dev <tu usuario>] ventas_diario` en **Jobs & Pipelines**,
   con la programación en pausa.
4. Desde el mismo panel puedes ejecutarlo (▶) y, al terminar, **destruir** el despliegue.

Es una práctica opcional; el resto del bloque no depende de ella. Si la haces, destruye el despliegue al final.
""" + refs([(8, "Collaborate on bundles in the workspace", DBX + "dev-tools/bundles/workspace")]))
nb.code('''
if EN_DATABRICKS:
    print("Abre este enlace en el workspace:", f"/#workspace{BUNDLE}")
else:
    print("En Databricks, el proyecto queda en tu carpeta de usuario para desplegarlo desde la interfaz.")
''')

# 10
nb.md(f"""
## 10. CI/CD con bundles

Con Git folders (Bloque 18) y bundles se arma el flujo completo{sup(9)}:

1. El desarrollador trabaja en una rama y despliega en **dev** (su copia con prefijo).
2. Abre un *pull request*: el CI ejecuta pruebas y `bundle validate`.
3. Al aprobar y fusionar en `main`, el CD ejecuta `bundle deploy -t prod` con un **service principal**.

Ejemplo con GitHub Actions (`.github/workflows/deploy.yml`):

```yaml
name: deploy-prod
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: databricks/setup-cli@main
      - run: databricks bundle validate -t prod
      - run: databricks bundle deploy -t prod
        env:
          DATABRICKS_HOST: ${{{{ secrets.DATABRICKS_HOST }}}}
          DATABRICKS_CLIENT_ID: ${{{{ secrets.SP_CLIENT_ID }}}}
          DATABRICKS_CLIENT_SECRET: ${{{{ secrets.SP_CLIENT_SECRET }}}}
```

Puntos clave: credenciales en **secretos** del proveedor (nunca en el YAML), identidad de **service principal** en
producción, `validate` antes de `deploy`, y la misma definición para todos los entornos (solo cambian las
variables del target).
""" + refs([(9, "CI/CD with Declarative Automation Bundles", DBX + "dev-tools/ci-cd/")]))

# 11
nb.md("""
## 11. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* Un bundle por proyecto o dominio, versionado en Git, con `resources/<nombre>.<tipo>.yml`.
* Catálogo, esquema, warehouse y correos como **variables**; nada de valores de entorno escritos en los recursos.
* `mode: development` para dev y `mode: production` con `run_as` de un service principal para prod.
* `bundle validate` en cada *pull request*; `deploy` a prod solo desde CI/CD.
* `.databricks/` en `.gitignore` (estado local y sobrescrituras personales).

**❌ Malas prácticas**

* Editar a mano en la interfaz un job desplegado por un bundle: el siguiente `deploy` lo sobrescribe.
* Tokens o contraseñas en `databricks.yml`.
* Usar el mismo `root_path` para varios desarrolladores.
* Copiar el YAML por entorno en vez de usar targets.

**🎯 Tips para el examen**

* Nombre actual: **Declarative Automation Bundles**; antes **Databricks Asset Bundles (DABs)**.
* `databricks.yml` en la raíz; `targets` para entornos; `-t` para elegir; `default: true` para el de por defecto.
* Precedencia de variables: **`--var` > `BUNDLE_VAR_x` > variable-overrides.json > target > default**.
* *development* → prefijo `[dev usuario]`, programaciones **pausadas**; *production* → validaciones extra.
* `validate` no despliega; `deploy` no ejecuta; `run` ejecuta por clave; `destroy` borra lo desplegado.
* `bundle generate` para traer un job existente al bundle.
""")

# 12
nb.md("""
## 12. Ejercicios con soluciones explicadas

### 🟡 Ejercicio 1 (medio) · Comparar dev y prod

Para cada target, muestra el nombre del job, si la programación está pausada y la carpeta de despliegue.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El mismo YAML da dos resultados: en dev el nombre lleva el prefijo y la programación está pausada (el modo
*development* lo hace solo); en prod se respeta lo escrito y la carpeta es la compartida del target.
</details>""")
nb.code('''
for t in ("dev", "prod"):
    c = validar_bundle(BUNDLE, t)
    j = c["resources"]["jobs"]["ventas_diario"]
    print(t, "|", j["name"], "|", j["schedule"]["pause_status"], "|", c["workspace"]["root_path"])
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · Despliegue de prueba con `--var`

Quieres desplegar dev en el esquema `b19_pruebas` **sin** tocar el YAML. ¿Qué comando usarías y qué parámetros
recibiría el job?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`databricks bundle deploy -t dev --var="esquema=b19_pruebas"`. La opción `--var` tiene la máxima prioridad y el
valor llega a todo lo que use `${var.esquema}`, incluidos los parámetros del job.
</details>""")
nb.code('''
c = validar_bundle(BUNDLE, "dev", variables={"esquema": "b19_pruebas"})
print({p["name"]: p["default"] for p in c["resources"]["jobs"]["ventas_diario"]["parameters"]})
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Un target de staging

Añade un target `staging` **sin modo**, con `root_path` en `/Workspace/Shared/.bundle/${bundle.name}/staging`, el
esquema `b19_ventas_stg` y el job con `max_concurrent_runs: 1`. ¿Qué nombre y estado de programación tiene el job?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Sin `mode`, no hay prefijo ni pausa: el job queda igual que en el YAML base, con la programación activa (cuidado:
¡se ejecutaría cada día!). La sobrescritura de `resources` en el target se **fusiona** con la definición base: solo
cambia `max_concurrent_runs`.
</details>""")
nb.code('''
conf = yaml.safe_load(DATABRICKS_YML)
conf["targets"]["staging"] = {
    "workspace": {"root_path": "/Workspace/Shared/.bundle/${bundle.name}/staging"},
    "variables": {"esquema": "b19_ventas_stg"},
    "resources": {"jobs": {"ventas_diario": {"max_concurrent_runs": 1}}},
}
(BUNDLE / "databricks.yml").write_text(yaml.safe_dump(conf, sort_keys=False, allow_unicode=True))
c = validar_bundle(BUNDLE, "staging")
j = c["resources"]["jobs"]["ventas_diario"]
print(j["name"], "|", j["schedule"]["pause_status"], "|", j["max_concurrent_runs"], "|", c["variables"]["esquema"])
print("Tareas intactas:", [t["task_key"] for t in j["tasks"]])
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · ¿De dónde sale cada valor?

Con el archivo de sobrescritura de dev en `{"esquema": "b19_local", "aviso": "yo@empresa.example"}` y la variable
de entorno `BUNDLE_VAR_aviso=ci@empresa.example`, ¿qué valores tienen `catalogo`, `esquema` y `aviso` en dev?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

* `catalogo`: nadie lo cambia → su `default`.
* `esquema`: el archivo de sobrescritura (prioridad 3) gana al `default`.
* `aviso`: la variable de entorno (prioridad 2) gana al archivo.

El archivo `variable-overrides.json` está en `.databricks/`, que no se sube a Git: sirve para ajustes personales.
</details>""")
nb.code('''
ruta = BUNDLE / ".databricks" / "bundle" / "dev" / "variable-overrides.json"
ruta.parent.mkdir(parents=True, exist_ok=True)
ruta.write_text(json.dumps({"esquema": "b19_local", "aviso": "yo@empresa.example"}))
c = validar_bundle(BUNDLE, "dev", entorno={"BUNDLE_VAR_aviso": "ci@empresa.example"})
print(c["variables"])
print("Aviso de fallos del job:", c["resources"]["jobs"]["ventas_diario"]["email_notifications"]["on_failure"])
ruta.unlink()
''')

nb.md("Limpieza (si desplegaste desde la interfaz, destruye antes el despliegue):")
nb.code('''
shutil.rmtree(CARPETA_BUNDLES, ignore_errors=True)
print("🧹 Proyectos de bundle eliminados")
''')

nb.md("""
## 13. Resumen

* Un bundle describe recursos y código como YAML versionado: `databricks.yml` + `resources/*.yml` + `src/`.
* Variables con `${var.x}`; precedencia `--var` > `BUNDLE_VAR_x` > overrides > target > default.
* Targets para entornos; *development* (prefijo, pausa) y *production* (validaciones, `run_as`).
* CLI: `init`, `validate`, `deploy`, `run`, `summary`, `destroy`, `generate`.
* CI/CD: `validate` en los *pull requests* y `deploy -t prod` con service principal al fusionar en `main`.

**Siguiente:** `B19_guia_teorica.pdf` → `B19_ejercicios.ipynb` → `B19_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
