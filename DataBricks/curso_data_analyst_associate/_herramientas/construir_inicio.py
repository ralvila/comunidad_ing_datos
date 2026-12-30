"""Construye 00_inicio (configuración, tutorial y README), el README general y el de cada bloque."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloque import GUIA, RAIZ, SECCIONES
from configuracion import CONFIG, DATOS, MD_CONFIG
from construir import cargar
from figuras import flujo
from nb import Notebook
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

INICIO = RAIZ / "00_inicio"
D = "https://docs.databricks.com/aws/en/"
CERT = "https://www.databricks.com/learn/certification/data-analyst-associate"
REPO = "https://github.com/ralvila/comunidad_ing_datos"
LOCAL = '''python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\\Scripts\\activate
pip install pyspark==4.0.1 delta-spark==4.0.0 jupyter
jupyter notebook                   # abre los notebooks del repositorio clonado'''


def configuracion():
    nb = Notebook()
    nb.md("# 00 · Configuración del curso\n\n**Curso:** Databricks Certified Data Analyst Associate\n\nEste notebook comprueba "
          "que tu entorno funciona. **No es obligatorio**: cada notebook del curso trae estas mismas celdas.")
    nb.md(MD_CONFIG)
    nb.code(CONFIG)
    nb.code(DATOS)
    nb.md("## 🔎 Primera consulta\n\nSi ves una tabla con cinco categorías, todo está listo.")
    nb.code("%sql\nSELECT categoria, COUNT(DISTINCT id_pedido) AS pedidos, SUM(importe) AS ingresos\nFROM ventas\n"
            "GROUP BY categoria\nORDER BY ingresos DESC")
    nb.md("## 🧹 Empezar de cero (opcional)\n\nPara borrar todo lo del curso, quita los dos guiones del inicio de la línea y "
          "ejecuta. **Borra el esquema completo**, con cualquier tabla que hayas creado dentro.")
    nb.code("%sql\n-- DROP SCHEMA IF EXISTS workspace.curso_analista CASCADE")
    nb.guardar(INICIO / "00_configuracion.ipynb")


def tutorial():
    fig = Path(tempfile.mkdtemp()) / "f.png"
    flujo(fig, ["1. Crear cuenta", "2. Importar el curso", "3. Ejecutar un notebook", "4. Usar el editor SQL", "5. Crear un dashboard"])
    corte = lambda n=8: CondPageBreak(n * cm)  # noqa: E731
    el = portada("Tutorial<br/>Databricks Free Edition", "De cero a tu primera consulta, paso a paso",
                 "Curso Data Analyst Associate · Diciembre de 2026 · Tiempo estimado: 25 minutos")
    el += [P("Resumen", "h1"), figura(fig, "Los cinco pasos para dejar listo tu entorno.", 16),
           P("<b>Databricks Free Edition</b> es la versión gratuita para aprender" + L("Databricks Free Edition", D + "getting-started/free-edition")
             + ". Incluye un <b>SQL warehouse</b>, cómputo serverless para notebooks y <b>Unity Catalog</b>. No instalas nada y no "
             "necesitas saber Python: el curso se trabaja en SQL.")]
    el += tabla(["Necesitas", "Detalle"], [["Un correo electrónico", "O una cuenta de Google o Microsoft"],
                                          ["Un navegador actualizado", "Chrome, Edge, Firefox o Safari"],
                                          ["Costo", "Ninguno. Solo para uso no comercial"]], anchos=[1.3, 3.7])
    el.append(P("Paso 1. Crear la cuenta", "h1"))
    el += lista(["Abre <link href='https://www.databricks.com/learn/free-edition' color='#257de0'>databricks.com/learn/free-edition</link> "
                 "y elige registrarte.", "Entra con correo, Google o Microsoft. Usa siempre el mismo método.",
                 "Espera a que se cree tu <b>workspace</b> y guarda su dirección en favoritos."], numerada=True)
    el += [corte(), P("Paso 2. Importar el curso", "h1"),
           P("Un <b>Git folder</b> es una carpeta conectada a un repositorio" + L("Databricks Git folders", D + "repos/") + ".")]
    el += lista(["En la barra lateral abre <b>Workspace</b> y entra a tu carpeta de usuario.", "Haz clic en <b>Create &gt; Git folder</b>.",
                 f"Pega <i>{REPO}</i>, elige <b>GitHub</b> y pulsa <b>Create Git folder</b>.",
                 "Navega a <i>DataBricks &gt; curso_data_analyst_associate</i>."], numerada=True)
    el += [caja("nota", "Si el Git folder no funciona, descarga un notebook desde GitHub y usa <b>Import</b> en Workspace. Cada "
                        "notebook funciona solo: crea su esquema y sus datos."),
           corte(), P("Paso 3. Ejecutar tu primer notebook", "h1")]
    el += lista(["Abre <i>00_inicio &gt; 00_configuracion</i>.", "En <b>Connect</b>, arriba a la derecha, elige <b>Serverless</b>.",
                 "Ejecuta cada celda con <b>Shift + Enter</b>, de arriba hacia abajo.",
                 "La primera debe mostrar <i>Entorno listo</i>; la segunda, <i>Tablas listas</i>; la tercera, cinco categorías."], numerada=True)
    el += [caja("alerta", "Si cierras el navegador o el cómputo se detiene, vuelve a ejecutar las dos celdas iniciales antes de seguir. "
                          "Es la causa más común de errores."),
           P("Las tablas quedan en <b>Catalog &gt; workspace &gt; curso_analista</b>. Ábrelas en Catalog Explorer: tienen descripciones "
             "en cada columna, como debería tener cualquier tabla real."),
           corte(), P("Paso 4. Usar el editor SQL", "h1"),
           P("Los notebooks son cómodos para aprender, pero el trabajo diario del analista ocurre en el editor SQL"
             + L("SQL editor", D + "sql/user/sql-editor/") + ". Practica también allí:")]
    el += lista(["Abre <b>SQL Editor</b> en la barra lateral.", "Elige el warehouse que trae tu cuenta. Tarda unos segundos en iniciar.",
                 "Selecciona el catálogo <b>workspace</b> y el esquema <b>curso_analista</b>.", "Escribe la consulta y pulsa <b>Run</b>:"],
                numerada=True)
    el += [codigo("SELECT tienda, SUM(importe) AS ingresos\nFROM workspace.curso_analista.ventas\nGROUP BY tienda\nORDER BY ingresos DESC;"),
           P("Las celdas <i>%sql</i> del curso se pueden pegar en el editor sin la línea <i>%sql</i>."),
           corte(), P("Paso 5. Crear un dashboard de prueba", "h1")]
    el += lista(["En <b>Dashboards</b>, pulsa <b>Create dashboard</b>.", "En <b>Data</b>, crea un dataset desde SQL con la consulta anterior.",
                 "Vuelve a la página, agrega una <b>visualización</b> de barras: <i>tienda</i> en un eje e <i>ingresos</i> en el otro.",
                 "Listo. El Bloque 15 explica todo lo demás."], numerada=True)
    el += [corte(), P("Límites de Free Edition", "h1")]
    el += tabla(["Límite", "Qué significa en este curso"], [
        ["Un SQL warehouse 2X-Small", "Los datos del curso son pequeños: alcanza. El Bloque 4 explica los demás tamaños"],
        ["Cuotas de uso", "Si las superas, el cómputo se detiene el resto del día (en casos extremos, del mes). Tus datos se conservan"],
        ["Sin consola de cuenta", "No puedes crear grupos de cuenta; en el Bloque 19 practicas con tu propio usuario"],
        ["Tablas externas y federación", "Necesitan almacenamiento o bases propias; aquí se estudian con su sintaxis y casos"],
        ["Si trabajas solo", "Para compartir puedes ver las pantallas y los permisos, pero no probar con otra persona"]], anchos=[1.7, 3.3])
    el += [P("Fuente oficial: <link href='" + D + "getting-started/free-edition-limitations' color='#257de0'>Free Edition limitations</link>. "
             "Las celdas marcadas con 🧱 usan funciones propias de Databricks. Si tu cuenta no tiene alguna, lee el código y continúa.".replace("🧱", "«Solo en Databricks»")),
           corte(), P("Solución de problemas", "h1")]
    el += tabla(["Síntoma", "Solución"], [
        ["TABLE_OR_VIEW_NOT_FOUND", "Ejecuta las dos celdas iniciales del notebook. En el editor SQL, usa el nombre completo de la tabla"],
        ["PERMISSION_DENIED al crear el esquema", "En la primera celda, cambia CATALOGO por un catálogo donde puedas crear esquemas"],
        ["name 'comprobar' is not defined", "Ejecuta la celda de comprobación del cuaderno de ejercicios"],
        ["La celda espera mucho tiempo", "El cómputo está iniciando. Si persiste, revisa si hay un aviso de cuota"],
        ["Conflictos al hacer Pull", "Trabaja en una copia: clic derecho sobre el notebook, <b>Clone</b>, en una carpeta propia"]], anchos=[2, 3.6])
    el += [corte(), P("Opcional: practicar en tu computador", "h1"),
           P("Necesitas Python 3.10 o superior y Java 17 o 21. Las celdas exclusivas de Databricks se omiten solas."), codigo(LOCAL)]
    construir(INICIO / "Tutorial_Databricks_Free_Edition.pdf", el, "Tutorial Databricks Free Edition", "Tutorial · Databricks Free Edition")


README_INICIO = f"""# 00 · Cómo empezar

📘 Versión con más detalle: [Tutorial_Databricks_Free_Edition.pdf](Tutorial_Databricks_Free_Edition.pdf)

1. Crea una cuenta gratuita en [Databricks Free Edition]({D}getting-started/free-edition).
2. En **Workspace → Create → Git folder**, pega `{REPO}`.
3. Abre `DataBricks/curso_data_analyst_associate/00_inicio/00_configuracion` y conéctate a **Serverless**.
4. Ejecuta las celdas con **Shift + Enter**. Si ves una tabla con cinco categorías, ya puedes ir al
   [Bloque 1](../bloque_01_plataforma/).

Cada notebook trae sus propias celdas de configuración y datos, así que puedes abrir cualquiera por separado.

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `TABLE_OR_VIEW_NOT_FOUND` | Ejecuta las dos primeras celdas de código del notebook. |
| `PERMISSION_DENIED` al crear el esquema | Cambia `CATALOGO` en la primera celda por un catálogo donde tengas permisos. |
| Una celda con 🧱 falla | Usa una función que tu cuenta no tiene. Lee el código y continúa. |

## Opcional: en tu computador

Con Python 3.10 o superior y Java 17 o 21:

```bash
{LOCAL}
```
"""


def readme_bloque(b):
    p, n = f"B{b.n:02d}", b.n
    sig = f"[Bloque {n + 1}](../{cargar(n + 1).carpeta.name}/)" if n < 19 else "[Bloque 20: simulacros](../bloque_20_simulacros/)"
    obj = "\n".join(f"* {o}" for o in b.objetivos)
    ex = "\n".join(f"* **{s}. {SECCIONES[s][0]}** ({SECCIONES[s][1]} %): {t}" for s, t in b.examen.items())
    (b.carpeta / "README.md").write_text(f"""# Bloque {n} · {b.titulo}

**Propósito:** {b.objetivo}

## Orden de estudio

| Paso | Material |
|---|---|
| 1 | 📓 [Notebook de teoría]({b.ruta_teoria.name}): conceptos, ejemplos ejecutables y casos «¿aplica o no?» |
| 2 | 📘 [Guía teórica]({p}_guia_teorica.pdf): la misma teoría para leer y repasar |
| 3 | 🏋️ [Cuaderno de ejercicios]({p}_ejercicios.ipynb): 7 retos con pistas y comprobación automática |
| 4 | 📝 [Evaluación]({p}_evaluacion.pdf): {len(b.preguntas)} preguntas |
| 5 | ✅ [Solucionario]({p}_evaluacion_solucionario.pdf): por qué cada opción es correcta o no |

## Al terminar podrás

{obj}

## Relación con el examen

{ex}

Siguiente: {sig} · [Volver al curso](../README.md)
""", encoding="utf-8")


def readme_general(bs):
    sec = "\n".join(f"| {s}. {t} | {p} % | {', '.join(str(b.n) for b in bs if s in b.examen)} |" for s, (t, p) in SECCIONES.items())
    filas = "\n".join(f"| {b.n:02d} | [{b.titulo}]({b.carpeta.name}/) | {b.corto} |" for b in bs)
    total = sum(len(b.preguntas) for b in bs)
    (RAIZ / "README.md").write_text(f"""# Curso: Databricks Certified Data Analyst Associate

Material en español para preparar la certificación **Databricks Certified Data Analyst Associate**. No necesitas saber
Python ni haber hecho otro curso: se trabaja en **SQL**, con la interfaz de Databricks y los datos de una tienda ficticia,
**Tienda Andina**.

| Pieza de cada bloque | Para qué sirve |
|---|---|
| 📓 **Notebook de teoría** | Explicación sencilla, ejemplos ejecutables, casos «¿aplica o no, y por qué?», ejercicios resueltos |
| 📘 **Guía teórica (PDF)** | La misma teoría para leer, con diagramas, resultados, glosario y notas al pie con enlaces oficiales |
| 🏋️ **Cuaderno de ejercicios** | 7 retos (medio, difícil y súper difícil) con pistas y comprobación automática, sin soluciones |
| 📝 **Evaluación (PDF)** | Preguntas tipo examen |
| ✅ **Solucionario (PDF)** | Por qué cada opción es correcta o incorrecta |

En total: {total} preguntas en los bloques y 135 en tres simulacros en inglés con traducción.

## 🚀 Cómo empezar

1. Sigue [`00_inicio`](00_inicio/): cuenta gratuita, importar el curso y primera consulta.
2. Estudia los bloques **en orden**: notebook, guía, ejercicios, evaluación y solucionario.
3. Termina con el [Bloque 20](bloque_20_simulacros/): simulacros A y B, y el C como **examen final**.

## 📋 Sobre el examen

45 preguntas puntuadas (puede haber hasta 10 sin puntaje) · 90 minutos · 200 USD · solo en inglés · vigencia de 2 años ·
se recomiendan 6 meses de experiencia. Datos de la [página oficial]({CERT}) y de la
[guía del examen]({GUIA}), actualizada el 8 de octubre de 2026.

| Sección | Peso | Bloques |
|---|---|---|
{sec}

## 🗺️ Bloques

| # | Bloque | Temas |
|---|---|---|
{filas}
| 20 | [Simulacros y examen final](bloque_20_simulacros/) | 3 simulacros de 45 preguntas, guía del examen y comprobación de trampas |

## 🗓️ Plan sugerido (8 semanas, unas 6 horas por semana)

| Semana | Bloques | Enfoque |
|---|---|---|
| 1 | 1, 2 y 3 | Plataforma, gobierno e ingesta |
| 2 | 4, 5 y 6 | Consultas y joins |
| 3 | 7 y 8 | Limpieza y consultas avanzadas |
| 4 | 9 y 10 | Tablas, historial y vistas |
| 5 | 11, 12 y 13 | Rendimiento y modelado |
| 6 | 14, 15 y 16 | Visualizaciones, dashboards y alertas |
| 7 | 17, 18 y 19 | Genie y seguridad |
| 8 | 20 | Simulacros y repaso |

## ℹ️ Notas

* Las preguntas son **originales** y siguen los objetivos oficiales. No reproducen preguntas reales del examen.
* Los datos son sintéticos. Cada notebook los crea en `workspace.curso_analista` y funciona aunque lo abras suelto.
* Los ejemplos y ejercicios se ejecutaron en local con Spark 4.0.1 y Delta Lake 4.0. Las celdas con 🧱 usan funciones
  exclusivas de Databricks: se escribieron según la documentación oficial y **no se ejecutaron** en esa prueba.
* Lo que se hace en la interfaz (dashboards, alertas, Genie) se explica con pasos. Databricks cambia sus pantallas con
  frecuencia: si un botón se movió, busca el mismo nombre en la documentación enlazada.
* `_herramientas/` contiene el código que genera el material. No lo necesitas para estudiar.
""", encoding="utf-8")


README_HERR = """# Herramientas (para mantener el curso)

Los notebooks y PDF **se generan con código**. Para corregir algo, edita la fuente y vuelve a generar; no edites el resultado.

```bash
python -m venv .venv && source .venv/bin/activate      # requiere Java 17 o 21
pip install pyspark==4.0.1 delta-spark==4.0.0 reportlab matplotlib nbformat
python construir.py 5            # genera y prueba el bloque 5 (sin número: todos)
python construir_simulacros.py   # bloque 20
python construir_inicio.py       # 00_inicio y todos los README
```

| Archivo | Contenido |
|---|---|
| `contenido/bNN.py` | Todo el bloque NN: teoría, casos, ejercicios con su solución y preguntas |
| `contenido/simulacros/` | Preguntas de los simulacros A, B y C |
| `bloque.py` | Convierte un bloque en notebooks y PDF |
| `configuracion.py` | Celdas iniciales, datos de Tienda Andina y comprobación de ejercicios |
| `construir.py` | Ejecuta la teoría, calcula los resultados, comprueba los ejercicios con y sin solución y escribe los PDF |
| `marcado.py`, `pdf_estilos.py`, `evaluacion.py`, `figuras*.py`, `nb.py` | Formato |

⚠️ `contenido/` incluye las **soluciones** de los ejercicios.
"""

if __name__ == "__main__":
    INICIO.mkdir(exist_ok=True)
    configuracion()
    tutorial()
    (INICIO / "README.md").write_text(README_INICIO, encoding="utf-8")
    bs = [cargar(n) for n in range(1, 20)]
    for b in bs:
        readme_bloque(b)
    readme_general(bs)
    (RAIZ / "_herramientas" / "README.md").write_text(README_HERR, encoding="utf-8")
    print("✅ 00_inicio y README escritos")
