from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(18, "genie_operar", "Genie II: compartir, medir y mejorar",
    "Permisos y distribución, inserción en otras aplicaciones, benchmarks, seguimiento y ciclo de mejora",
    "poner un Genie Agent en manos de los usuarios y mejorar su precisión con evidencia.",
    ["Asignar los **permisos** correctos al agente y a los datos.", "Distribuir Genie por enlace, inserción, aplicaciones externas y **Microsoft Teams**.", "Medir la precisión con **benchmarks**.",
     "Usar la pestaña **Monitor** y los comentarios de los usuarios.", "Aplicar un ciclo de mejora."],
    ["Permisos.", "Distribución.", "Benchmarks.", "Seguimiento y comentarios.", "Ciclo de mejora."],
    {7: "permisos, distribución (enlaces insertados, aplicaciones externas y de canales) y optimización (seguimiento, comentarios, benchmarks y metadatos)"})
b.prep("Creamos `b18_benchmark` (resultados de dos evaluaciones) y `b18_monitor` (preguntas de los usuarios).", sql="""
CREATE OR REPLACE TABLE b18_benchmark AS SELECT * FROM VALUES
  (1, 'ventas por región', 'agregación', 'Good', 'Good'), (2, 'pedidos en Caribe', 'agregación', 'Bad', 'Good'),
  (3, 'ticket promedio', 'métrica', 'Bad', 'Good'), (4, 'top 5 productos', 'ranking', 'Good', 'Good'),
  (5, 'crecimiento anual', 'comparación', 'Bad', 'Bad'), (6, 'margen por categoría', 'métrica', 'Bad', 'Good'),
  (7, 'clientes sin compras', 'join', 'Bad', 'Bad'), (8, 'ventas de diciembre', 'agregación', 'Good', 'Good'),
  (9, 'mejor tienda', 'ranking', 'Good', 'Bad'), (10, 'ventas por segmento', 'agregación', 'Good', 'Good')
  AS t(id, pregunta, tipo, v1, v2);
CREATE OR REPLACE TABLE b18_monitor AS SELECT * FROM VALUES
  (1, 'ana', '2026-06-01', '¿ventas por región?', 'positiva', 'COMPLETED'), (2, 'luis', '2026-06-01', '¿ticket promedio?', 'negativa', 'COMPLETED'),
  (3, 'ana', '2026-06-02', '¿ticket promedio de Cali?', 'negativa', 'COMPLETED'), (4, 'sara', '2026-06-02', '¿salario de Juan?', NULL, 'FAILED'),
  (5, 'sara', '2026-06-03', '¿ventas de junio?', 'positiva', 'COMPLETED'), (6, 'jorge', '2026-06-03', '¿ticket promedio online?', 'negativa', 'COMPLETED'),
  (7, 'luis', '2026-06-04', '¿top productos?', NULL, 'COMPLETED'), (8, 'ana', '2026-06-05', '¿margen de café?', 'positiva', 'COMPLETED')
  AS t(id, usuario, fecha, pregunta, valoracion, estado)""")
b.limpiar("DROP TABLE IF EXISTS b18_benchmark", "DROP TABLE IF EXISTS b18_monitor")

b.sec("Permisos: el agente y los datos son cosas distintas", """
| Permiso sobre el agente | Puede |
|---|---|
| **CAN VIEW** / **CAN RUN** | Preguntar y ver respuestas |
| **CAN EDIT** | Además, cambiar datos, contexto e instrucciones, y ejecutar benchmarks |
| **CAN MANAGE** | Además, ver las preguntas de todos en Monitor, dar permisos y eliminar |

Quien crea el agente recibe **CAN MANAGE**. Para que un usuario obtenga respuestas necesita **dos** cosas{{Set up and manage a Genie Agent|https://docs.databricks.com/aws/en/genie-agents/set-up}}:

1. Permiso sobre el **agente**: CAN VIEW o CAN RUN.
2. Permiso sobre los **datos**: `SELECT` en las tablas (y `USE CATALOG`, `USE SCHEMA`). Si hay funciones, `EXECUTE`.

No necesita permiso sobre el **warehouse**: se usa el que configuró el autor.
""")
b.casos("¿podrá preguntar?",
    ("Marta tiene CAN RUN en el agente, pero no `SELECT` en las tablas.", "no", "Verá el agente, pero las consultas fallarán. Falta el permiso de datos."),
    ("Luis tiene CAN RUN y `SELECT`, pero ningún permiso sobre el SQL warehouse.", "si", "El agente usa el warehouse del autor."),
    ("Dos gerentes hacen la misma pregunta y reciben cifras distintas.", "depende", "Es correcto si hay un filtro de fila por región. Si no lo hay, revisa el SQL de cada respuesta."))

b.sec("Distribuir Genie donde están los usuarios", """
| Canal | Cómo | Autenticación |
|---|---|---|
| **Enlace** | **Share** → **Copy link** | Cuenta de Databricks |
| **Insertado** en un portal | **Share** → **Embed**, un `iframe` | El usuario inicia sesión |
| **Dashboard** | Activar Genie en un dashboard publicado: el usuario pregunta sobre esos datos | Según la publicación |
| **Microsoft Teams** | Aplicación de Databricks Genie; se menciona en un canal o chat | Cuenta de Databricks, con OAuth |
| **Aplicación propia o bot** | **Genie API** (*Conversation API*) | OAuth |

* Para insertar, la administración debe **autorizar el dominio** y el autor necesita CAN MANAGE{{Embed a Genie Agent|https://docs.databricks.com/aws/en/genie-agents/embed}}.
* La aplicación de Teams la instala la administración de Teams{{Use Genie in Microsoft Teams|https://docs.databricks.com/aws/en/integrations/msft-teams}}.
* Con la **API**, tu aplicación crea una conversación, envía la pregunta y consulta el resultado{{Use the Genie API to integrate Genie into your applications|https://docs.databricks.com/aws/en/genie-agents/conversation-api}}.
""")
b.fig(arbol, "¿Qué canal conviene?", [("Colegas que ya usan Databricks", "Enlace compartido"), ("Portal interno de la empresa", "Inserción con iframe"), ("El equipo conversa en Teams", "Aplicación de Teams"), ("Un asistente dentro de tu propio producto", "Genie API"), ("Preguntas sobre un informe existente", "Genie en el dashboard")])
b.casos("¿basta con insertar el iframe?",
    ("Intranet de empleados con cuenta de Databricks.", "si", "Cada empleado inicia sesión y se aplican sus permisos."),
    ("Un bot propio que combina Genie con otros servicios.", "no", "Necesitas controlar la conversación: usa la API."),
    ("El iframe no carga en un dominio nuevo.", "depende", "Primero comprueba que la administración autorizó ese dominio."))

b.sec("Benchmarks: medir antes de compartir", """
Un **benchmark** es una pregunta de prueba con su respuesta correcta, casi siempre una consulta SQL. Genie responde y se comparan los resultados{{Test and monitor a Genie Agent: benchmarks|https://docs.databricks.com/aws/en/genie-agents/monitor#benchmarks}}.

1. En **Benchmarks** agrega preguntas reales, con **distintas formas de decir lo mismo**.
2. Escribe el SQL correcto de cada una.
3. Ejecuta la evaluación: cada pregunta queda como **Good** o **Bad**, o para revisión manual.
4. Corrige el contexto y vuelve a ejecutarla.

* Hasta **500** preguntas por agente. Empieza con 10 a 20 que representen el uso real.
* La interfaz sugiere tener al menos 5 benchmarks y 80 % de aciertos antes de compartir el agente.
* Los benchmarks **no enseñan** a Genie. Si una pregunta falla, agrega contexto; no copies la pregunta como ejemplo solo para que pase.
* Necesitas CAN EDIT para ejecutarlos.
""")
b.sql("""
SELECT ROUND(100 * AVG(IF(v1 = 'Good', 1, 0))) AS precision_v1, ROUND(100 * AVG(IF(v2 = 'Good', 1, 0))) AS precision_v2,
       COUNT_IF(v1 = 'Good' AND v2 = 'Bad') AS empeoraron
FROM b18_benchmark""")
b.md("Subió la precisión, pero **una pregunta empeoró**. Sin benchmarks no lo habrías notado: por eso se ejecutan después de cada cambio.")
b.casos("¿benchmark?",
    ("Cambiaste tres instrucciones y quieres saber si algo se dañó.", "si", "Vuelve a ejecutar los benchmarks y compara."),
    ("Quieres enseñarle a Genie la definición de cliente activo.", "no", "Usa una expresión SQL. Un benchmark solo mide."),
    ("Escribiste 10 preguntas copiadas de los nombres de las columnas.", "depende", "Miden algo, pero no el lenguaje real. Toma preguntas de la pestaña Monitor."))

b.sec("Seguimiento y comentarios de los usuarios", """
La pestaña **Monitor** muestra las preguntas, respuestas, SQL y valoraciones de todos los usuarios. Requiere CAN MANAGE{{Monitor a Genie Agent|https://docs.databricks.com/aws/en/genie-agents/monitor}}.

El usuario puede responder a **Is this correct?**:

| Opción | Qué ocurre |
|---|---|
| **Yes** | Señal positiva |
| **Fix it** | Genie intenta corregir con la indicación del usuario |
| **Request review** | Pide que un editor revise la respuesta |

> Una valoración **no cambia** por sí sola el comportamiento de Genie. Alguien debe revisarla y mejorar el contexto.
""")
b.sql("""
SELECT CASE WHEN pregunta LIKE '%ticket%' THEN 'ticket promedio' ELSE 'otras' END AS tema,
       COUNT(*) AS preguntas, COUNT_IF(valoracion = 'negativa') AS negativas
FROM b18_monitor GROUP BY ALL ORDER BY negativas DESC""")
b.md("Todas las valoraciones negativas son del mismo tema. La acción es clara: definir la medida `ticket promedio`.")

b.sec("El ciclo de mejora", """
1. **Mide** con benchmarks.
2. **Observa** Monitor: preguntas frecuentes, negativas y fallidas.
3. **Diagnostica** con la tabla de abajo.
4. **Corrige** una cosa a la vez.
5. **Vuelve a medir**.

| Síntoma | Corrección |
|---|---|
| Usa la columna equivocada | Comentario, sinónimo u ocultar la columna que confunde |
| Calcula mal una métrica | Expresión SQL o metric view |
| Une mal las tablas | Join definido, llaves en Unity Catalog o una vista |
| No reconoce un valor ("medellin") | Prompt matching |
| Asume un periodo | Instrucción de texto que pide aclaración |
| Falla en una pregunta compleja | Consulta de ejemplo o trusted asset |
| No encuentra el dato | Falta la tabla o el usuario no tiene permiso |

**Mantenimiento:** cuando cambien las tablas o las definiciones, actualiza el contexto. Elimina instrucciones que ya no aporten: las contradictorias bajan la precisión.
""")
b.fig(flujo, "Ciclo de mejora de un Genie Agent.", ["Medir", "Observar", "Diagnosticar", "Corregir", "Medir otra vez"], detalle=["benchmarks", "Monitor", "leer el SQL", "metadatos y ejemplos", "sin retrocesos"])
b.casos("¿agrego una instrucción de texto?",
    ("Genie confunde `fecha_registro` con `fecha_pedido`.", "no", "Comenta bien las dos columnas y agrega sinónimos. Es más preciso y sirve a otros agentes."),
    ("Ya hay 40 reglas de texto y la precisión baja.", "no", "Reduce y convierte en SQL las que puedas. El exceso crea contradicciones."),
    ("Los usuarios piden que las cifras se muestren en millones.", "si", "Es una regla general de presentación."))

b.consejos(["Comparte con un grupo piloto antes de abrirlo a todos.", "Ejecuta benchmarks después de cada cambio.", "Revisa Monitor cada semana al principio.", "Da permisos a grupos, tanto en el agente como en los datos."],
    ["Dar CAN RUN y olvidar `SELECT`.", "Creer que los comentarios de los usuarios entrenan a Genie.", "Cambiar diez cosas a la vez.", "Compartir sin haber medido."],
    ["*Users see the space but get no results* → falta **SELECT** en las tablas.", "*Evaluate accuracy* → **benchmarks**.", "*See what users ask* → **Monitor**.", "*Integrate in a custom application* → **Genie API**.", "La mejora más duradera son los **metadatos de Unity Catalog**."])

b.resuelto("🟢", "Precisión por tipo", "Precisión de la versión 2 por tipo de pregunta.", "Muestra dónde trabajar: los joins y las comparaciones siguen fallando.", "SELECT tipo, COUNT(*) AS preguntas, ROUND(100 * AVG(IF(v2 = 'Good', 1, 0))) AS precision\nFROM b18_benchmark GROUP BY tipo ORDER BY precision, tipo")
b.resuelto("🟡", "Qué cambió", "Lista las preguntas que cambiaron de resultado entre versiones.", "Se comparan las dos columnas. `mejoró` y `empeoró` exigen acciones distintas.", "SELECT id, pregunta, CASE WHEN v2 = 'Good' THEN 'mejoró' ELSE 'empeoró' END AS cambio\nFROM b18_benchmark WHERE v1 <> v2 ORDER BY id")
b.resuelto("🔴", "Comparar resultados, no texto", "Dos consultas distintas pueden ser correctas. Comprueba si estas dos devuelven lo mismo: una con `GROUP BY` y otra con `DISTINCT` y ventana.",
    "Así razona un benchmark: compara resultados, no el texto del SQL. `EXCEPT` en los dos sentidos debe dar cero filas.",
    """
WITH a AS (SELECT region, SUM(importe) AS v FROM ventas GROUP BY region),
b AS (SELECT DISTINCT region, SUM(importe) OVER (PARTITION BY region) AS v FROM ventas)
SELECT (SELECT COUNT(*) FROM (SELECT * FROM a EXCEPT SELECT * FROM b)) +
       (SELECT COUNT(*) FROM (SELECT * FROM b EXCEPT SELECT * FROM a)) AS diferencias""")
b.resuelto("🟣", "Prioridad de mejora", "Ordena los temas de `b18_monitor` por porcentaje de valoraciones negativas sobre las valoradas.", "Se excluyen las preguntas sin valorar para no diluir el porcentaje.",
    """
SELECT CASE WHEN pregunta LIKE '%ticket%' THEN 'ticket promedio' WHEN pregunta LIKE '%margen%' THEN 'margen'
            WHEN pregunta LIKE '%ventas%' THEN 'ventas' ELSE 'otros' END AS tema,
       COUNT(valoracion) AS valoradas, ROUND(100 * COUNT_IF(valoracion = 'negativa') / NULLIF(COUNT(valoracion), 0)) AS pct_negativas
FROM b18_monitor GROUP BY ALL ORDER BY pct_negativas DESC NULLS LAST, tema""")

b.ejercicio("m1", "Uso por persona", "Con `b18_monitor`, preguntas por usuario y cuántas fueron valoradas negativamente. Columnas: `usuario`, `preguntas`, `negativas`.", ["`COUNT_IF(valoracion = 'negativa')`."],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT usuario, COUNT(*) AS preguntas, COUNT_IF(valoracion = 'negativa') AS negativas FROM b18_monitor GROUP BY usuario")
b.ejercicio("m2", "¿Qué permiso falta?", """Escribe `agente`, `datos`, `funcion` o `ninguno`. Columnas: `caso`, `falta`.

1. Tiene `SELECT` en las tablas, pero no puede abrir el agente.
2. Abre el agente, pero las consultas fallan por permisos de tabla.
3. Tiene CAN RUN y `SELECT`; no tiene permiso sobre el warehouse.
4. Falla solo cuando Genie usa una función de Unity Catalog.""", ["El warehouse lo aporta el autor."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT * FROM VALUES (1, 'agente'), (2, 'datos'), (3, 'ninguno'), (4, 'funcion') AS t(caso, falta)")
b.ejercicio("m3", "¿Listo para compartir?", "Aplica la regla: `si` cuando hay al menos 5 benchmarks y 80 % de aciertos. Evalúa `v1` y `v2`. Columnas: `version` (`v1`, `v2`), `precision`, `listo`.", ["Una consulta por versión con `UNION ALL`."],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nWITH p AS (SELECT 'v1' AS version, COUNT(*) AS n, 100 * AVG(IF(v1 = 'Good', 1, 0)) AS precision FROM b18_benchmark\n           UNION ALL SELECT 'v2', COUNT(*), 100 * AVG(IF(v2 = 'Good', 1, 0)) FROM b18_benchmark)\nSELECT version, precision, IF(n >= 5 AND precision >= 80, 'si', 'no') AS listo FROM p")
b.ejercicio("d1", "El SQL correcto de un benchmark", "Escribe la respuesta correcta de la pregunta 7, «clientes sin compras»: cuántos clientes registrados no aparecen en `ventas`. Columna: `clientes`.", ["`LEFT ANTI JOIN`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT COUNT(*) AS clientes FROM clientes c LEFT ANTI JOIN ventas v ON c.id_cliente = v.id_cliente")
b.ejercicio("d2", "Matriz de cambios", "Cuenta las preguntas por combinación de resultado en `v1` y `v2`. Columnas: `v1`, `v2`, `preguntas`.", ["`GROUP BY v1, v2`."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nSELECT v1, v2, COUNT(*) AS preguntas FROM b18_benchmark GROUP BY v1, v2")
b.ejercicio("s1", "Encuentra el error de Genie", """A «¿cuál es el ticket promedio por región en 2026?» Genie respondió con `AVG(importe)`. Entrega la cifra de Genie, la correcta y la diferencia en porcentaje (`100 * (genie / correcta - 1)`, un decimal). Redondea las cifras a pesos. Columnas: `region`, `genie`, `correcta`, `diferencia_pct`.""", ["Correcta = importe total entre pedidos distintos."],
"CREATE OR REPLACE TEMP VIEW r_s1 AS\nSELECT region, ROUND(AVG(importe)) AS genie, ROUND(SUM(importe) / COUNT(DISTINCT id_pedido)) AS correcta,\n       ROUND(100 * (AVG(importe) / (SUM(importe) / COUNT(DISTINCT id_pedido)) - 1), 1) AS diferencia_pct\nFROM ventas WHERE fecha >= '2026-01-01' GROUP BY region")
b.ejercicio("s2", "Plan de mejora", """Con las preguntas que fallan en `v2`, asigna la corrección según `tipo`: `join` → `definir join`; `comparación` → `consulta de ejemplo`; `ranking` → `expresion SQL`. Prioriza primero las que empeoraron. Columnas: `prioridad` (1 o 2), `pregunta`, `correccion`.""", ["Prioridad 1 si `v1 = 'Good'`."],
"CREATE OR REPLACE TEMP VIEW r_s2 AS\nSELECT IF(v1 = 'Good', 1, 2) AS prioridad, pregunta,\n       CASE tipo WHEN 'join' THEN 'definir join' WHEN 'comparación' THEN 'consulta de ejemplo' ELSE 'expresion SQL' END AS correccion\nFROM b18_benchmark WHERE v2 = 'Bad'")

q = b.q
q("Permisos", "Un usuario puede abrir el Genie space, pero sus preguntas fallan por permisos. ¿Qué falta?", ("SELECT en las tablas del agente", "El acceso a los datos es independiente."), ("CAN MANAGE en el agente", "No da acceso a los datos."), ("CAN USE en el warehouse", "Se usa el del autor."), ("Una cuenta de administrador", "Es excesivo."))
q("Permisos", "¿Qué permiso mínimo sobre el agente necesita alguien que solo pregunta?", ("CAN VIEW o CAN RUN", "Permiten preguntar."), ("CAN EDIT", "Permite modificar el contexto."), ("CAN MANAGE", "Permite administrar."), ("MODIFY", "Es de tablas."))
q("Permisos", "Un analista debe mejorar instrucciones y ejecutar benchmarks, sin administrar permisos. ¿Qué le das?", ("CAN EDIT", "Permite editar el agente."), ("CAN RUN", "Solo permite preguntar."), ("CAN MANAGE", "También administra permisos."), ("SELECT", "Es de tablas."))
q("Permisos", "Dos gerentes hacen la misma pregunta y obtienen cifras distintas. Hay un filtro de fila por región. ¿Qué ocurre?", ("Es lo esperado: cada uno ve sus filas", "Genie respeta Unity Catalog."), ("Genie está inventando una de las cifras", "Aplica permisos distintos."), ("Falta un benchmark", "No es la causa."), ("La caché está dañada", "No es la causa."))
q("Permisos", "¿Quién paga con sus credenciales de cómputo cuando un usuario pregunta?", ("Se usa el warehouse configurado por el autor", "El usuario no necesita permiso sobre él."), ("El usuario debe elegir su warehouse", "No lo elige."), ("No se usa cómputo", "Siempre se usa."), ("El administrador de la cuenta", "No es así."))
q("Distribuir", "Tu empresa quiere un asistente propio que use Genie dentro de su aplicación. ¿Qué usas?", ("Genie API", "Permite crear conversaciones por código."), ("Copy link", "Abre Databricks."), ("Una suscripción por correo", "Envía dashboards."), ("COPY INTO", "Carga archivos."))
q("Distribuir", "¿Cómo ofreces Genie en un portal interno donde todos tienen cuenta de Databricks?", ("Insertándolo con un iframe", "Los usuarios inician sesión."), ("Exportándolo a PDF", "No es interactivo."), ("Copiando las tablas al portal", "Duplica datos."), ("Creando una alerta", "No es conversación."))
q("Distribuir", "¿Qué se necesita antes de insertar un agente en un portal?", ("Que la administración autorice el dominio", "Es un control de seguridad."), ("Que todas las tablas sean externas", "No es un requisito."), ("Que el portal sea público", "No es un requisito."), ("Que haya 500 benchmarks", "Es el máximo, no un requisito."))
q("Distribuir", "Los vendedores conversan en Microsoft Teams. ¿Cómo les llevas Genie?", ("Con la aplicación de Genie para Teams", "Se menciona en chats y canales."), ("Con un volumen compartido por equipo", "Guarda archivos."), ("Con Delta Sharing", "Comparte tablas."), ("Con un CSV diario", "No responde preguntas."))
q("Benchmarks", "¿Para qué sirven los benchmarks de un Genie Agent?", ("Medir la precisión con preguntas y respuestas de referencia", "Comparan resultados."), ("Enseñar a Genie las respuestas correctas de cada pregunta", "No lo entrenan."), ("Limitar las preguntas permitidas", "No limitan."), ("Medir el costo del warehouse", "No es su función."))
q("Benchmarks", "Una pregunta del benchmark falla. ¿Cuál es la mejor acción?", ("Leer el SQL y corregir el contexto que falta", "Ataca la causa."), ("Eliminar esa pregunta del benchmark para siempre", "Oculta el problema."), ("Cambiar la respuesta esperada", "Falsea la medición."), ("Aumentar el tamaño del warehouse", "No mejora la precisión."))
q("Benchmarks", "¿Qué preguntas conviene incluir en un benchmark?", ("Preguntas reales con distintas redacciones", "Representan el uso."), ("Solo las que ya responde bien", "No revelan errores."), ("Solo consultas SQL, sin ninguna pregunta", "Se prueba el lenguaje natural."), ("Nombres de columnas", "No son preguntas."))
q("Benchmarks", "La precisión subió de 50 % a 70 %, pero una pregunta que funcionaba ahora falla. ¿Qué haces?", ("Revisar ese retroceso antes de publicar", "El cambio dañó algo."), ("Ignorarla porque el promedio subió", "Los usuarios lo notarán."), ("Borrar todos los benchmarks", "Pierdes la medición."), ("Volver a crear el agente", "Es excesivo."))
q("Benchmarks", "¿Cuándo vuelves a ejecutar los benchmarks?", ("Después de cada cambio de contexto o de datos", "Detecta retrocesos."), ("Solo al crear el agente", "Los cambios afectan la precisión."), ("Una vez al año", "Es muy poco."), ("Nunca, si los comentarios son positivos", "Hace falta medir."))
q("Seguimiento", "¿Dónde ves las preguntas que hacen los usuarios y sus valoraciones?", ("En la pestaña Monitor", "Requiere CAN MANAGE."), ("En la pestaña History de la tabla", "Muestra versiones."), ("En Marketplace", "Ofrece datos."), ("En la configuración de Teams", "No lo muestra."))
q("Seguimiento", "Un usuario marca una respuesta como incorrecta. ¿Qué cambia automáticamente en Genie?", ("Nada: alguien debe mejorar el contexto", "La valoración es una señal."), ("Se corrige la tabla", "No modifica datos."), ("Se agrega una consulta de ejemplo", "Lo haces tú."), ("Se bloquea la pregunta", "No se bloquea."))
q("Seguimiento", "¿Qué opción usa un usuario para pedir que un editor revise la respuesta?", ("Request review", "La marca para revisión."), ("Run now", "Es de programaciones."), ("Diagnose error", "Es de Genie Code."), ("Test condition", "Es de alertas."))
q("Seguimiento", "La mayoría de las valoraciones negativas son sobre «ticket promedio». ¿Qué haces?", ("Definir la medida con una expresión SQL", "Fija la fórmula."), ("Quitar la pestaña Monitor", "Oculta el problema."), ("Pedir a los usuarios que no pregunten eso", "No resuelve."), ("Agregar 20 tablas", "Aumenta la confusión."))
q("Mejora", "Genie elige una columna equivocada entre dos parecidas. ¿Qué mejora primero?", ("Los comentarios y sinónimos de las columnas", "Aclara el significado."), ("El color de los gráficos", "No influye."), ("El auto stop del warehouse", "No influye."), ("El número de suscriptores", "No influye."))
q("Mejora", "Un agente tiene 60 instrucciones de texto, algunas contradictorias. ¿Qué haces?", ("Reducirlas y pasar las fórmulas a SQL", "Mejora la consistencia."), ("Agregar 40 más", "Empeora."), ("Repetirlas en mayúsculas", "No ayuda."), ("Copiarlas en cada tabla", "Las duplica."))
q("Mejora", "¿Qué mejora beneficia también a otros agentes y a Genie Code?", ("Comentar tablas y columnas en Unity Catalog", "Son metadatos compartidos."), ("Una instrucción de texto del agente", "Solo sirve a ese agente."), ("Una pregunta común", "Solo sirve a ese agente."), ("Un benchmark", "Solo mide ese agente."))
q("Mejora", "¿Cuál es el orden correcto del ciclo de mejora?", ("Medir, diagnosticar, corregir y volver a medir", "Cada cambio se comprueba."), ("Corregir todo a la vez, compartir y olvidar", "No se comprueba."), ("Compartir, borrar y crear de nuevo", "Pierde lo aprendido."), ("Medir una vez y no cambiar nada", "No mejora."))
q("Mejora", "Genie une mal ventas y clientes. ¿Qué corrección es la más directa?", ("Definir el join en el contexto", "Indica las columnas correctas."), ("Aumentar el límite de filas", "No corrige el join."), ("Dar CAN MANAGE a todos", "No corrige el join."), ("Usar un tema oscuro", "No influye."))
q("Mejora", "¿Qué haces si cambia la definición oficial de «cliente activo»?", ("Actualizar la expresión, los ejemplos y los benchmarks", "Mantiene coherencia."), ("Esperar a que Genie lo descubra", "No lo hará."), ("Avisar por correo a los usuarios y nada más", "El agente seguirá igual."), ("Crear un segundo agente idéntico", "Habrá dos definiciones."))
q("Distribuir", "¿Qué es más prudente antes de abrir el agente a toda la empresa?", ("Un piloto con pocos usuarios", "Aporta preguntas reales y errores."), ("Darles CAN MANAGE a todos", "Es riesgoso."), ("Eliminar las instrucciones", "Baja la precisión."), ("Desactivar los comentarios", "Pierdes información."))
b.glosario(("Prueba de referencia", "Benchmark", "Pregunta con respuesta correcta para medir"), ("Seguimiento", "Monitoring", "Revisión del uso real"), ("Comentarios de usuarios", "User feedback", "Valoraciones de las respuestas"), ("Retroceso", "Regression", "Algo que funcionaba y dejó de hacerlo"),
    ("Insertar", "Embed", "Mostrar el agente en otra aplicación"), ("Interfaz de programación", "API", "Forma de usar Genie desde código"))
b.resumen("Permiso sobre el agente y SELECT sobre los datos: hacen falta los dos.", "Canales: enlace, iframe, dashboard, Teams y Genie API.", "Los benchmarks miden; no enseñan.", "Las valoraciones no cambian a Genie por sí solas.",
    "Corrige con metadatos, expresiones, joins y ejemplos, y vuelve a medir.")
