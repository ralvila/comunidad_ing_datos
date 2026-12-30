"""Construye el Bloque 20: simulacros A, B y C, notebook de verificación, guía del examen y README."""
import tempfile
from pathlib import Path

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from bloque import GUIA, RAIZ, SECCIONES
from configuracion import CONFIG
from contenido.simulacros.a import A
from contenido.simulacros.b import B
from contenido.simulacros.c import C
from contenido.simulacros.comun import DISTRIBUCION, comprobar
from evaluacion import balancear, construir_evaluacion
from figuras import flujo
from figuras_comun import AZUL, TEXTO, guardar, plt
from nb import Notebook
from pdf_estilos import P, caja, construir, figura, lista, nota_link as L, portada, tabla

CARPETA = RAIZ / "bloque_20_simulacros"
CERT = "https://www.databricks.com/learn/certification/data-analyst-associate"
SIMULACROS = {"A": balancear(A, semilla=2001), "B": balancear(B, semilla=2002), "C": balancear(C, semilla=2003)}
CORTOS = {1: "Plataforma", 2: "Gestión de datos", 3: "Importar datos", 4: "Ejecutar consultas", 5: "Analizar consultas",
          6: "Dashboards", 7: "Genie", 8: "Modelado", 9: "Seguridad"}

# (título, explicación, código). Se ejecuta en Databricks Free Edition y en local.
DEMOS = [
    ("Un filtro con <> también elimina los nulos",
     "10 pedidos: 3 con estado nulo y 2 cancelados. **Predice** el conteo antes de ejecutar.",
     """CREATE OR REPLACE TEMP VIEW v_orders AS
SELECT * FROM VALUES (1,'ok'),(2,'ok'),(3,'ok'),(4,'ok'),(5,'ok'),(6,'cancelled'),(7,'cancelled'),
                     (8,NULL),(9,NULL),(10,NULL) AS t(order_id, status);
SELECT COUNT(*) AS filas, (SELECT COUNT(*) FROM v_orders WHERE status IS DISTINCT FROM 'cancelled') AS con_nulos
FROM v_orders
WHERE status <> 'cancelled'""", [(5, 8)]),
    ("UNION, UNION ALL, INTERSECT y EXCEPT",
     "La tabla a tiene 100 filas, la b tiene 80 y comparten 30. ¿Cuántas filas da cada operador?",
     """CREATE OR REPLACE TEMP VIEW a AS SELECT id FROM range(0, 100);
CREATE OR REPLACE TEMP VIEW b AS SELECT id FROM range(70, 150);
SELECT (SELECT COUNT(*) FROM (SELECT * FROM a UNION SELECT * FROM b))     AS con_union,
       (SELECT COUNT(*) FROM (SELECT * FROM a UNION ALL SELECT * FROM b)) AS con_union_all,
       (SELECT COUNT(*) FROM (SELECT * FROM a INTERSECT SELECT * FROM b)) AS con_intersect,
       (SELECT COUNT(*) FROM (SELECT * FROM a EXCEPT SELECT * FROM b))    AS con_except""", [(150, 180, 30, 70)]),
    ("LEFT JOIN: el filtro de la tabla derecha va en ON",
     "Ana compró en 2026, Luis solo en 2025 y Sara nunca. ¿Quién aparece en cada versión?",
     """CREATE OR REPLACE TEMP VIEW c AS SELECT * FROM VALUES (1,'Ana'),(2,'Luis'),(3,'Sara') AS t(id, name);
CREATE OR REPLACE TEMP VIEW o AS
SELECT * FROM VALUES (10, 1, DATE'2026-02-01'), (11, 2, DATE'2025-05-01') AS t(order_id, customer_id, order_date);
SELECT 'filtro en WHERE' AS version, c.name, COUNT(o.order_id) AS orders
FROM c LEFT JOIN o ON c.id = o.customer_id
WHERE o.order_date >= '2026-01-01' GROUP BY c.name
UNION ALL
SELECT 'filtro en ON', c.name, COUNT(o.order_id)
FROM c LEFT JOIN o ON c.id = o.customer_id AND o.order_date >= '2026-01-01' GROUP BY c.name
ORDER BY version, name""",
     [("filtro en ON", "Ana", 1), ("filtro en ON", "Luis", 0), ("filtro en ON", "Sara", 0), ("filtro en WHERE", "Ana", 1)]),
    ("LEFT ANTI JOIN: los que no tienen coincidencia",
     "Usa las vistas de la celda anterior. ¿Qué cliente devuelve?",
     "SELECT c.* FROM c LEFT ANTI JOIN o ON c.id = o.customer_id", [(3, "Sara")]),
    ("El orden de AVG y COALESCE cambia el resultado",
     "Cuatro pedidos con descuentos 10, 20, nulo y nulo. ¿Qué da cada expresión?",
     """SELECT AVG(COALESCE(d, 0)) AS nulos_como_cero, COALESCE(AVG(d), 0) AS nulos_ignorados
FROM VALUES (10), (20), (NULL), (NULL) AS t(d)""", [(7.5, 15.0)]),
    ("Una llave duplicada en la dimensión duplica los ingresos",
     "El cliente 1 aparece dos veces en la dimensión. ¿Cuánto suma el informe si el total real es 300?",
     """WITH ventas AS (SELECT * FROM VALUES (1, 100), (2, 200) AS t(id, importe)),
     clientes AS (SELECT * FROM VALUES (1, 'Ana'), (1, 'Ana R.'), (2, 'Luis') AS t(id, nombre))
SELECT (SELECT SUM(importe) FROM ventas) AS real, SUM(v.importe) AS informe
FROM ventas v JOIN clientes c ON v.id = c.id""", [(300, 400)]),
    ("El promedio de promedios no es el promedio",
     "Un día con 1 pedido de 100 y otro con 9 pedidos de 10. ¿Cuál es el promedio por pedido?",
     """WITH dias AS (SELECT * FROM VALUES (1, 100, 1), (2, 90, 9) AS t(dia, importe, pedidos))
SELECT AVG(importe / pedidos) AS promedio_de_promedios, SUM(importe) / SUM(pedidos) AS promedio_real FROM dias""",
     [(55.0, 19.0)]),
    ("Acumulado por tienda con una ventana",
     "¿Dónde se reinicia el acumulado?",
     """SELECT store_id, sale_date, sales, SUM(sales) OVER (PARTITION BY store_id ORDER BY sale_date) AS acumulado
FROM VALUES (1, 1, 10), (1, 2, 20), (2, 1, 5), (2, 2, 7) AS t(store_id, sale_date, sales)
ORDER BY store_id, sale_date""", [(1, 1, 10, 10), (1, 2, 20, 30), (2, 1, 5, 5), (2, 2, 7, 12)]),
    ("TRY_CAST, TRIM e INITCAP",
     "¿Qué devuelve cada expresión con un dato sucio?",
     "SELECT TRY_CAST('N/A' AS DECIMAL(10,2)) AS importe, INITCAP(TRIM('  aNA rOJAS ')) AS nombre", [(None, "Ana Rojas")]),
    ("Time travel y RESTORE",
     "Un DELETE equivocado borra dos filas. EXCEPT las encuentra y RESTORE las recupera.",
     """CREATE OR REPLACE TABLE sim_pedidos AS SELECT id, id * 10 AS importe FROM range(1, 6);
DELETE FROM sim_pedidos WHERE id > 3;
SELECT * FROM sim_pedidos VERSION AS OF 0 EXCEPT SELECT * FROM sim_pedidos ORDER BY id""", [(4, 40), (5, 50)]),
    ("Volver al estado anterior", "¿Cuántas filas quedan después de restaurar? Al final se borra la tabla.",
     """RESTORE TABLE sim_pedidos TO VERSION AS OF 0;
SELECT COUNT(*) AS filas FROM sim_pedidos""", [(5,)]),
]


def notebook():
    nb = Notebook()
    nb.md("""
# Bloque 20 · Comprueba las trampas de los simulacros

**Curso:** Databricks Certified Data Analyst Associate · **Tiempo estimado:** 25 minutos

> ⚠️ **Ábrelo después de presentar y corregir los tres simulacros.** Aquí se ven resultados de varias preguntas.

En el examen no puedes ejecutar código: hay que **predecir** el resultado. En cada celda:

1. Lee el código y escribe tu predicción en un papel.
2. Ejecuta la celda y compara.
3. Cambia un dato, predice otra vez y vuelve a ejecutar.
""")
    nb.md("## ⚙️ Configuración\n\nEjecuta esta celda primero. Este notebook no necesita las tablas de Tienda Andina.")
    nb.code(CONFIG)
    for i, (t, e, sql, _) in enumerate(DEMOS, 1):
        nb.md(f"## {i}. {t}\n\n{e}")
        nb.code("%sql\n" + sql)
    nb.md("## 🧹 Limpieza")
    nb.code("%sql\nDROP TABLE IF EXISTS sim_pedidos")
    nb.md("## ✅ Siguiente paso\n\nAnota tus aciertos por sección en la **guía del examen** (sección 6) y repasa los "
          "bloques de cualquier sección por debajo del 70 %.")
    ruta = CARPETA / "B20_comprobacion_trampas.ipynb"
    nb.guardar(ruta)
    return ruta


def bloques_por_seccion():
    from construir import cargar
    sec = {s: [] for s in SECCIONES}
    for n in range(1, 20):
        for s in cargar(n).examen:
            sec[s].append(n)
    return sec


def _pesos(destino):
    fig, ax = plt.subplots(figsize=(9, 3.3), dpi=200)
    s = list(SECCIONES)[::-1]
    b = ax.barh([f"{i}. {CORTOS[i]}" for i in s], [DISTRIBUCION[i] for i in s], color=AZUL, height=0.6)
    for r, i in zip(b, s):
        ax.text(r.get_width() + 0.12, r.get_y() + 0.3, f"{DISTRIBUCION[i]} preguntas · {SECCIONES[i][1]} %", va="center",
                fontsize=8, color=TEXTO)
    ax.set_xlim(0, 11)
    ax.xaxis.set_visible(False)
    ax.tick_params(labelsize=8.5, colors=TEXTO, length=0)
    for lado in ("top", "right", "bottom", "left"):
        ax.spines[lado].set_visible(False)
    guardar(fig, destino)


def guia():
    tmp = Path(tempfile.mkdtemp())
    flujo(tmp / "ciclo.png", ["Simulacro cronometrado", "Corregir con solucionario", "Anotar aciertos por sección",
                              "Repasar bloques débiles", "Siguiente simulacro"])
    _pesos(tmp / "pesos.png")
    salto = lambda: CondPageBreak(9 * cm)  # noqa: E731
    sec = bloques_por_seccion()
    el = portada("Bloque 20<br/>Simulacros y<br/>guía del examen", "Todo lo que necesitas para la recta final",
                 "Databricks Certified Data Analyst Associate · Basada en la guía oficial actualizada el 8 de octubre de 2026")
    el += [P("Cómo usar este bloque", "h1"),
           P("Este bloque no trae teoría nueva. Sirve para <b>medir</b> lo aprendido y <b>cerrar huecos</b>. Incluye tres "
             "simulacros de 45 preguntas en inglés con traducción, sus solucionarios, un notebook para comprobar las trampas de "
             "SQL y esta guía. El <b>Simulacro C es el examen final del curso</b>."),
           figura(tmp / "ciclo.png", "Figura 1. Qué hacer con cada simulacro.", 16)]
    el += lista(["Presenta el simulacro completo en <b>90 minutos</b>, sin material y sin pausas.",
                 "Corrige con el solucionario. Lee también las explicaciones de lo que acertaste por descarte.",
                 "Cuenta tus aciertos por sección y anótalos en la tabla de la sección 6 de esta guía.",
                 "Repasa los bloques de toda sección por debajo del 70 % antes del siguiente simulacro."], numerada=True)
    el += [caja("alerta", "No memorices respuestas. Las preguntas reales son distintas: lo que cuenta es saber por qué cada "
                          "opción es correcta o incorrecta."),
           salto(), P("1. El examen en cifras", "h1"),
           P("Datos de la página oficial" + L("Databricks Certified Data Analyst Associate", CERT) + " y de la guía del examen"
             + L("Exam guide, actualizada el 8 de octubre de 2026", GUIA) + ", consultadas en diciembre de 2026:")]
    el += tabla(["Aspecto", "Detalle"], [
        ["Preguntas", "45 puntuadas de opción múltiple. Puede haber hasta 10 más sin puntaje, y no se indica cuáles son"],
        ["Tiempo", "90 minutos: unos 2 minutos por pregunta puntuada"],
        ["Costo", "200 USD por intento, más impuestos locales"],
        ["Idioma", "Solo inglés; el código está en SQL"],
        ["Modalidad", "En línea o en un centro de pruebas, con supervisión"],
        ["Ayudas", "Ninguna"],
        ["Requisitos", "Ninguno obligatorio; se recomiendan 6 meses de experiencia práctica"],
        ["Repetición", "Se puede volver a presentar después de 14 días, pagando de nuevo"],
        ["Validez", "2 años; se renueva presentando la versión vigente"]], anchos=[1.2, 4.8])
    el += [caja("tip", "Antes de inscribirte abre la página oficial: costo, idiomas y objetivos pueden cambiar. Compara los "
                       "objetivos vigentes con la tabla de la sección 2."),
           salto(), P("2. Qué se evalúa", "h1"),
           figura(tmp / "pesos.png", "Figura 2. Preguntas por sección en cada simulacro, según el peso oficial.", 16),
           P("Consultas, análisis y dashboards suman el <b>51 %</b>. Con Genie y la plataforma llegas al <b>74 %</b>. Empieza por "
             "ahí, pero no descuides seguridad y gestión de datos: juntas valen el 16 % y se aprenden rápido.")]
    el += tabla(["Sección del examen", "Peso", "Bloques para repasar"],
                [[f"{s}. {t}", f"{p} %", ", ".join(map(str, sec[s]))] for s, (t, p) in SECCIONES.items()], anchos=[3.6, 0.6, 1.8])
    el += [salto(), P("3. Estrategia de tiempo", "h1")]
    el += lista(["<b>Primera pasada (55 minutos):</b> responde todo lo que sepas. Si una pregunta te toma más de 2 minutos, elige "
                 "tu mejor opción, márcala y sigue.",
                 "<b>Segunda pasada (25 minutos):</b> vuelve a las marcadas.",
                 "<b>Últimos 10 minutos:</b> revisa que no quede ninguna en blanco. Una respuesta al azar puede acertar; una vacía, no.",
                 "Lee primero la <b>última frase</b> de la pregunta: dice qué se pide.",
                 "Si la pregunta dice <i>Choose two</i>, marca exactamente dos. Nuestros simulacros usan una sola respuesta."])
    el += [salto(), P("4. Trampas frecuentes", "h1")]
    el += tabla(["Cuando veas...", "Recuerda..."], [
        ["Vista, vista materializada o streaming table", "Vista: recalcula. Materializada: guarda agregados para BI. Streaming table: "
         "ingiere solo lo nuevo. Dinámica: cambia según el usuario"],
        ["LEFT JOIN con WHERE en la tabla derecha", "Se comporta como INNER JOIN. El filtro va en ON"],
        ["WHERE con un agregado", "No se puede: usa HAVING"],
        ["Comparar con NULL", "NULL <> 'x' no es verdadero. Usa IS NULL o COALESCE"],
        ["Consultas en cola o consulta lenta", "Cola: más clústeres. Lenta: mejor consulta o warehouse más grande"],
        ["Tabla gestionada o externa", "Al borrar una externa, los archivos permanecen"],
        ["VERSION AS OF o RESTORE", "El primero solo lee; el segundo cambia la tabla"],
        ["Permisos compartidos o individuales", "Compartidos: datos de quien publica. Individuales: datos de quien mira"],
        ["Alerta o suscripción", "Alerta: depende de una condición. Suscripción: llega en un horario"],
        ["Acceso a Genie", "El permiso del agente no da acceso a los datos: falta SELECT"],
        ["Benchmark o instrucción en Genie", "El benchmark mide. Instrucciones, ejemplos y SQL enseñan"],
        ["SELECT sin USE", "Faltan USE CATALOG y USE SCHEMA"],
        ["Filtro de fila o máscara", "El filtro quita filas; la máscara oculta valores"]], anchos=[2.2, 3.8])
    el += [caja("examen", "Las palabras NOT, EXCEPT, BEST, FIRST y LEAST EFFORT deciden la respuesta. Varias opciones pueden "
                          "funcionar; se pide la más adecuada."),
           caja("nota", "Databricks renombró <i>Genie spaces</i> como <i>Genie Agents</i>. En el examen pueden aparecer ambos "
                        "nombres. Los simulacros usan <i>Genie space</i>, y los bloques 17 y 18 usan <i>Genie Agent</i>."),
           salto(), P("5. Plan de las últimas dos semanas", "h1")]
    el += tabla(["Día", "Actividad"], [
        ["1", "Simulacro A con cronómetro y corrección"],
        ["2 a 5", "Repaso de las dos secciones más débiles: guía PDF y cuaderno de ejercicios"],
        ["6", "Lectura de las cajas de examen y los resúmenes de las 19 guías"],
        ["7", "Simulacro B con cronómetro y corrección"],
        ["8 a 11", "Repaso de secciones débiles; repite las evaluaciones que no superaste"],
        ["12", "Simulacro C, examen final del curso. Después, el notebook de trampas"],
        ["13", "Repaso ligero de tus errores anotados y del vocabulario"],
        ["14", "Descanso y prueba técnica del equipo, si el examen es en línea"]], anchos=[0.8, 5.2])
    el += [salto(), P("6. Registro de resultados", "h1"),
           P("El solucionario indica la sección de cada pregunta. La nota de aprobación oficial no aparece en la guía; aquí usamos "
             "una meta exigente del 80 %.")]
    meta = {5: 4, 4: 3, 2: 2, 9: 7, 7: 6}
    el += tabla(["Sección", "A", "B", "C", "Meta"], [[f"{s}. {CORTOS[s]} ({n})", "", "", "", str(meta[n])]
                                                  for s, n in DISTRIBUCION.items()] + [["<b>Total (45)</b>", "", "", "", "<b>36</b>"]],
                anchos=[2.6, 0.8, 0.8, 0.8, 0.8])
    el += [caja("tip", "Señal de que estás listo: 36 aciertos o más en los tres simulacros y ninguna sección por debajo del 60 %."),
           salto(), P("7. El día del examen", "h1")]
    el += lista(["Documento de identidad vigente, con el mismo nombre de la inscripción.",
                 "En línea: cámara, micrófono, conexión estable, una sola pantalla y escritorio despejado. Haz antes la prueba del sistema.",
                 "Conéctate con tiempo. No se permiten papeles, teléfonos ni otras personas.",
                 "Si no apruebas, usa el resultado por sección y la tabla de la sección 2 para decidir qué repasar."])
    el += [salto(), P("8. Vocabulario del examen", "h1")]
    el += tabla(["Inglés", "Español", "Pista"], [
        ["least effort / minimal maintenance", "menor esfuerzo / mínimo mantenimiento", "Busca la opción administrada"],
        ["ad hoc questions", "preguntas imprevistas", "Genie"],
        ["append-only", "solo se agregan filas", "Streaming table"],
        ["incrementally", "de forma incremental", "Procesar solo lo nuevo"],
        ["threshold", "umbral", "Alerta"],
        ["on behalf of / viewer", "en nombre de / quien mira", "Tipo de permisos del dashboard"],
        ["upstream / downstream", "origen / consumidores", "Linaje"],
        ["data steward", "responsable del dato", "Certificación y etiquetas"],
        ["least privilege", "mínimo privilegio", "El permiso más pequeño que sirve"],
        ["drop / truncate / restore", "borrar tabla / vaciar / restaurar", "Efecto sobre los datos"],
        ["skew / outlier", "asimetría / valor atípico", "Histograma, caja o dispersión"],
        ["spill", "volcado a disco", "Memoria insuficiente"],
        ["stale", "desactualizado", "Programar actualización"],
        ["trusted asset", "respuesta verificada", "Función o consulta con parámetros"]], anchos=[2.1, 2.1, 1.8])
    el += [salto(), P("9. Bibliografía", "h1")]
    enlace = lambda u, t: f"<link href='{u}' color='#257de0'>{t}</link>"  # noqa: E731
    el += lista([enlace(CERT, "Página oficial de la certificación"), enlace(GUIA, "Guía oficial del examen (PDF)"),
                 enlace("https://docs.databricks.com/aws/en/", "Documentación de Databricks en AWS"),
                 enlace("https://docs.databricks.com/aws/en/sql/", "Databricks SQL"),
                 enlace("https://docs.databricks.com/aws/en/dashboards/", "Dashboards AI/BI"),
                 enlace("https://docs.databricks.com/aws/en/genie/", "Genie")])
    construir(CARPETA / "B20_guia_examen.pdf", el, "Bloque 20 - Guía del examen", "Bloque 20 · Guía del examen")


def probar(ruta):
    """Ejecuta el notebook y compara cada resultado con el esperado."""
    from construir import Ejecutor, _celda
    celdas = {s["fuente"]: s for s in Ejecutor().notebook(ruta)}
    for t, _, sql, esperado in DEMOS:
        real = celdas["%sql\n" + sql]["filas"]
        def igual(x, y):
            return x is y is None or (x is not None and y is not None and (x == _celda(y) or float(x) == float(y)))
        assert len(real) == len(esperado) and all(igual(x, y) for r, e in zip(real, esperado) for x, y in zip(r, e)), (t, real)
    print(f"✅ Notebook de trampas: {len(DEMOS)} resultados comprobados")


README = """# Bloque 20 · Simulacros y examen final

Tres exámenes completos con la distribución de la guía oficial, en inglés con traducción al español.

| Archivo | Qué es |
|---|---|
| 🧭 [Guía del examen](B20_guia_examen.pdf) | Cifras, estrategia de tiempo, trampas, plan de dos semanas, registro de notas y vocabulario. **Empieza aquí.** |
| 📝 [Simulacro A](B20_simulacro_A.pdf) · [solucionario](B20_simulacro_A_solucionario.pdf) | 45 preguntas, 90 minutos |
| 📝 [Simulacro B](B20_simulacro_B.pdf) · [solucionario](B20_simulacro_B_solucionario.pdf) | 45 preguntas, 90 minutos |
| 🎓 [Simulacro C, examen final](B20_simulacro_C.pdf) · [solucionario](B20_simulacro_C_solucionario.pdf) | 45 preguntas, 90 minutos, con más casos y más código |
| 📓 [Comprobación de trampas](B20_comprobacion_trampas.ipynb) | Ejecuta las trampas de SQL. Ábrelo **después** de los simulacros |

Meta sugerida: 36 aciertos o más (80 %) en cada simulacro. Las preguntas son originales y no se repiten.
"""

if __name__ == "__main__":
    CARPETA.mkdir(exist_ok=True)
    reparto = ", ".join(f"{CORTOS[s]} {n}" for s, n in DISTRIBUCION.items())
    for letra, preguntas in SIMULACROS.items():
        comprobar(preguntas)
        construir_evaluacion(
            preguntas, CARPETA / f"B20_simulacro_{letra}", titulo=f"Simulacro {letra}" + (" · Examen final" if letra == "C" else ""),
            subtitulo="Bloque 20 · Databricks Certified Data Analyst Associate", encabezado=f"Bloque 20 · Simulacro {letra}", minutos=90,
            instrucciones_extra=[f"Reparto según los pesos oficiales: {reparto}.",
                                 "Anota tus aciertos por sección en la guía del examen de este bloque."],
            nota_origen="Preguntas originales, escritas a partir de los objetivos de la guía oficial (8 de octubre de 2026). No "
                        "reproducen preguntas reales del examen y no se repiten entre los tres simulacros.")
    guia()
    (CARPETA / "README.md").write_text(README, encoding="utf-8")
    probar(notebook())
    print("✅ Bloque 20 escrito")
