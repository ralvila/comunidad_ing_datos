"""Construye la guía teórica en PDF del Bloque 18 (Git folders)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from comun import DBX
from figuras_bloque_18 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_18_git_folders" / "B18_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 18<br/>Git folders", "Guía teórica para principiantes",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (agosto 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B18_teoria_git_folders</b>, que practica Git en un laboratorio local con las "
            "mismas operaciones del diálogo de Git de Databricks. Objetivo del examen 5.1."))

el.append(P("1. Git folders", "h1"))
el += tabla(["Pregunta", "Respuesta"], [
    ["¿Qué es?", "Carpeta del workspace conectada a un repositorio Git remoto (antes Repos)"],
    ["Proveedores", "GitHub, GitLab, Azure DevOps, Bitbucket, AWS CodeCommit, servidores propios"],
    ["Qué se versiona", "Notebooks (.py, .sql, .ipynb) y archivos; salidas no, por defecto"],
    ["Credenciales", "PAT o GitHub App por usuario (Settings → Linked accounts)"],
    ["Operaciones", "Clone, branch, commit & push, pull, merge, rebase, reset, conflictos, sparse checkout"],
    ["No hace", "Pull requests ni revisión de código (eso es en el proveedor)"],
], anchos=[1.5, 4.5])
el.append(P("Los .py de un Git folder se importan desde notebooks (la raíz está en sys.path)" +
            L("Git folders", DBX + "repos/") + "."))

el.append(P("2. Ramas, merge y conflictos", "h1"))
el.append(figura(fig["ramas"], "Figura 1. Rama de funcionalidad y merge.", 15))
el.append(codigo('''
git switch -c feature/canal        # crear rama
git add . && git commit -m "..."   # confirmar
git push                            # publicar (rechazado si el remoto va por delante)
git pull                            # traer e integrar
git merge feature/canal             # fast-forward o commit de merge
git revert HEAD                     # deshacer sin reescribir el historial
'''))
el += lista([
    "<b>Fast-forward</b>: main no cambió desde la rama; solo avanza.",
    "<b>Conflicto</b>: las dos ramas cambiaron las mismas líneas; se edita, se marca y se confirma.",
    "<b>Pull antes de push</b>; revert para lo publicado; reset solo para lo local" +
    L("Git operations", DBX + "repos/git-operations-with-repos") + ".",
])

el.append(SALTO())
el.append(P("3. API, CLI y jobs", "h1"))
el.append(codigo('''
databricks repos create https://github.com/empresa/ventas.git gitHub \\
    --path /Workspace/Shared/ventas_prod
databricks repos update /Workspace/Shared/ventas_prod --branch main

"git_source": {"git_url": "https://github.com/empresa/ventas.git",
               "git_provider": "gitHub", "git_tag": "v1.0"},
"notebook_task": {"notebook_path": "transformaciones/plata_pedidos", "source": "GIT"}
'''))
el.append(P("Con git_source el job ejecuta el código de la rama, etiqueta o commit indicado, con rutas relativas al "
            "repositorio" + L("Git with jobs", DBX + "jobs/configure-task#git") + "."))

el.append(P("4. Flujo de CI/CD", "h1"))
el.append(figura(fig["cicd"], "Figura 2. Flujo de CI/CD con Git folders y bundles.", 16))
el.append(P("CI/CD en Databricks" + L("CI/CD", DBX + "dev-tools/ci-cd/") + ": rama → pull request → pruebas → merge "
            "→ despliegue automático a staging y producción (bundles, Bloque 19)."))

el.append(SALTO())
el.append(P("5. Buenas prácticas y consejos", "h1"))
el.append(caja("bien", "Un Git folder personal por persona · ramas cortas · commits pequeños · pull antes de push · "
                       ".gitignore para datos y secretos · producción por CI/CD · etiquetas para versiones."))
el.append(caja("mal", "Compartir un Git folder · desarrollar en main · subir tokens o datos · editar producción a mano · "
                      "reset sobre commits ya compartidos."))
el.append(caja("examen", "Git folders = Repos (/api/2.0/repos). Pull requests en el proveedor. git_source con rama, "
                         "etiqueta o commit. Credenciales: PAT o GitHub App."))

el.append(P("6. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Rama", "Branch", "Línea de desarrollo"],
    ["Confirmación", "Commit", "Foto del código con mensaje"],
    ["Fusión", "Merge", "Integrar una rama en otra"],
    ["Conflicto", "Conflict", "Cambios incompatibles en las mismas líneas"],
    ["Solicitud de cambios", "Pull request", "Propuesta de merge con revisión"],
    ["Etiqueta", "Tag", "Nombre fijo para un commit"],
], anchos=[2.0, 1.9, 2.1])
el.append(P("7. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Git integration for Databricks Git folders</i>. " + LK("docs.databricks.com", DBX + "repos/"),
    "Databricks. <i>CI/CD on Databricks</i>. " + LK("docs.databricks.com", DBX + "dev-tools/ci-cd/"),
    "Chacon, S. y Straub, B. <i>Pro Git</i> (2.ª ed.). Apress, 2014. " + LK("git-scm.com", "https://git-scm.com/book/es/v2"),
])

construir(DESTINO, el, "Bloque 18 - Git folders", "Bloque 18 · Git folders")
