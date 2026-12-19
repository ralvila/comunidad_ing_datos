"""Construye 00_inicio/Tutorial_Databricks_Free_Edition.pdf."""
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, Spacer

from figuras_comun import AQUA, AZUL, NARANJA, TEXTO, VIOLETA, caja as _caja, lienzo as _lienzo
from pdf_estilos import P, caja, codigo, construir, figura, lista, nota_link as L, portada, tabla

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "00_inicio" / "Tutorial_Databricks_Free_Edition.pdf"


def figura_flujo(destino):
    fig, ax = _lienzo(9, 2.2, (0, 25), (0, 4))
    pasos = [("1. Crear\ncuenta", AZUL), ("2. Crear\nGit folder", AQUA), ("3. Abrir\nnotebook", VIOLETA),
             ("4. Conectar\nServerless", NARANJA), ("5. Ejecutar\nconfiguración", TEXTO)]
    for i, (t, c) in enumerate(pasos):
        _caja(ax, 0.2 + i * 5, 0.6, 4.2, 2.8, t, c, tam=9.5)
        if i < 4:
            ax.annotate("", xy=(0.2 + i * 5 + 4.95, 2.0), xytext=(0.2 + i * 5 + 4.45, 2.0),
                        arrowprops=dict(arrowstyle="->", lw=2, color="#666666"))
    fig.savefig(destino, bbox_inches="tight"); plt.close(fig)


ruta_fig = Path(tempfile.mkdtemp()) / "flujo.png"
figura_flujo(ruta_fig)

el = []
el += portada("Tutorial<br/>Databricks Free Edition", "Cómo crear tu cuenta y preparar el curso paso a paso",
              "Curso Data Engineer Professional · Versión 1.0 · Diciembre 2026 · Tiempo estimado: 20 minutos")

el.append(P("Resumen del recorrido", "h1"))
el.append(figura(ruta_fig, "Los cinco pasos para dejar listo tu entorno.", 16))
el.append(P("<b>Databricks Free Edition</b> es la versión gratuita de Databricks para aprender. "
            "Reemplazó a la antigua <i>Community Edition</i>, retirada en 2025"
            + L("Databricks Free Edition (documentación oficial)", "https://docs.databricks.com/aws/en/getting-started/free-edition")
            + ". Incluye cómputo <b>serverless</b> (no tienes que crear clusters), almacenamiento por defecto y "
            "<b>Unity Catalog</b>. Es suficiente para todo este curso."))
el += tabla(["Necesitas", "Detalle"], [
    ["Un correo electrónico", "O una cuenta de Google o Microsoft para iniciar sesión."],
    ["Navegador moderno", "Chrome, Edge, Firefox o Safari actualizados."],
    ["Conexión a internet", "Todo se ejecuta en la nube; no instalas nada en tu computador."],
    ["Costo", "Ninguno. No pide tarjeta de crédito. Uso solo no comercial."],
], anchos=[1.3, 3.7])

el.append(P("Paso 1. Crear la cuenta", "h1"))
el += lista([
    "Abre la página de registro de Free Edition: "
    "<link href='https://login.databricks.com/?dbx_source=docs&amp;intent=CE_SIGN_UP' color='#257de0'>login.databricks.com</link> "
    "(también llegas desde la documentación oficial, botón <i>Sign up for Free Edition</i>).",
    "Elige cómo registrarte: <b>correo electrónico</b> (te llega un código de un solo uso), <b>Google</b> o <b>Microsoft</b>.",
    "Si te pregunta para qué usarás Databricks, elige la opción de aprendizaje personal.",
    "Espera uno o dos minutos: Databricks crea tu <b>workspace</b> automáticamente y te lleva a la página de inicio.",
    "Guarda en favoritos la URL de tu workspace (tiene la forma <i>https://dbc-xxxxxxxx-xxxx.cloud.databricks.com</i>). "
    "Para volver otro día, inicia sesión desde login.databricks.com con el mismo método.",
], numerada=True)
el.append(caja("tip", "Usa siempre el mismo método de inicio de sesión. Si te registras con Google y luego "
                      "entras con un código por correo, podrías terminar en una cuenta distinta."))

el.append(P("Paso 2. Conocer la interfaz", "h1"))
el.append(P("La barra lateral izquierda es el menú principal. Estas son las secciones que usaremos:"))
el += tabla(["Sección", "Para qué la usaremos"], [
    ["Workspace", "Carpetas y notebooks. Aquí importaremos el repositorio del curso."],
    ["Catalog", "Explorador de Unity Catalog: catálogos, esquemas, tablas y volúmenes. Allí verás los datos del curso."],
    ["Compute", "En Free Edition solo hay cómputo serverless; no hace falta crear clusters."],
    ["SQL Editor", "Consultas SQL, alertas y vistas materializadas (Bloques 15, 16 y 24)."],
    ["Jobs &amp; Pipelines", "Pipelines declarativos y Lakeflow Jobs (Bloques 9 a 11, 14 y 15)."],
    ["Tu avatar (arriba a la derecha)", "Settings: preferencias, tema oscuro, tokens de acceso y cuentas de Git vinculadas."],
], anchos=[1.5, 3.5])

el.append(P("Paso 3. Importar el repositorio del curso (Git folder)", "h1"))
el.append(P("Un <b>Git folder</b> es una carpeta del workspace conectada a un repositorio de Git"
            + L("Databricks: operaciones con Git folders", "https://docs.databricks.com/aws/en/repos/git-operations-with-repos")
            + ". Así tendrás todos los notebooks y guías del curso, y podrás recibir actualizaciones."))
el += lista([
    "En la barra lateral, haz clic en <b>Workspace</b> y entra a tu carpeta de usuario (<i>Users &gt; tu correo</i>).",
    "Arriba a la derecha, haz clic en <b>Create &gt; Git folder</b>.",
    "En <b>Git repository URL</b> pega: <i>https://github.com/ralvila/comunidad_ing_datos</i>",
    "En <b>Git provider</b> selecciona <b>GitHub</b>. Deja el nombre de carpeta que propone (<i>comunidad_ing_datos</i>).",
    "Deja <b>Sparse checkout mode</b> desactivado y haz clic en <b>Create Git folder</b>.",
    "Navega a <i>comunidad_ing_datos &gt; DataBricks &gt; curso_data_engineer_professional</i>. Verás las carpetas "
    "<i>00_inicio</i> y <i>bloque_01_...</i> a <i>bloque_25_...</i>",
], numerada=True)
el.append(caja("alerta", "Si Databricks te pide credenciales de Git, ve a <b>Settings &gt; Linked accounts</b>, "
                         "elige <b>GitHub</b> y conéctate con tu cuenta (puedes crear una gratis en github.com). "
                         "El repositorio es público, así que solo necesitas permisos de lectura."))

el.append(P("Paso 4. Abrir el primer notebook y conectar el cómputo", "h1"))
el += lista([
    "Abre <i>bloque_01_ingesta_bronce &gt; B01_teoria_ingesta_bronce</i>.",
    "Arriba a la derecha verás el botón <b>Connect</b>. Haz clic y elige <b>Serverless</b>. "
    "Tarda unos segundos en quedar en verde.",
    "Haz clic en la primera celda de código (la de <b>Configuración</b>) y pulsa <b>Shift + Enter</b>.",
    "Debe aparecer el mensaje <i>Entorno listo</i> y <i>RUTA_DATOS = /Volumes/workspace/curso_dep/datos</i>.",
    "Ejecuta la segunda celda (<b>Preparación</b> del bloque): genera los datos sintéticos del bloque. Luego continúa "
    "celda por celda con <b>Shift + Enter</b>. Para ejecutar todo: menú <b>Run all</b>.",
], numerada=True)
el.append(P("La celda de configuración crea el esquema <i>workspace.curso_dep</i> y el volumen "
            "<i>datos</i>. Este curso no trae archivos de datos: cada bloque genera los suyos (deterministas) en la "
            "celda de preparación. Puedes ver las tablas en <b>Catalog &gt; workspace &gt; curso_dep</b>."))
el.append(caja("nota", "Cada notebook del curso trae su propia celda de configuración al inicio. Si cierras el "
                       "navegador o el cómputo se desconecta por inactividad, <b>vuelve a ejecutar esa celda</b>: "
                       "las variables de Python se pierden al reconectar. Después ejecuta también la celda de preparación."))

el.append(CondPageBreak(8 * cm))
el.append(P("Paso 5. Trabajar sin perder tus cambios", "h1"))
el.append(P("El Git folder refleja el repositorio. Si escribes tus soluciones directamente allí y luego "
            "haces <b>Pull</b>, pueden aparecer conflictos. Recomendación:"))
el += lista([
    "Antes de resolver ejercicios, haz una copia: clic derecho sobre el notebook &gt; <b>Clone</b>, y elige "
    "como destino una carpeta propia, por ejemplo <i>Users/tu correo/mis_ejercicios</i>.",
    "Trabaja en la copia. Las copias no se ven afectadas por los Pull del curso.",
    "Las copias funcionan igual fuera del Git folder: cada notebook trae su configuración y genera sus datos.",
])
el.append(P("Recibir actualizaciones del curso", "h2"))
el += lista([
    "Abre cualquier notebook del Git folder y haz clic en el botón con el nombre de la rama (<i>main</i>), junto al título.",
    "En el diálogo de Git, haz clic en <b>Pull</b>.",
])

el.append(P("Limitaciones de Free Edition que debes conocer", "h1"))
el += tabla(["Limitación", "Impacto en el curso"], [
    ["Solo cómputo serverless", "No hay clusters clásicos ni Spark UI completa. Los Bloques 17 y 18 explican la Spark UI "
                                "y practican con planes (explain) y métricas."],
    ["Cuotas de uso diarias", "Si superas la cuota, el cómputo se apaga hasta el día siguiente. Tus datos y notebooks se conservan."],
    ["Internet saliente restringido", "Sin Kafka ni bases externas: los Bloques 1, 2 y 12 usan fuentes simuladas."],
    ["Sin conectores de bases de datos de Lakeflow Connect ni ubicaciones externas propias", "Bloque 12: teoría y emulador."],
    ["Funciones de cuenta limitadas (service principals, Clean Rooms, algunas tablas del sistema)",
     "Bloques 13, 16, 21 y 22: sintaxis real en el texto y práctica con emuladores en Python."],
    ["Límites de jobs y pipelines simultáneos", "Los ejemplos usan pocos pasos."],
    ["Uso no comercial", "Es para aprender; no se debe usar con datos de producción de una empresa."],
], anchos=[1.7, 3.3])
el.append(P("Fuente: " + "<link href='https://docs.databricks.com/aws/en/getting-started/free-edition-limitations' color='#257de0'>"
            "Free Edition limitations</link>."))

el.append(P("Solución de problemas", "h1"))
el += tabla(["Síntoma", "Causa probable", "Solución"], [
    ["NameError: RUTA_DATOS is not defined", "No se ejecutó la celda de configuración (o el cómputo se reinició).",
     "Ejecuta la primera celda de código del notebook."],
    ["PERMISSION_DENIED al crear el esquema", "Tu catálogo no se llama workspace o no tienes permisos.",
     "En la celda de configuración cambia CATALOGO por uno donde puedas crear esquemas (míralo en Catalog)."],
    ["NameError: T is not defined o tabla inexistente", "No se ejecutó la celda de preparación del bloque.",
     "Ejecuta la segunda celda de código (Preparación)."],
    ["Una celda dice que solo corre en Databricks", "Está protegida con EN_DATABRICKS y una variable USAR_... en False.",
     "Si tu workspace tiene la función, cambia la variable a True y vuelve a ejecutar."],
    ["La celda queda en espera mucho tiempo", "El cómputo serverless se está iniciando o se agotó la cuota diaria.",
     "Espera un minuto; si persiste, revisa el mensaje de cuota y vuelve al día siguiente."],
    ["sparkContext / RDD no disponible", "Serverless usa Spark Connect.", "Es esperado; usa la API de DataFrames."],
], anchos=[1.6, 1.8, 2.2])

el.append(P("Opcional: practicar en tu computador", "h1"))
el.append(P("Si no tienes internet estable, puedes usar Spark local. Requiere Python 3.10 o superior y Java 17 o superior."))
el.append(codigo('''
python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\\Scripts\\activate
pip install pyspark==4.0.1 delta-spark==4.0.0 jupyter "pandas>=2.2,<3" pyarrow
pip install pytest setuptools wheel pyyaml   # bloques 19, 20, 21 y 24
jupyter notebook                   # abre el notebook desde el repo clonado
'''))
el.append(P("La celda de configuración detecta que no estás en Databricks, crea una <i>SparkSession</i> "
            "local con Delta Lake y guarda las tablas en una carpeta temporal. La función <i>display()</i> se "
            "reemplaza por <i>show()</i>. Lo exclusivo de Databricks se practica con los emuladores del curso."))
el.append(Spacer(1, 6))
el.append(caja("tip", "¿Listo? Vuelve al README del curso y empieza por el Bloque 1: primero el notebook de teoría (con sus "
                      "casos hipotéticos), luego la guía en PDF, el cuaderno de ejercicios y, al final, la evaluación."))

construir(DESTINO, el, "Tutorial Databricks Free Edition", "Tutorial · Databricks Free Edition")
