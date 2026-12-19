"""
Construye el cuaderno de ejercicios del Bloque 20 (proyectos Python y dependencias): niveles medio, difícil y súper
difícil, con pistas y comprobación automática por huella SHA-256, SIN soluciones.
"""
from bloques import carpeta
from codigo_bloques import PREP_B20
from comun import CuadernoEjercicios, huella
from nb import Notebook
from plantilla import cabecera_ejercicios

DESTINO = carpeta(20) / "B20_ejercicios.ipynb"

# Valores de referencia (calculados con pruebas/resolver_ejercicios_b20.py). El notebook solo lleva sus huellas.
VALORES = {
    'm1': (2, 4),
    'm2': 'eva',
    'm3': ('mi_paquete-0.2.0-py3-none-any.whl', '0.2.0', ('packaging>=21',)),
    'd1': ('2.1.3', None, '2.1.3'),
    'd2': (('orjson', '==3.10.7'), ('pandas', '<2.3,>=2.0'), ('requests', '~=2.32')),
    's1': (('libA', 'numpy', '2.0.1'), ('libB', 'pandas', '2.2.2'), ('libC', 'scipy', None)),
    's2': (('app', '1.0'), ('etl', '2.0'), ('informes', '1.3'), ('pandas', '2.0.3')),
}
ESPERADO = {k: huella(v) for k, v in VALORES.items()}

nb = Notebook()
cuaderno = CuadernoEjercicios(nb)
comprobar = cabecera_ejercicios(nb, 20, """La preparación crea el proyecto `mi_paquete` (estructura `src/`) en
`PROYECTO` y deja `arbol()`, `escribir(ruta, contenido)`, `construir_wheel()`, `instalar_en_libs(wheel)`,
`version_instalada(paquete, rutas)`, `pip(*args)` y las clases `Requirement`, `SpecifierSet` y `Version` del paquete
`packaging`. Para importar el paquete desde el código fuente: `sys.path.insert(0, str(PROYECTO / "src"))`; si cambias
un módulo, borra `mi_paquete*` de `sys.modules` antes de volver a importarlo.""", "b20e", PREP_B20)
nb.code(comprobar)

nb.md("# 🟡 Nivel medio")
cuaderno.ejercicio("m1", "🟡", "Un módulo nuevo", """
Añade `src/mi_paquete/fechas.py` con una función `trimestre(texto)` que reciba `'AAAA-MM-DD'` y devuelva el trimestre
(1 a 4). Impórtala desde el código fuente.

Guarda `resultado_m1 = (trimestre('2026-05-14'), trimestre('2026-12-01'))`.
""", ["`(mes - 1) // 3 + 1`."], "resultado_m1", ESPERADO.get("m1"))

cuaderno.ejercicio("m2", "🟡", "Import relativo en un subpaquete", """
Crea `src/mi_paquete/reportes/correo.py` con `usuario(email)` que use `normalizar_email` del paquete padre mediante
un **import relativo** y devuelva la parte antes de la `@`.

Guarda `resultado_m2 = usuario(' Eva@Empresa.COM ')`.
""", ["`from ..limpieza import normalizar_email`."], "resultado_m2", ESPERADO.get("m2"))

cuaderno.ejercicio("m3", "🟡", "Metadatos del wheel", """
Sube la versión a `0.2.0`, construye el wheel y lee del propio `.whl` (es un zip) el archivo `METADATA`: obtén la
versión y las líneas `Requires-Dist`.

Guarda `resultado_m3 = (nombre_del_wheel, version, requires_dist_como_tupla)`.
""", ["`zipfile.ZipFile(wheel)`; el archivo termina en `.dist-info/METADATA`."], "resultado_m3", ESPERADO.get("m3"))

nb.md("# 🔴 Nivel difícil")
cuaderno.ejercicio("d1", "🔴", "La versión común más alta", """
Escribe `version_comun(disponibles, *rangos)` que devuelva (como texto) la versión **más alta** de `disponibles` que
cumpla todos los rangos, o `None`. Con `disponibles = ["1.26.4", "2.0.2", "2.1.3", "2.2.6"]` (numpy), evalúa:

1. `">=1.24"` y `"<2.2"`.
2. `"<2"` y `">=2.1"`.
3. `"~=2.0"` y `"!=2.2.6"`.

Guarda `resultado_d1` como tupla con las tres respuestas.
""", ["Combina los `SpecifierSet` con `&`."], "resultado_d1", ESPERADO.get("d1"))

cuaderno.ejercicio("d2", "🔴", "Un requirements.txt con marcadores", """
Del texto siguiente, quédate con los requisitos que aplican en un entorno **Python 3.12 en Linux x86_64** e ignora
comentarios y líneas vacías:

```
# dependencias del job
pandas>=2.0,<2.3
pywin32==306 ; sys_platform == "win32"
tomli>=2.0 ; python_version < "3.11"
orjson==3.10.7 ; platform_machine == "x86_64"
requests~=2.32
```

Guarda `resultado_d2` como tupla de tuplas `(nombre, especificador)` ordenada por nombre, con el especificador como
texto de sus partes **ordenadas** y unidas por comas (así no depende de la versión de `packaging`).
""", ["`Requirement(linea).marker.evaluate({...})` con `python_version`, `sys_platform` y `platform_machine`.",
      "`",".join(sorted(str(x) for x in req.specifier))`."], "resultado_d2", ESPERADO.get("d2"))

nb.md("# 🟣 Nivel súper difícil")
cuaderno.ejercicio("s1", "🟣", "pip check en miniatura", """
Con lo instalado y los requisitos de cada librería, lista los conflictos como `(libreria, dependencia, instalada)`
ordenados, y si falta una dependencia usa `instalada = None`:

```python
instalado = {"pandas": "2.2.2", "numpy": "2.0.1", "pyarrow": "16.1.0", "libA": "1.0", "libB": "3.2", "libC": "0.9"}
requisitos = {"libA": ["pandas>=2.0", "numpy<2"], "libB": ["pyarrow>=15,<17", "pandas<2.2"],
              "libC": ["numpy>=1.24", "scipy>=1.10"]}
```

Guarda `resultado_s1` como esa tupla de tuplas.
""", ["`Requirement(r).name` y `.specifier`."], "resultado_s1", ESPERADO.get("s1"))

cuaderno.ejercicio("s2", "🟣", "Un resolutor de dependencias", """
Escribe un resolutor con **vuelta atrás** (*backtracking*): para cada paquete prueba sus versiones de mayor a menor y
acepta la primera que sea compatible con todo lo elegido y lo pedido hasta ahora. Resuelve `app` con este índice:

```python
INDICE = {
    "app": {"1.0": ["etl>=2", "informes>=1"]},
    "etl": {"2.1": ["pandas>=2.2"], "2.0": ["pandas>=2.0,<2.2"]},
    "informes": {"1.3": ["pandas<2.1"], "1.2": ["pandas<2.2"]},
    "pandas": {"2.2.2": [], "2.1.4": [], "2.0.3": []},
    }
```

Guarda `resultado_s2` como tupla ordenada de `(paquete, version)` de la solución.
""", ["Mantén un diccionario de elegidos y una lista de requisitos pendientes; si un paquete no tiene versión "
      "válida, vuelve atrás."], "resultado_s2", ESPERADO.get("s2"))

nb.md("""
---
## 🏁 ¿Terminaste?

Limpia y, si todas las comprobaciones dieron ✅, haz la **evaluación** del bloque (`B20_evaluacion.pdf`).
""")
nb.code('''
borrar_todo()
print("🧹 Proyecto eliminado")
''')

if __name__ == "__main__":
    nb.guardar(DESTINO)
