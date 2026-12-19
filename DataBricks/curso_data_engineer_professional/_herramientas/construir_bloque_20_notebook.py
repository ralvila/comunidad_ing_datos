"""Construye el notebook de teoría del Bloque 20 · Proyectos Python y dependencias."""
from bloques import notebook_teoria
from codigo_bloques import PREP_B20
from comun import DBX, refs, sup
from nb import Notebook
from plantilla import cabecera, casos, cierre, configuracion, resuelto

N = 20
nb = Notebook()
cabecera(nb, N, "2,5 horas", [
    "Estructurar un proyecto Python con **`src/`**, paquetes y **`pyproject.toml`**.",
    "Entender cómo se **importan** módulos en Databricks (Git folders, `sys.path`, imports relativos).",
    "Construir un **wheel** y distribuirlo desde un **volumen de Unity Catalog**.",
    "Instalar dependencias en notebooks, cómputo, **serverless** y jobs, y conocer la **precedencia**.",
    "Diagnosticar y resolver **conflictos de versiones** y fallos de instalación.",
], [
    "Preparación del entorno",
    "Del notebook al proyecto",
    "Imports en Databricks",
    "Empaquetar: el wheel",
    "Instalar dependencias en Databricks",
    "Versiones y conflictos",
    "Diagnóstico de fallos de instalación",
    "Buenas prácticas, malas prácticas y tips para el examen",
    "Ejercicios con soluciones explicadas",
    "Resumen",
])
configuracion(nb, "b20", PREP_B20, """
La preparación escribe un pequeño **repositorio** en una carpeta temporal: el paquete `mi_paquete` con estructura
`src/`, su `pyproject.toml` y una prueba. Las funciones:

* `arbol()` muestra la estructura; `escribir(ruta, contenido)` añade o cambia archivos.
* `construir_wheel()` genera el `.whl` con pip y `instalar_en_libs(wheel)` lo instala en una carpeta aparte para no
  tocar el entorno del curso (en Databricks usarías `%pip install`).
* `version_instalada(paquete)` lee la versión de los metadatos; `Requirement`, `SpecifierSet` y `Version` (del paquete
  `packaging`) sirven para razonar sobre versiones como lo hace pip.
""")

# 2
nb.md(f"""
## 2. Del notebook al proyecto

Cuando la lógica se reutiliza o va a producción, sale de los notebooks a un **proyecto**{sup(1)}:

```
repo/
├── databricks.yml              # bundle (Bloque 21)
├── pyproject.toml              # nombre, versión, dependencias, cómo construir
├── src/mi_paquete/
│   ├── __init__.py             # lo hace paquete; define la API pública
│   ├── limpieza.py
│   └── reportes/resumen.py     # subpaquete
├── notebooks/ o resources/     # orquestación: leen, llaman a mi_paquete y escriben
└── tests/test_limpieza.py      # pruebas (Bloque 19)
```

* **`src/` layout**: el código no se importa "por casualidad" desde la raíz; las pruebas usan el paquete instalado.
* `pyproject.toml` (PEP 621): `[project]` con `name`, `version`, `requires-python`, `dependencies`; `[build-system]`
  con el *backend* (setuptools, hatchling, uv…). Las plantillas de bundles de Databricks generan esta estructura.
""" + refs([(1, "Work with Python and R modules", DBX + "files/workspace-modules")]))
nb.code('''
arbol()
print()
print((PROYECTO / "pyproject.toml").read_text())
''')

# 3
nb.md(f"""
## 3. Imports en Databricks

Python busca módulos en `sys.path`. En Databricks{sup(1)}:

* El **directorio del notebook** (DBR 11.3+) está en `sys.path`; en **Git folders**, también la **raíz del repo**.
* Desde DBR 14.0 el directorio de trabajo (CWD) es el del notebook. En **serverless** el CWD no está garantizado:
  usa rutas absolutas (`/Workspace/...`).
* Para otra carpeta: `sys.path.append(os.path.abspath("../src"))`. Desde DBR 13.3 lo añadido a `sys.path` llega
  también a los ejecutores (UDF).
* Dentro de un paquete, **imports relativos**: `from .limpieza import x` (mismo paquete) o `from ..limpieza import x`
  (paquete padre). Solo funcionan si el módulo se importa **como parte del paquete**, no ejecutado suelto.
* Si cambias un módulo ya importado: `%load_ext autoreload` + `%autoreload 2` (solo en el driver) o reinicia Python.
""")
nb.code('''
sys.path.insert(0, str(PROYECTO / "src"))        # como hace Databricks con la raíz de un Git folder
import mi_paquete
from mi_paquete.reportes.resumen import dominios
print(mi_paquete.normalizar_email("  Ana@Correo.COM "))
print(dominios([" a@Correo.com", "b@empresa.co", None, "C@CORREO.COM"]))
print("Cargado desde:", Path(mi_paquete.__file__).parent)
''')
nb.code('''
# Ejecutar el módulo suelto (no como parte del paquete) rompe el import relativo
r = subprocess.run([sys.executable, str(PROYECTO / "src/mi_paquete/reportes/resumen.py")], capture_output=True, text=True)
print(r.stderr.strip().splitlines()[-1])
sys.path.remove(str(PROYECTO / "src"))
for m in [m for m in sys.modules if m.startswith("mi_paquete")]:
    del sys.modules[m]
''')
casos(nb, N, "donde_codigo")

# 4
nb.md("""
## 4. Empaquetar: el wheel

Un **wheel** (`.whl`) es el formato instalable de un paquete: un zip con el código y los metadatos (nombre, versión,
dependencias). Su nombre lo dice todo: `mi_paquete-0.1.0-py3-none-any.whl` = paquete, versión, Python 3, sin ABI,
cualquier plataforma (Python puro).

* Se construye con `python -m build`, `uv build` o `pip wheel`. Los **bundles** lo construyen al desplegar
  (`artifacts`, Bloque 21).
* **Cada cambio, una versión nueva**: los entornos se guardan en caché y la misma versión no se reinstala.
* Distribución: un **volumen de Unity Catalog** (`/Volumes/cat/esq/vol/mi_paquete-0.1.0-py3-none-any.whl`), archivos
  del workspace o un repositorio privado de paquetes. **DBFS** para librerías está obsoleto.
""")
nb.code('''
wheel = construir_wheel()
print("Wheel:", wheel.name)
print("Instalado en la carpeta de la demo:", instalar_en_libs(wheel))
import mi_paquete
print("Versión según los metadatos:", version_instalada("mi_paquete", [LIBS]))
print("Cargado desde:", Path(mi_paquete.__file__).parent)
''')
nb.code('''
USAR_VOLUMEN = False   # pon True en Databricks para copiar el wheel a un volumen tuyo
if EN_DATABRICKS and USAR_VOLUMEN:
    VOLUMEN = f"/Volumes/{CATALOGO}/{ESQUEMA}/librerias"
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOGO}.{ESQUEMA}.librerias")
    shutil.copy(wheel, f"{VOLUMEN}/{wheel.name}")
    print("Copiado. Instálalo con:  %pip install", f"{VOLUMEN}/{wheel.name}")
else:
    print("Demo local: en Databricks, copia el wheel a /Volumes/<catálogo>/<esquema>/<volumen>/ e instálalo desde ahí.")
''')

# 5
nb.md(f"""
## 5. Instalar dependencias en Databricks

| Dónde | Cómo | Alcance |
|---|---|---|
| **Notebook** | `%pip install paquete==1.2.3` o `%pip install -r /Volumes/.../requirements.txt`; luego `dbutils.library.restartPython()` si ya estaba importado | Solo esa sesión del notebook |
| **Cómputo clásico** | *Libraries* del cluster: PyPI, volumen, workspace | Todos los notebooks y jobs del cluster |
| **Serverless (notebook)** | Panel **Environment**: versión del entorno + *Dependencies* (lo mismo que un requirements.txt: PyPI, wheels o carpetas de proyecto en `/Volumes/...` o `/Workspace/...`) | Ese notebook |
| **Job serverless** | `environments` del job (`environment_version` + `dependencies`) y cada tarea con su `environment_key` | Las tareas que lo usan |

**Precedencia** (de mayor a menor){sup(2)}: 1) carpeta actual en un Git folder, 2) raíz del Git folder, 3) librerías
del notebook (`%pip`), 4) librerías del cómputo, 5) librerías del runtime, 6) carpeta actual fuera de Git folders,
7) rutas añadidas a `sys.path`.

* **Fija la versión del entorno serverless** en los jobs para que las ejecuciones sean repetibles.
* **Nunca** instales `pyspark` ni librerías que dependan de él: rompe la sesión.
* En serverless no hay init scripts ni políticas de cómputo: todo va por el entorno.
""" + refs([(2, "Install libraries (precedence)", DBX + "libraries/"),
            (3, "Configure the serverless environment", DBX + "compute/serverless/dependencies")]))
nb.code('''
if EN_DATABRICKS:
    print("Runtime / entorno:", os.environ.get("DATABRICKS_RUNTIME_VERSION"))
for p in ("pyspark", "delta-spark", "packaging", "pandas", "pyarrow"):
    print(f"{p:12s}", version_instalada(p) or "no instalado")
''')
casos(nb, N, "instalar")

# 6
nb.md(f"""
## 6. Versiones y conflictos

Las dependencias se declaran con **especificadores** (PEP 440):

| Especificador | Significa |
|---|---|
| `==2.1.3` | Exactamente esa (máxima reproducibilidad) |
| `>=2.1,<3` | Cualquier 2.x desde la 2.1 |
| `~=2.1` | Compatible: `>=2.1, ==2.*` |
| `!=2.2.0` | Cualquiera menos esa |

Un **conflicto** ocurre cuando dos paquetes piden rangos que no se cruzan, o cuando lo que instalas choca con una
librería del runtime. pip resuelve al instalar (y avisa: `ERROR: pip's dependency resolver ... incompatible`);
`pip check` revisa lo ya instalado.

Estrategias:

* **Producción**: versiones fijadas (`==`) o un archivo bloqueado (`uv lock`, `pip-compile`) + versión del entorno o
  runtime fijada.
* **Librerías**: rangos amplios (`>=x,<y`) para no bloquear a quien las instala.
* Si dos dependencias son incompatibles, sepáralas en **tareas con entornos distintos** dentro del mismo job.
""")
nb.code('''
rango_a = SpecifierSet(">=1.5,<2.1")      # lo que pide libA
rango_b = SpecifierSet(">=2.0")           # lo que pide libB
disponibles = [Version(v) for v in ("1.4.4", "1.5.3", "2.0.3", "2.1.4", "2.2.2")]
print("Cumplen A:", [str(v) for v in disponibles if v in rango_a])
print("Cumplen B:", [str(v) for v in disponibles if v in rango_b])
print("Cumplen ambas:", [str(v) for v in disponibles if v in rango_a & rango_b])
print("¿Y si B pide >=2.1?", [str(v) for v in disponibles if v in rango_a & SpecifierSet(">=2.1")] or "sin solución")
''')
nb.md("""
Con `>=1.5,<2.1` y `>=2.0` la única versión válida es la 2.0.3: pip la elegiría. Si `libB` subiera su mínimo a 2.1,
**no hay solución**: hay que cambiar la versión de una de las dos librerías.
""")
casos(nb, N, "conflictos")

# 7
nb.md("""
## 7. Diagnóstico de fallos de instalación

| Síntoma | Causa | Solución |
|---|---|---|
| `ModuleNotFoundError` en un job que en el notebook funcionaba | La dependencia estaba en el notebook, no en el entorno del job | Declárala en el `environment` o en las librerías de la tarea |
| `ImportError` / versión vieja tras `%pip install` | El módulo ya estaba cargado | `dbutils.library.restartPython()` |
| `No matching distribution found` | Versión inexistente, Python incompatible o sin acceso a PyPI | Revisa la versión, `requires-python` o configura un repositorio privado / `index-url` |
| `ResolutionImpossible` | Rangos incompatibles | Ajusta versiones o separa entornos |
| El job usa el código viejo de tu wheel | Misma versión en caché | Sube la versión |
| `attempted relative import with no known parent package` | Módulo ejecutado suelto | Impórtalo como parte del paquete |
| Falla una librería con código nativo en serverless | Arquitectura distinta | Wheels de Python puro o por plataforma |

Los registros de instalación están en el panel Environment (*pip logs*) en serverless, en la pestaña *Libraries* del
cluster y en la salida de la celda de `%pip`.
""")

# 8
nb.md("""
## 8. Buenas prácticas, malas prácticas y tips para el examen

**✅ Buenas prácticas**

* `src/` layout, `pyproject.toml`, pruebas en `tests/`.
* Wheels versionados en volúmenes de Unity Catalog o en un repositorio privado.
* Versiones fijadas en producción y versión del entorno serverless fijada en los jobs.
* Imports de módulos en lugar de `%run` para código de producción.

**❌ Malas prácticas**

* Librerías en DBFS; instalar `pyspark` con `%pip`.
* Reutilizar la misma versión del wheel tras cambiar el código.
* Dependencias solo en el notebook interactivo y no en el job.
* Init scripts para librerías de Python.

**🎯 Tips para el examen**

* Raíz del Git folder en `sys.path`; CWD = carpeta del notebook (DBR 14+); serverless: rutas absolutas.
* `from .modulo import f` solo dentro de un paquete importado.
* Precedencia: Git folder > `%pip` > cómputo > runtime.
* `%pip install` → `dbutils.library.restartPython()`.
* Serverless: panel Environment / `environments` del job con `environment_version`.
* Wheels desde `/Volumes/...`; DBFS obsoleto para librerías.
""")

# 9
nb.md("## 9. Ejercicios con soluciones explicadas")
resuelto(nb, "🟢", 1, "Leer el nombre de un wheel", """
Separa el nombre del wheel construido en sus partes: distribución, versión, etiqueta de Python, ABI y plataforma.
""", """
El formato es `{distribución}-{versión}-{python}-{abi}-{plataforma}.whl`. `py3-none-any` = Python puro.
""", '''
partes = wheel.name[:-4].split("-")
print(dict(zip(["distribucion", "version", "python", "abi", "plataforma"], partes)))
''')
resuelto(nb, "🟡", 2, "Subir la versión", """
Cambia la versión del proyecto a `0.1.1`, vuelve a construir e instalar el wheel y comprueba la versión instalada.
""", """
Sin subir la versión, un entorno en caché seguiría usando el código viejo. Las herramientas como `uv version --bump`
o los bundles automatizan esto.
""", '''
pp = PROYECTO / "pyproject.toml"
pp.write_text(pp.read_text().replace('version = "0.1.0"', 'version = "0.1.1"'))
nuevo = construir_wheel()
instalar_en_libs(nuevo)
print(nuevo.name, "→", version_instalada("mi_paquete", [LIBS]))
''')
resuelto(nb, "🔴", 3, "¿Qué versiones cumplen?", """
Con las versiones `1.9.0, 2.0.0, 2.3.1, 2.9.9, 3.0.0` de una librería, ¿cuáles cumplen `~=2.0`, `>=2,<3` y
`>=2.3,!=2.9.9`?
""", """
`~=2.0` equivale a `>=2.0, ==2.*`: igual que `>=2,<3` en este caso.
""", '''
vs = [Version(v) for v in ("1.9.0", "2.0.0", "2.3.1", "2.9.9", "3.0.0")]
for spec in ("~=2.0", ">=2,<3", ">=2.3,!=2.9.9"):
    print(f"{spec:14s}", [str(v) for v in vs if v in SpecifierSet(spec)])
''')
resuelto(nb, "🟣", 4, "Un pip check en miniatura", """
Con lo instalado `{"pandas": "2.2.2", "numpy": "1.26.4", "pyarrow": "14.0.1"}` y los requisitos
`libX: pandas>=2.0, numpy<2` y `libY: pyarrow>=15, pandas<2.3`, lista los conflictos como hace `pip check`.
""", """
Para cada requisito, se compara la versión instalada con el especificador. `Requirement` separa nombre y
especificador.
""", '''
instalado = {"pandas": "2.2.2", "numpy": "1.26.4", "pyarrow": "14.0.1"}
requisitos = {"libX": ["pandas>=2.0", "numpy<2"], "libY": ["pyarrow>=15", "pandas<2.3"]}
for lib, reqs in requisitos.items():
    for r in map(Requirement, reqs):
        if Version(instalado[r.name]) not in r.specifier:
            print(f"{lib} requiere {r}, pero hay {r.name} {instalado[r.name]}")
''')

nb.md("Limpieza:")
nb.code('''
borrar_todo()
print("🧹 Bloque limpio")
''')
cierre(nb, N, [
    "Proyecto con src/, pyproject.toml y tests/; el notebook solo orquesta.",
    "Raíz del Git folder y carpeta del notebook en sys.path; imports relativos solo dentro de paquetes.",
    "Wheel versionado en un volumen de Unity Catalog; cada cambio, una versión nueva.",
    "%pip (notebook) > librerías del cómputo > runtime; serverless con el panel Environment y environments en jobs.",
    "Conflictos: rangos que no se cruzan; fija versiones en producción o separa entornos.",
])
nb.guardar(notebook_teoria(N))
