"""Prueba de mantenimiento: rellena B18_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''PROYECTO = LAB / "proyecto"
PROYECTO.mkdir()
git("init", carpeta=PROYECTO)
escribir(PROYECTO / "etl" / "bronce.py", "# bronce\\n")
escribir(PROYECTO / "etl" / "plata.py", "# plata\\n")
git("add", ".", carpeta=PROYECTO)
git("commit", "-m", "Inicio", carpeta=PROYECTO)
resultado_m1 = (int(git("rev-list", "--count", "HEAD", carpeta=PROYECTO)),
                tuple(sorted(git("ls-files", carpeta=PROYECTO).splitlines())))''',
'''git("switch", "-c", "feature/oro", carpeta=PROYECTO)
escribir(PROYECTO / "etl" / "oro.py", "# oro\\n")
git("add", ".", carpeta=PROYECTO)
git("commit", "-m", "Oro", carpeta=PROYECTO)
git("switch", "main", carpeta=PROYECTO)
resultado_m2 = (tuple(sorted(git("branch", "--format=%(refname:short)", carpeta=PROYECTO).splitlines())),
                (PROYECTO / "etl" / "oro.py").exists())''',
'''salida = git("merge", "feature/oro", carpeta=PROYECTO)
resultado_m3 = (int(git("rev-list", "--count", "HEAD", carpeta=PROYECTO)), "Fast-forward" in salida)''',
'''escribir(PROYECTO / ".gitignore", "*.parquet\\ncheckpoints/\\n")
escribir(PROYECTO / "datos.parquet", "x")
escribir(PROYECTO / "checkpoints" / "0" / "offsets", "x")
escribir(PROYECTO / "etl" / "nuevo.py", "# nuevo\\n")
lineas = git("status", "--porcelain", "--untracked-files=all", carpeta=PROYECTO).splitlines()
resultado_d1 = tuple(sorted(l[3:] for l in lineas if l.startswith("??")))''',
'''git("add", ".", carpeta=PROYECTO)
git("commit", "-m", "gitignore y nuevo", carpeta=PROYECTO)
git("switch", "-c", "cambio-luis", carpeta=PROYECTO)
escribir(PROYECTO / "etl" / "plata.py", "# plata v2 (Luis)\\n")
git("commit", "-am", "Luis", carpeta=PROYECTO, autor="Luis")
git("switch", "main", carpeta=PROYECTO)
escribir(PROYECTO / "etl" / "plata.py", "# plata v2 (Ana)\\n")
git("commit", "-am", "Ana", carpeta=PROYECTO)
salida = git("merge", "cambio-luis", carpeta=PROYECTO, check=False)
escribir(PROYECTO / "etl" / "plata.py", "# plata v2\\n")
git("add", "etl/plata.py", carpeta=PROYECTO)
git("commit", "--no-edit", carpeta=PROYECTO)
resultado_d2 = ("CONFLICT" in salida, leer(PROYECTO / "etl" / "plata.py"),
                len(git("log", "-1", "--format=%P", carpeta=PROYECTO).split()))''',
'''REMOTO, ANA, LUIS = LAB / "remoto.git", LAB / "ana", LAB / "luis"
git("clone", "--bare", str(PROYECTO), str(REMOTO))
git("clone", str(REMOTO), str(ANA)); git("clone", str(REMOTO), str(LUIS), autor="Luis")
escribir(LUIS / "docs" / "luis.md", "luis\\n"); git("add", ".", carpeta=LUIS, autor="Luis")
git("commit", "-m", "Docs Luis", carpeta=LUIS, autor="Luis"); git("push", carpeta=LUIS, autor="Luis")
escribir(ANA / "docs" / "ana.md", "ana\\n"); git("add", ".", carpeta=ANA); git("commit", "-m", "Docs Ana", carpeta=ANA)
rechazado = "rejected" in git("push", carpeta=ANA, check=False)
git("pull", carpeta=ANA); git("push", carpeta=ANA)
resultado_s1 = (rechazado, int(git("rev-list", "--count", "HEAD", carpeta=REMOTO)),
                tuple(sorted(set(git("log", "--format=%an", carpeta=REMOTO).splitlines()))))''',
'''escribir(ANA / "etl" / "bronce.py", "BORRADO\\n")
git("commit", "-am", "Error", carpeta=ANA); git("push", carpeta=ANA)
git("revert", "--no-edit", "HEAD", carpeta=ANA); git("push", carpeta=ANA)
git("tag", "v1.0", carpeta=ANA); git("push", "origin", "v1.0", carpeta=ANA)
resultado_s2 = (git("show", "HEAD:etl/bronce.py", carpeta=REMOTO) + "\\n", tuple(git("tag", "--list", carpeta=REMOTO).splitlines()),
                git("log", "-1", "--format=%s", carpeta=REMOTO))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
