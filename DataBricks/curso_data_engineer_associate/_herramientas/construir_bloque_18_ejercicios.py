"""
Construye el cuaderno de ejercicios del Bloque 18 (Git folders): niveles medio, difícil y súper difícil, con pistas
y comprobación automática por huella SHA-256, SIN soluciones.
"""
from pathlib import Path

from codigo_bloques import PREP_B18
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import CODIGO_COMPROBAR, CuadernoEjercicios, huella
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_18_git_folders" / "B18_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b18.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (1, ('etl/bronce.py', 'etl/plata.py')),
    'm2': (('feature/oro', 'main'), False),
    'm3': (2, True),
    'd1': ('.gitignore', 'etl/nuevo.py'),
    'd2': (True, '# plata v2\n', 2),
    's1': (True, 9, ('Ana', 'Luis')),
    's2': ('# bronce\n', ('v1.0',), 'Revert "Error"'),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
nb.md("""
# Bloque 18 · Cuaderno de ejercicios: Git folders

Este cuaderno es **solo para practicar**: ejercicios de nivel 🟡 **medio**, 🔴 **difícil** y 🟣 **súper
difícil**, con **pistas**, pero **sin soluciones**. Practicas en un laboratorio de Git las operaciones que haces
con el diálogo de Git de un Git folder.

1. Ejecuta las celdas de preparación: definen `LAB` (carpeta del laboratorio), `git(*args, carpeta=..., autor=...,
   check=True)`, `escribir(ruta, texto)` y `leer(ruta)`.
2. Escribe tu código en **✍️ Tu solución** y ejecuta **✅ Comprobación**.
3. Abre las pistas una por una si te atascas. Si no sale, repasa `B18_teoria_git_folders`.

> ⚠️ Los ejercicios forman una sola historia: hazlos en orden. Si algo sale mal, vuelve a ejecutar la preparación
> (borra el laboratorio) y empieza desde M1. `git(..., check=False)` devuelve la salida aunque el comando falle.
""")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code('PREFIJO = "b18e"')
nb.code(PREP_B18)
nb.code(CODIGO_COMPROBAR)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Primer commit", """
Crea el repositorio `PROYECTO = LAB / "proyecto"` con dos archivos: `etl/bronce.py` con el texto `"# bronce\\n"` y
`etl/plata.py` con `"# plata\\n"`. Confírmalos en un commit con el mensaje `"Inicio"`.

Guarda `resultado_m1 = (numero_de_commits, archivos_versionados_ordenados)`.
""", ["`git(\"init\", carpeta=PROYECTO)`, `git(\"add\", \".\", carpeta=PROYECTO)` y `git(\"commit\", \"-m\", ...)`.",
      "Archivos versionados: `git ls-files`; commits: `git rev-list --count HEAD`."],
                   "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Una rama", """
Crea la rama `feature/oro`, añade `etl/oro.py` con `"# oro\\n"`, confírmalo y vuelve a `main`.

Guarda `resultado_m2 = (ramas_ordenadas, existe_oro_py_en_main)`.
""", ["`git(\"switch\", \"-c\", \"feature/oro\", carpeta=PROYECTO)`.",
      "Ramas: `git branch --format=%(refname:short)`."],
                   "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Merge", """
Fusiona `feature/oro` en `main`.

Guarda `resultado_m3 = (commits_en_main, fue_fast_forward)`.
""", ["`salida = git(\"merge\", \"feature/oro\", carpeta=PROYECTO)`; busca `\"Fast-forward\"` en la salida."],
                   "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", ".gitignore", """
Crea un `.gitignore` que ignore los archivos `*.parquet` y la carpeta `checkpoints/`. Después crea
`datos.parquet`, `checkpoints/0/offsets` y `etl/nuevo.py` (con cualquier texto).

Guarda `resultado_d1` como la tupla ordenada de archivos que Git ve como **no versionados**.
""", ["`git status --porcelain --untracked-files=all` y quédate con las líneas que empiezan por `??`."],
                   "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Conflicto", """
Confirma el `.gitignore` y `etl/nuevo.py` en `main` (mensaje libre). Crea la rama `cambio-luis` y, como **Luis**,
cambia `etl/plata.py` a `"# plata v2 (Luis)\\n"` y confírmalo. Vuelve a `main` y, como **Ana**, cámbialo a
`"# plata v2 (Ana)\\n"` y confírmalo. Fusiona `cambio-luis` en `main`, resuelve el conflicto dejando
`"# plata v2\\n"` y confirma.

Guarda `resultado_d2 = (hubo_conflicto, contenido_final_de_plata, padres_del_ultimo_commit)`.
""", ["`git(\"merge\", \"cambio-luis\", carpeta=PROYECTO, check=False)` y busca `\"CONFLICT\"`.",
      "Después de escribir el contenido resuelto: `git add` del archivo y `git commit --no-edit`.",
      "Padres: `len(git(\"log\", \"-1\", \"--format=%P\", carpeta=PROYECTO).split())`."],
                   "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "Push rechazado", """
Crea un remoto `REMOTO = LAB / "remoto.git"` con `git clone --bare` de `PROYECTO` y dos copias: `ANA = LAB / "ana"` y
`LUIS = LAB / "luis"`. Luis añade `docs/luis.md`, confirma y hace push. Ana añade `docs/ana.md`, confirma e intenta
hacer push (será rechazado); después hace pull y push.

Guarda `resultado_s1 = (push_de_ana_rechazado, commits_en_remoto, autores_distintos_ordenados_en_remoto)`.
""", ["Para el remoto bare los comandos se ejecutan con `carpeta=REMOTO`.",
      "Rechazado: busca `\"rejected\"` en la salida de `git(\"push\", carpeta=ANA, check=False)`.",
      "Autores: `git log --format=%an` en el remoto."],
                   "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Deshacer y etiquetar", """
Ana cambia por error `etl/bronce.py` a `"BORRADO\\n"`, confirma y hace push. Después lo deshace **sin reescribir el
historial**, hace push, crea la etiqueta `v1.0` y la sube.

Guarda `resultado_s2 = (contenido_de_bronce_en_el_remoto, etiquetas_del_remoto, mensaje_del_ultimo_commit_del_remoto)`.
""", ["`git revert --no-edit HEAD`.",
      "Contenido en el remoto: `git(\"show\", \"HEAD:etl/bronce.py\", carpeta=REMOTO)` (añade `\"\\n\"` al final, la "
      "salida viene sin el salto de línea final).",
      "`git push origin v1.0`; etiquetas con `git tag --list`; mensaje con `git log -1 --format=%s`."],
                   "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Borra el laboratorio y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque
(`B18_evaluacion.pdf`).
""")
nb.code('''
shutil.rmtree(LAB, ignore_errors=True)
print("🧹 Laboratorio eliminado")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
