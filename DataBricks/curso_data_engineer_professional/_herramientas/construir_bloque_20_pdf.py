"""Construye la guía teórica en PDF del Bloque 20 (proyectos Python y dependencias)."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloques import carpeta
from casos import seccion_casos_pdf
from comun import DBX
from figuras_bloque_20 import generar_todas
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

DESTINO = carpeta(20) / "B20_guia_teorica.pdf"
fig = generar_todas(Path(tempfile.mkdtemp()))
SALTO = lambda: CondPageBreak(9 * cm)  # noqa: E731
LK = lambda texto, url: f"<link href='{url}' color='#257de0'>{texto}</link>"  # noqa: E731

el = []
el += portada("Bloque 20<br/>Proyectos Python y dependencias",
              "Estructura src/, imports, wheels en volúmenes, entornos serverless y conflictos",
              "Versión 1.0 · Diciembre 2026 · Basada en la guía oficial del examen (9 de octubre de 2026)")

el.append(P("Cómo usar esta guía", "h1"))
el.append(P("Acompaña al notebook <b>B20_teoria_proyectos_python</b>, que crea un paquete con estructura src/, lo "
            "importa como en un Git folder, construye e instala su wheel y razona sobre versiones con el paquete "
            "packaging. Cubre los objetivos 1.1 y 1.2."))

el.append(P("1. Estructura de un proyecto", "h1"))
el.append(codigo('''
repo/
├── databricks.yml            # bundle (Bloque 21)
├── pyproject.toml            # [project] name, version, dependencies
├── src/mi_paquete/__init__.py
├── src/mi_paquete/limpieza.py
├── src/mi_paquete/reportes/resumen.py
└── tests/test_limpieza.py
'''))
el.append(codigo('''
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "mi_paquete"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["packaging>=21"]
'''))

el.append(SALTO())
el.append(P("2. Imports en Databricks", "h1"))
el += lista([
    "Carpeta del notebook en sys.path (DBR 11.3+); en Git folders también la raíz del repo" +
    L("Workspace modules", DBX + "files/workspace-modules") + ".",
    "CWD = carpeta del notebook (DBR 14.0+). En serverless el CWD no está garantizado: rutas absolutas /Workspace/...",
    "Otra carpeta: sys.path.append(os.path.abspath('../src')). Desde DBR 13.3 llega también a los ejecutores.",
    "from .limpieza import f / from ..limpieza import f solo dentro de un paquete importado; ejecutado suelto da "
    "'attempted relative import with no known parent package'.",
    "Cambios en un módulo ya importado: %autoreload 2 (solo driver) o reiniciar Python.",
])

el.append(P("3. Wheels y distribución", "h1"))
el.append(figura(fig["ciclo"], "Figura 1. Construir, publicar en un volumen e instalar.", 16))
el += lista([
    "Nombre: distribución-versión-python-abi-plataforma.whl; py3-none-any = Python puro.",
    "Se construye con python -m build, uv build o pip wheel; los bundles lo hacen al desplegar.",
    "Volúmenes de Unity Catalog, archivos del workspace o repositorio privado. DBFS para librerías: obsoleto "
    "(deshabilitado por defecto desde DBR 15.1)" + L("Libraries", DBX + "libraries/") + ".",
])

el.append(SALTO())
el.append(P("4. Instalar dependencias", "h1"))
el += tabla(["Dónde", "Cómo", "Alcance"], [
    ["Notebook", "%pip install x==1.2 · -r requirements.txt · restartPython()", "Esa sesión"],
    ["Cómputo clásico", "Libraries: PyPI, volumen, workspace", "Todo el cluster"],
    ["Serverless notebook", "Panel Environment: versión + Dependencies", "Ese notebook"],
    ["Job serverless", "environments: environment_version + dependencies", "Tareas con ese environment_key"],
], anchos=[1.6, 3.6, 1.8])
el.append(figura(fig["precedencia"], "Figura 2. Precedencia de librerías de Python.", 16))
el.append(codigo('''
environments:
  - environment_key: default
    spec:
      environment_version: "4"
      dependencies:
        - /Volumes/main/libs/librerias/mi_paquete-0.1.1-py3-none-any.whl
        - requests==2.32.3
'''))
el += lista([
    "Fija la versión del entorno en los jobs; sin ella, se usa la última disponible al crear el job" +
    L("Serverless environment", DBX + "compute/serverless/dependencies") + ".",
    "Nunca instales pyspark ni librerías que dependan de él. Serverless: sin init scripts; arquitectura no garantizada.",
])

el.append(P("5. Versiones y conflictos", "h1"))
el += tabla(["Especificador", "Significado"], [
    ["==2.1.3", "Exacta"], [">=2.1,<3", "Cualquier 2.x desde 2.1"], ["~=2.1", ">=2.1, ==2.*"], ["!=2.2.0", "Excluye una"],
], anchos=[2.0, 4.0])
el += tabla(["Síntoma", "Solución"], [
    ["ModuleNotFoundError en el job", "Declarar la dependencia en el environment del job"],
    ["Versión vieja tras %pip", "dbutils.library.restartPython()"],
    ["ResolutionImpossible", "Ajustar versiones o separar entornos por tarea"],
    ["Wheel cambiado pero código viejo", "Subir la versión"],
    ["No matching distribution", "Versión, requires-python o index-url"],
], anchos=[2.8, 3.8])
el.append(caja("examen", "Raíz del Git folder en sys.path · imports relativos en paquetes · %pip > cómputo > runtime · "
                         "restartPython · environments con environment_version · wheels en /Volumes · DBFS obsoleto."))
el.append(caja("bien", "src/ layout · wheels versionados · versiones fijadas en producción · módulos en lugar de %run."))
el.append(caja("mal", "pyspark con %pip · misma versión tras cambiar código · dependencias solo en el notebook · DBFS."))
el += seccion_casos_pdf(20, 6)

el.append(SALTO())
el.append(P("7. Glosario español-inglés", "h1"))
el += tabla(["Español", "Inglés", "Definición breve"], [
    ["Paquete", "Package", "Carpeta con __init__.py importable"],
    ["Rueda", "Wheel", "Formato instalable de un paquete Python"],
    ["Especificador de versión", "Version specifier", "Rango aceptado de versiones (PEP 440)"],
    ["Entorno", "Environment", "Versión base + dependencias en serverless"],
    ["Precedencia", "Precedence", "Qué copia de una librería gana"],
], anchos=[1.9, 1.8, 2.7])
el.append(P("8. Bibliografía y recursos", "h1"))
el += lista([
    "Databricks. <i>Work with Python and R modules</i>. " + LK("docs.databricks.com", DBX + "files/workspace-modules"),
    "Databricks. <i>Install libraries</i>. " + LK("docs.databricks.com", DBX + "libraries/"),
    "Databricks. <i>Configure the serverless environment</i>. " +
    LK("docs.databricks.com", DBX + "compute/serverless/dependencies"),
    "Python Packaging Authority. <i>Writing your pyproject.toml</i>. " +
    LK("packaging.python.org", "https://packaging.python.org/en/latest/guides/writing-pyproject-toml/"),
])

construir(DESTINO, el, "Bloque 20 - Proyectos Python y dependencias", "Bloque 20 · Proyectos Python y dependencias")
