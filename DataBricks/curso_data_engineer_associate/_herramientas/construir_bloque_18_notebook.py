"""Construye el notebook de teoría del Bloque 18 · Git folders."""
from pathlib import Path

from codigo_bloques import PREP_B18
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_18_git_folders" / "B18_teoria_git_folders.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 18 · Git folders: control de versiones en Databricks

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Principiante-intermedio
**Tiempo estimado:** 2,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Entender qué son los **Git folders** (antes *Repos*) y qué operaciones de Git permiten.
2. Practicar el flujo de Git: **rama**, **commit**, **push**, **pull**, **merge** y **conflictos**.
3. Configurar credenciales, `.gitignore` y *sparse checkout*.
4. Usar Git folders desde la API, la CLI y los jobs (`git_source`).
5. Conocer el flujo de trabajo de **CI/CD** con ramas y *pull requests*.

## 🧭 Relación con el examen

* Sección **5 · CI/CD (10 %)**: Git folders (5.1). Los bundles (5.2 a 5.4) están en el Bloque 19.

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es un Git folder?
3. Git en 5 minutos (laboratorio)
4. Ramas y merge
5. Conflictos
6. Trabajar en equipo con un remoto
7. Git folders en la interfaz
8. Git folders por API, CLI y en jobs
9. Flujo de trabajo de CI/CD
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.md("""
La preparación crea un **laboratorio de Git** en una carpeta temporal (`LAB`) y la función `git(...)`, que ejecuta
comandos de Git allí con un autor de prueba (Ana, Luis...) y una configuración aislada. Así practicas las mismas
operaciones que hace un Git folder, viendo lo que pasa por dentro.
""")
nb.code('PREFIJO = "b18"')
nb.code(PREP_B18)

# 2
nb.md(f"""
## 2. ¿Qué es un Git folder?

Un **Git folder** es una carpeta del workspace conectada a un repositorio Git remoto{sup(1)}. Dentro puedes editar
notebooks y archivos y hacer las operaciones de Git desde la interfaz de Databricks.

| Pregunta | Respuesta |
|---|---|
| ¿Proveedores? | GitHub, GitLab, Azure DevOps, Bitbucket, AWS CodeCommit y servidores Git propios |
| ¿Qué se versiona? | Notebooks (como `.py`, `.sql` o `.ipynb`) y cualquier archivo (`.py`, `.sql`, `.yml`, `.csv`...) |
| ¿Credenciales? | Un token personal (PAT) o la app de GitHub, configurados en **Settings → Linked accounts** |
| ¿Operaciones? | Clone, crear y cambiar de rama, commit y push, pull, merge, rebase, reset, resolver conflictos |
| ¿Dónde? | `/Workspace/Users/<tu usuario>/<repo>` (o en carpetas compartidas para producción) |
| ¿Nombre antiguo? | **Repos** (la API sigue siendo `/api/2.0/repos`) |

Este curso lo importaste como Git folder (ver `00_inicio`). Los archivos `.py` de un Git folder se pueden importar
desde los notebooks (`import mi_modulo`) porque la raíz del repositorio está en el `sys.path`.

Lo que **no** hace un Git folder desde la interfaz: crear *pull requests*, revisar código o borrar ramas remotas.
Eso se hace en el proveedor (GitHub, GitLab...).
""" + refs([(1, "Git integration for Databricks Git folders", DBX + "repos/")]))
nb.code('''
if EN_DATABRICKS:
    from databricks.sdk import WorkspaceClient
    for r in WorkspaceClient().repos.list():
        print(r.path, "|", r.url, "| rama:", r.branch, "| commit:", (r.head_commit_id or "")[:8])
else:
    print("En Databricks esta celda lista tus Git folders (ruta, URL, rama y último commit).")
''')

# 3
nb.md(f"""
## 3. Git en 5 minutos (laboratorio)

Ideas básicas{sup(2)}:

* **Repositorio**: la carpeta con el historial de versiones (`.git`).
* **Commit**: una "foto" de los archivos con un mensaje, un autor y un identificador (hash).
* **Área de preparación** (*staging*): lo que entrará en el siguiente commit (`git add`). En un Git folder, eliges
  los archivos en el diálogo de commit.
* **Rama** (*branch*): una línea de desarrollo; `main` es la principal.

Creamos un repositorio con un notebook de transformación (como archivo `.py`) y un archivo de configuración.
""" + refs([(2, "Pro Git, capítulo 2", "https://git-scm.com/book/es/v2")]))
nb.code('''
REPO = LAB / "ventas"
REPO.mkdir()
git("init", carpeta=REPO)
escribir(REPO / "transformaciones" / "plata_pedidos.py",
         "# Databricks notebook source\\nUMBRAL = 0\\ndf = spark.table('pedidos_bronce').filter(f'total > {UMBRAL}')\\n")
escribir(REPO / "config" / "entorno.yml", "catalogo: dev\\nesquema: ventas\\n")
git("add", ".", carpeta=REPO)
print(git("commit", "-m", "Primera versión del flujo de ventas", carpeta=REPO))
print(git("log", "--oneline", carpeta=REPO))
''')
nb.md("Un cambio más y vemos qué cambió (`diff`) antes de confirmarlo:")
nb.code('''
escribir(REPO / "transformaciones" / "plata_pedidos.py",
         leer(REPO / "transformaciones" / "plata_pedidos.py").replace("UMBRAL = 0", "UMBRAL = 10"))
print(git("status", "--short", carpeta=REPO))
print(git("diff", carpeta=REPO))
git("commit", "-am", "Sube el umbral a 10", carpeta=REPO)
print(git("log", "--oneline", carpeta=REPO))
''')

# 4
nb.md("""
## 4. Ramas y merge

Para trabajar en algo nuevo sin romper `main`, se crea una **rama**. Cuando el trabajo está listo, se **fusiona**
(*merge*) en `main` (normalmente a través de un *pull request* en el proveedor).

En un Git folder: botón de la rama → **Create branch** → trabajas → **Commit & push** → abres el *pull request* en
GitHub → tras aprobarlo, vuelves a `main` y haces **Pull**.
""")
nb.code('''
git("switch", "-c", "feature/canal", carpeta=REPO)
escribir(REPO / "transformaciones" / "oro_canal.py",
         "# Databricks notebook source\\nspark.table('pedidos_plata').groupBy('canal').count()\\n")
git("add", ".", carpeta=REPO)
git("commit", "-m", "Añade el agregado por canal", carpeta=REPO)
print("Ramas:\\n" + git("branch", carpeta=REPO))
git("switch", "main", carpeta=REPO)
print("¿Existe oro_canal.py en main?", (REPO / "transformaciones" / "oro_canal.py").exists())
print(git("merge", "feature/canal", carpeta=REPO))
print("¿Y después del merge?", (REPO / "transformaciones" / "oro_canal.py").exists())
''')
nb.md("""
Como `main` no había cambiado desde que se creó la rama, el merge es **fast-forward**: `main` simplemente avanza
hasta el último commit de la rama.
""")

# 5
nb.md("""
## 5. Conflictos

Si dos ramas cambian **las mismas líneas** de un archivo, Git no sabe con cuál quedarse: hay un **conflicto**. El
archivo queda con marcas `<<<<<<<`, `=======` y `>>>>>>>`; alguien elige el contenido correcto, lo guarda y confirma.

En un Git folder, al hacer *Pull* o *Merge* con conflictos se abre un editor para resolverlos; también puedes
abortar la operación.
""")
nb.code('''
git("switch", "-c", "feature/umbral-20", carpeta=REPO)
ruta = REPO / "transformaciones" / "plata_pedidos.py"
escribir(ruta, leer(ruta).replace("UMBRAL = 10", "UMBRAL = 20"))
git("commit", "-am", "Umbral 20", carpeta=REPO, autor="Luis")
git("switch", "main", carpeta=REPO)
escribir(ruta, leer(ruta).replace("UMBRAL = 10", "UMBRAL = 15"))
git("commit", "-am", "Umbral 15", carpeta=REPO)
print(git("merge", "feature/umbral-20", carpeta=REPO, check=False))
print(leer(ruta))
''')
nb.md("Resolvemos (acordamos 20), marcamos el archivo como resuelto y confirmamos el merge:")
nb.code('''
escribir(ruta, "# Databricks notebook source\\nUMBRAL = 20\\ndf = spark.table('pedidos_bronce').filter(f'total > {UMBRAL}')\\n")
git("add", str(ruta), carpeta=REPO)
git("commit", "--no-edit", carpeta=REPO)
print(git("log", "--oneline", "--graph", carpeta=REPO))
''')

# 6
nb.md("""
## 6. Trabajar en equipo con un remoto

El repositorio "de verdad" vive en el proveedor (el **remoto**, `origin`). Cada persona tiene su copia (su Git
folder) y sincroniza con **push** (enviar) y **pull** (traer). Simulamos el remoto con un repositorio local.
""")
nb.code('''
REMOTO = LAB / "remoto.git"
git("clone", "--bare", str(REPO), str(REMOTO))
ANA, LUIS = LAB / "ana", LAB / "luis"
git("clone", str(REMOTO), str(ANA))
git("clone", str(REMOTO), str(LUIS), autor="Luis")

escribir(ANA / "README.md", "Flujo de ventas\\n")
git("add", ".", carpeta=ANA)
git("commit", "-m", "Añade README", carpeta=ANA)
print(git("push", carpeta=ANA))

escribir(LUIS / "config" / "prod.yml", "catalogo: prod\\nesquema: ventas\\n")
git("add", ".", carpeta=LUIS, autor="Luis")
git("commit", "-m", "Configuración de producción", carpeta=LUIS, autor="Luis")
salida = git("push", carpeta=LUIS, autor="Luis", check=False)
print("Push de Luis sin pull previo:", [l for l in salida.splitlines() if "rejected" in l])
''')
nb.md("""
El push de Luis se **rechaza**: el remoto tiene un commit (el de Ana) que Luis no tiene. Primero debe hacer **pull**
(traer e integrar) y después push. En un Git folder pasa lo mismo: *Pull* antes de *Push*.
""")
nb.code('''
git("pull", carpeta=LUIS, autor="Luis")
git("push", carpeta=LUIS, autor="Luis")
print(git("log", "--oneline", "-5", carpeta=REMOTO))
''')

# 7
nb.md(f"""
## 7. Git folders en la interfaz

1. **Crear**: *Workspace → Create → Git folder* → URL del repositorio (y proveedor). Puedes usar **sparse checkout**
   para clonar solo algunas carpetas de un repositorio grande.
2. **Credenciales**: *Settings → Linked accounts* (PAT o GitHub App). Cada usuario usa las suyas.
3. **Diálogo de Git** (botón con el nombre de la rama): ver cambios, elegir archivos, escribir el mensaje y
   **Commit & Push**; **Pull**; crear o cambiar de **rama**; **Merge**, **Rebase** y **Reset** (en *Branch
   actions*).
4. **`.gitignore`**: archivos que no se suben (salidas, datos, secretos).
5. Los notebooks se guardan en formato fuente (`.py`, `.sql`) o `.ipynb`; las **salidas** no se suben por defecto
   (se puede cambiar con `.databricks/commit_outputs`){sup(3)}.

> ⚠️ Cambiar de rama en un Git folder cambia los archivos de esa carpeta para quien la use. Para producción usa un
> Git folder (o mejor, un bundle) que solo actualice el proceso de CI/CD.
""" + refs([(3, "Git operations in Databricks Git folders", DBX + "repos/git-operations-with-repos")]))

# 8
nb.md(f"""
## 8. Git folders por API, CLI y en jobs

Con la **CLI** o la API se automatiza lo mismo (útil en CI/CD){sup(4)}:

```bash
databricks repos create https://github.com/empresa/ventas.git gitHub --path /Workspace/Shared/ventas_prod
databricks repos update /Workspace/Shared/ventas_prod --branch main      # actualizar a lo último de main
```

Un **job** puede ejecutar código directamente desde Git, sin Git folder, con `git_source`: en cada ejecución usa la
versión de la rama, etiqueta o commit indicado{sup(5)}:
""" + refs([(4, "Repos CLI and API", DBX + "repos/ci-cd-techniques-with-repos"),
            (5, "Use Git with jobs", DBX + "jobs/configure-task#git")]))
nb.code('''
spec_git = {
    "name": "ventas_desde_git",
    "git_source": {"git_url": "https://github.com/empresa/ventas.git", "git_provider": "gitHub",
                   "git_branch": "main"},
    "tasks": [{"task_key": "plata", "notebook_task": {"notebook_path": "transformaciones/plata_pedidos",
                                                      "source": "GIT"}}],
}
import json
print(json.dumps(spec_git, indent=2))
''')
nb.md("""
* `notebook_path` es **relativo** a la raíz del repositorio y sin extensión.
* `git_branch`, `git_tag` o `git_commit`: fijar una etiqueta o un commit hace la ejecución **reproducible**.
""")

# 9
nb.md(f"""
## 9. Flujo de trabajo de CI/CD

El flujo recomendado con Git folders y bundles{sup(6)}:

1. Cada persona trabaja en **su** Git folder, en una **rama** de funcionalidad (`feature/...`).
2. *Commit & Push* frecuentes; abre un **pull request** hacia `main`.
3. La herramienta de CI (GitHub Actions, Azure Pipelines...) ejecuta **pruebas** y `databricks bundle validate`.
4. Tras la revisión, merge a `main`; la CI **despliega** a *staging* y después a *producción*
   (`databricks bundle deploy -t prod`, Bloque 19) o actualiza el Git folder de producción.
5. Producción **nunca** se edita a mano.
""" + refs([(6, "CI/CD on Databricks", DBX + "dev-tools/ci-cd/")]))

# 10
nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Un Git folder personal por persona; ramas cortas; commits pequeños con mensajes claros.
* *Pull* antes de *Push*; resolver conflictos pronto.
* `.gitignore` para datos, salidas y secretos; nunca subir tokens.
* Producción desplegada por CI/CD (bundles o `repos update`), no editada a mano.
* Jobs con `git_source` o bundles apuntando a una etiqueta o commit concreto.

### ❌ Malas prácticas

* Varias personas trabajando en el mismo Git folder.
* Desarrollar directamente en `main`.
* Subir datos o salidas de notebooks con información sensible.

### 💡 Tips para el examen

* Git folders = antes **Repos**; API `/api/2.0/repos`.
* Operaciones en la interfaz: clone, branch, commit & push, pull, merge, rebase, reset, resolver conflictos.
* *Pull requests* y revisión: en el proveedor Git, no en Databricks.
* Credenciales Git: PAT o GitHub App por usuario.
* `git_source` en jobs: rama, etiqueta o commit; rutas relativas al repositorio.
""")

# 11
nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Historial

¿Cuántos commits tiene `main` en `REPO` y quién hizo cada uno?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`git log --format="%an | %s"` muestra autor y mensaje. El merge con conflicto también es un commit.
</details>""")
nb.code('''
print(git("log", "--format=%an | %s", carpeta=REPO))
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · `.gitignore`

Crea un `.gitignore` que excluya `*.csv` y la carpeta `_salidas/`. Crea `datos.csv`, `_salidas/log.txt` y
`notas.md`. ¿Qué archivos ve Git como nuevos?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Solo `.gitignore` y `notas.md`: los ignorados no aparecen en `git status` y no se pueden subir por error.
</details>""")
nb.code('''
escribir(REPO / ".gitignore", "*.csv\\n_salidas/\\n")
escribir(REPO / "datos.csv", "a,b\\n1,2\\n")
escribir(REPO / "_salidas" / "log.txt", "ok\\n")
escribir(REPO / "notas.md", "pendiente\\n")
print(git("status", "--short", carpeta=REPO))
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Deshacer un commit publicado

Ana subió por error un cambio que pone `catalogo: prod` en `config/entorno.yml`. ¿Cómo se deshace sin reescribir
el historial que ya tienen los demás?
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

`git revert` crea un commit **nuevo** que deshace el anterior. `reset` reescribe la historia y no debe usarse sobre
commits ya compartidos (en un Git folder, *Reset* descarta cambios y obliga a forzar).
</details>""")
nb.code('''
ruta = ANA / "config" / "entorno.yml"
escribir(ruta, "catalogo: prod\\nesquema: ventas\\n")
git("commit", "-am", "Cambio por error", carpeta=ANA)
git("revert", "--no-edit", "HEAD", carpeta=ANA)
print(leer(ruta))
print(git("log", "--oneline", "-3", carpeta=ANA))
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Versión exacta para producción

Crea la etiqueta `v1.0` en el último commit de Ana, súbela al remoto y escribe la sección `git_source` de un job
que use **exactamente** esa versión.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Una etiqueta no se mueve: el job ejecutará siempre ese código, aunque `main` avance. Es la base de un despliegue
reproducible (y de poder volver atrás a la versión anterior).
</details>""")
nb.code('''
git("pull", carpeta=ANA)          # Luis subió cambios: primero traerlos
git("push", carpeta=ANA)
git("tag", "v1.0", carpeta=ANA)
git("push", "origin", "v1.0", carpeta=ANA)
print(git("tag", "--list", carpeta=REMOTO))
print({"git_url": "https://github.com/empresa/ventas.git", "git_provider": "gitHub", "git_tag": "v1.0"})
''')

nb.md("Limpieza: borramos el laboratorio.")
nb.code('''
shutil.rmtree(LAB, ignore_errors=True)
print("🧹 Laboratorio de Git eliminado")
''')

nb.md("""
## 12. Resumen

* Git folder = carpeta del workspace conectada a un repositorio remoto (antes Repos).
* Flujo: rama → commit → push → pull request (en el proveedor) → merge → pull.
* Conflictos cuando dos ramas cambian las mismas líneas: se resuelven, se confirman.
* Pull antes de push; `.gitignore`; `revert` para deshacer lo compartido; etiquetas para versiones.
* Automatización: CLI/API de repos, `git_source` en jobs y CI/CD con bundles (Bloque 19).

**Siguiente:** `B18_guia_teorica.pdf` → `B18_ejercicios.ipynb` → `B18_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
