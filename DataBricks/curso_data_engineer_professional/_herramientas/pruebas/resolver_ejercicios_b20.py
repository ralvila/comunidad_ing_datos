"""Prueba de mantenimiento: rellena B20_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''escribir("src/mi_paquete/fechas.py", """
def trimestre(texto):
    return (int(texto[5:7]) - 1) // 3 + 1
""")
if str(PROYECTO / "src") not in sys.path:
    sys.path.insert(0, str(PROYECTO / "src"))
for m in [m for m in sys.modules if m.startswith("mi_paquete")]:
    del sys.modules[m]
from mi_paquete.fechas import trimestre
resultado_m1 = (trimestre("2026-05-14"), trimestre("2026-12-01"))''',
'''escribir("src/mi_paquete/reportes/correo.py", """
from ..limpieza import normalizar_email


def usuario(email):
    return normalizar_email(email).split("@")[0]
""")
for m in [m for m in sys.modules if m.startswith("mi_paquete")]:
    del sys.modules[m]
from mi_paquete.reportes.correo import usuario
resultado_m2 = usuario(" Eva@Empresa.COM ")''',
'''import zipfile
pp = PROYECTO / "pyproject.toml"
pp.write_text(pp.read_text().replace('version = "0.1.0"', 'version = "0.2.0"'))
w = construir_wheel()
with zipfile.ZipFile(w) as z:
    meta = z.read(next(n for n in z.namelist() if n.endswith(".dist-info/METADATA"))).decode()
lineas = meta.splitlines()
resultado_m3 = (w.name, next(l.split(": ", 1)[1] for l in lineas if l.startswith("Version:")),
                tuple(l.split(": ", 1)[1] for l in lineas if l.startswith("Requires-Dist:")))''',
'''def version_comun(disponibles, *rangos):
    s = SpecifierSet("")
    for r in rangos:
        s &= SpecifierSet(r)
    ok = [Version(v) for v in disponibles if Version(v) in s]
    return str(max(ok)) if ok else None
d = ["1.26.4", "2.0.2", "2.1.3", "2.2.6"]
resultado_d1 = (version_comun(d, ">=1.24", "<2.2"), version_comun(d, "<2", ">=2.1"), version_comun(d, "~=2.0", "!=2.2.6"))''',
'''texto = """# dependencias del job
pandas>=2.0,<2.3
pywin32==306 ; sys_platform == "win32"
tomli>=2.0 ; python_version < "3.11"
orjson==3.10.7 ; platform_machine == "x86_64"
requests~=2.32
"""
entorno = {"python_version": "3.12", "sys_platform": "linux", "platform_machine": "x86_64"}
res = []
for l in texto.splitlines():
    l = l.strip()
    if not l or l.startswith("#"):
        continue
    r = Requirement(l)
    if r.marker is None or r.marker.evaluate(entorno):
        res.append((r.name, ",".join(sorted(str(x) for x in r.specifier))))
resultado_d2 = tuple(sorted(res))''',
'''instalado = {"pandas": "2.2.2", "numpy": "2.0.1", "pyarrow": "16.1.0", "libA": "1.0", "libB": "3.2", "libC": "0.9"}
requisitos = {"libA": ["pandas>=2.0", "numpy<2"], "libB": ["pyarrow>=15,<17", "pandas<2.2"],
              "libC": ["numpy>=1.24", "scipy>=1.10"]}
c = []
for lib, reqs in requisitos.items():
    for r in map(Requirement, reqs):
        v = instalado.get(r.name)
        if v is None or Version(v) not in r.specifier:
            c.append((lib, r.name, v))
resultado_s1 = tuple(sorted(c, key=str))''',
'''INDICE = {
    "app": {"1.0": ["etl>=2", "informes>=1"]},
    "etl": {"2.1": ["pandas>=2.2"], "2.0": ["pandas>=2.0,<2.2"]},
    "informes": {"1.3": ["pandas<2.1"], "1.2": ["pandas<2.2"]},
    "pandas": {"2.2.2": [], "2.1.4": [], "2.0.3": []},
}
def resolver_deps(pendientes, elegidos):
    if not pendientes:
        return elegidos
    r, resto = pendientes[0], pendientes[1:]
    if r.name in elegidos:
        return resolver_deps(resto, elegidos) if Version(elegidos[r.name]) in r.specifier else None
    for v in sorted(INDICE[r.name], key=Version, reverse=True):
        if Version(v) in r.specifier:
            sol = resolver_deps(resto + [Requirement(x) for x in INDICE[r.name][v]], {**elegidos, r.name: v})
            if sol:
                return sol
    return None
resultado_s2 = tuple(sorted(resolver_deps([Requirement("app")], {}).items()))''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
