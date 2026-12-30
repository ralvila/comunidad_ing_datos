from bloque import DBX, Bloque
from figuras import arbol, columnas, flujo

b = Bloque(16, "compartir_alertas", "Compartir, programar y crear alertas",
    "Publicación con credenciales, permisos, usuarios externos, insertar dashboards, suscripciones y alertas SQL",
    "entregar un dashboard a las personas correctas, con los datos correctos, y avisar cuando algo cambia.",
    ["Publicar un dashboard eligiendo entre **permisos compartidos** e **individuales**.", "Compartir dentro de la cuenta, con usuarios externos y en otras aplicaciones.",
     "**Programar** la actualización y las suscripciones.", "Crear una **alerta** con condición, frecuencia y destinos."],
    ["Publicar y compartir.", "Credenciales de los datos.", "Insertar en otras aplicaciones.", "Programar.", "Alertas."],
    {6: "permisos y compartición con usuarios externos, inserción, actualización programada y alertas"})

b.sec("Publicar y compartir", """
**Publicar** crea la versión que ven los usuarios. **Compartir** decide quiénes{{Share a dashboard|https://docs.databricks.com/aws/en/dashboards/share/}}.

| Permiso | Puede |
|---|---|
| **CAN VIEW** / **CAN RUN** | Ver la versión publicada, usar filtros y actualizar |
| **CAN EDIT** | Además, editar el borrador |
| **CAN MANAGE** | Además, cambiar permisos y eliminar |

**A quién:** personas, grupos o **Anyone in my account can view**. Los usuarios de la cuenta que no tienen acceso al workspace pueden **ver** el dashboard publicado, pero no editarlo.

Con **Copy link** envías el enlace. También se puede descargar en PDF.
""")

b.sec("¿Con qué permisos se leen los datos?", """
Al publicar eliges una de dos opciones. Es la pregunta más repetida de esta sección:

| | **Share data permissions** (por defecto) | **Individual data permissions** |
|---|---|---|
| Las consultas se ejecutan con | Las credenciales de quien publica (o un *service principal*) | Las credenciales de cada usuario |
| El usuario necesita `SELECT` en las tablas | **No** | **Sí**, y acceso al warehouse |
| Filtros de fila y máscaras | Se aplican los de quien publica: **todos ven lo mismo** | Se aplican los de cada usuario |
| Caché | Compartida por todos | Por usuario |
| Úsalo para | Indicadores para muchas personas | Datos sensibles o distintos por persona |

> Con permisos compartidos, quien ve el dashboard puede ver **todo lo que ese dashboard muestra**, aunque no tenga acceso a las tablas. Revisa que no incluya datos sensibles.
""")
b.fig(columnas, "Dos formas de publicar.", [("Permisos compartidos", ["Consulta con tus credenciales", "El usuario no necesita SELECT", "Todos ven los mismos datos", "Caché compartida"]),
    ("Permisos individuales", ["Consulta con las del usuario", "El usuario necesita SELECT", "Respeta su filtro de fila", "Caché por usuario"])], alto=2.6)
b.casos("¿publico con permisos compartidos?",
    ("500 vendedores deben ver el total de ventas de la empresa y no tienen acceso a las tablas.", "si", "No tienes que dar `SELECT` a 500 personas y la caché sirve a todas."),
    ("Cada gerente debe ver solo su región con un filtro de fila de Unity Catalog.", "no", "Verían lo que ve quien publicó. Usa permisos individuales."),
    ("El publicador dejará la empresa el mes entrante.", "depende", "Las consultas dependen de sus credenciales. Publica con un *service principal* o cambia de publicador antes de que salga."))

b.sec("Usuarios externos e inserción en otras aplicaciones", """
| Caso | Qué usar | Quién inicia sesión |
|---|---|---|
| Un portal interno | **Basic embedding**: `iframe` con el dashboard publicado | Cada usuario, con su cuenta de Databricks |
| Una aplicación para clientes sin cuenta de Databricks | **Embedding for external users** | La aplicación, con un *service principal* y un token OAuth |
| Un socio al que le das cuenta | Agregarlo a la cuenta y compartirle el dashboard | El socio |

* La administración debe **autorizar los dominios** donde se puede insertar{{Embed a dashboard|https://docs.databricks.com/aws/en/dashboards/share/embedding/}}.
* En la inserción para usuarios externos, la aplicación identifica al usuario y le pasa un valor (por ejemplo, el id del cliente) para filtrar sus datos. El token dura una hora. *Ask Genie* no está disponible ahí.
""")
b.casos("¿basta el iframe básico?",
    ("Un portal de empleados que ya usan Databricks con inicio de sesión único.", "si", "Cada empleado entra con su cuenta y se aplican los permisos."),
    ("La página web de tus clientes, que no tienen cuenta de Databricks.", "no", "Usa la inserción para usuarios externos, con *service principal*."),
    ("El `iframe` aparece vacío en el portal nuevo.", "depende", "Lo primero es revisar que la administración haya autorizado ese dominio."))

b.sec("Programar la actualización y las suscripciones", """
En el dashboard publicado: **Schedule** → **Add schedule**{{Manage scheduled dashboard updates and subscriptions|https://docs.databricks.com/aws/en/dashboards/share/schedule-subscribe}}.

* Eliges frecuencia, hora y **zona horaria**, o una expresión cron.
* La ejecución actualiza la **caché**: al abrir por la mañana, el dashboard responde rápido.
* Los **suscriptores** reciben un correo con una imagen en PDF. También puedes enviar a destinos como Slack o Microsoft Teams, que configura la administración.
* Hasta 100 suscriptores por programación. Un destino cuenta como uno.
* Los filtros del correo son los valores por defecto. **No** son un control de acceso.

Las frecuencias se escriben con Quartz cron: segundos, minutos, horas, día del mes, mes y día de la semana. `0 0 7 ? * MON-FRI` es de lunes a viernes a las 7:00.
""")
b.casos("¿programo una suscripción?",
    ("Gerencia quiere el resumen por correo cada lunes a las 7:00.", "si", "Es el caso de uso exacto."),
    ("Quieres un aviso solo si las ventas bajan de 5 millones.", "no", "Eso es una **alerta**: depende de una condición, no de la hora."),
    ("El dashboard se actualiza cada 5 minutos y los datos cambian una vez al día.", "no", "Pagas cómputo sin ganar nada. Programa la actualización después de la carga."))

b.sec("Alertas de Databricks SQL", """
Una **alerta** ejecuta una consulta de forma periódica, evalúa una **condición** y notifica{{Databricks SQL alerts|https://docs.databricks.com/aws/en/sql/user/alerts/}}.

1. **Alerts** → **Create Alert**.
2. Escribe la **consulta**. Lo mejor es que devuelva una sola fila con el valor.
3. **Condición**: columna, agregación si hay varias filas (primer valor, suma, promedio...), operador y **umbral**.
4. **Test condition**: comprueba qué pasaría ahora.
5. **Programación**: cada cuánto se evalúa.
6. **Destinatarios**: usuarios o destinos (correo, Slack, Teams, PagerDuty, webhook).
7. **Avanzado**: avisar también al volver a la normalidad (*Notify on OK*), con qué frecuencia repetir, qué hacer si no hay filas y una plantilla con `{{ALERT_NAME}}` o `{{ALERT_STATUS}}`.

| Estado | Significado |
|---|---|
| **OK** | La condición no se cumple |
| **TRIGGERED** | La condición se cumple |
| **ERROR** | La consulta falló |

### Una alerta que no moleste

* Alerta sobre un **promedio** o una ventana de tiempo, no sobre un valor aislado. Un sensor que marca 90° un segundo no es un problema; un promedio de 15 minutos por encima de 80°, sí.
* Decide el caso de **cero filas**: a veces significa "todo bien" y a veces "la carga falló".
* Escribe en el mensaje qué pasó y qué hacer.
""")
b.sql("""
-- Consulta para una alerta: importe del último día con ventas frente al promedio de los 30 días anteriores
WITH d AS (SELECT fecha, SUM(importe) AS importe FROM workspace.curso_analista.ventas GROUP BY fecha),
u AS (SELECT MAX(fecha) AS hoy FROM d)
SELECT u.hoy, MAX(IF(d.fecha = u.hoy, d.importe, NULL)) AS importe_dia,
       ROUND(AVG(IF(d.fecha < u.hoy, d.importe, NULL))) AS promedio_30,
       ROUND(100 * MAX(IF(d.fecha = u.hoy, d.importe, NULL)) / AVG(IF(d.fecha < u.hoy, d.importe, NULL)), 1) AS pct
FROM d CROSS JOIN u WHERE d.fecha >= u.hoy - INTERVAL 30 DAYS GROUP BY u.hoy""")
b.md("""
Condición: `pct` **<** `50`. Se activa si el día vendió menos de la mitad de lo habitual.

### Laboratorio en la interfaz

1. Crea la alerta `Ventas bajas` con la consulta anterior y la condición `pct < 50`.
2. Pulsa **Test condition**.
3. Prográmala cada día a las 8:00 y agrégate como destinatario.
4. Cambia el umbral para que se active, pulsa **Run now** y revisa el correo.
5. Pausa la programación para no gastar tu cuota de Free Edition.
""")
b.fig(flujo, "Cómo decide una alerta.", ["Programación", "Consulta", "Condición", "Estado", "Notificación"], detalle=["cada hora", "SQL warehouse", "valor y umbral", "OK o TRIGGERED", "correo, Slack, Teams"])
b.casos("¿una alerta?",
    ("Avisar si una tabla lleva más de 24 horas sin datos nuevos.", "si", "Consulta las horas desde el último registro y usa el umbral 24."),
    ("Enviar todos los viernes el informe de ventas.", "no", "Es una suscripción al dashboard."),
    ("Avisar en el mismo segundo en que falla un pago.", "no", "Una alerta se evalúa por intervalos. Para reaccionar al instante, usa la aplicación de origen."))

b.consejos(["Publica con un *service principal* los dashboards importantes.", "Comparte con grupos, no con personas sueltas.", "Programa la actualización justo después de la carga de datos.", "Prueba la alerta antes de activarla."],
    ["Publicar datos sensibles con permisos compartidos.", "Usar los filtros del dashboard como seguridad.", "Alertar por cada valor extremo.", "Crear una alerta sin destinatarios."],
    ["*Viewers don't have access to the underlying tables* → **share data permissions**.", "*Each viewer sees only their data* → **individual data permissions**.", "*Users without Databricks accounts* → **embedding for external users**.", "*Notify when a threshold is crossed* → **alert**. *Email every Monday* → **subscription**.", "Para evitar falsas alarmas, evalúa un **promedio** en una ventana de tiempo."])

b.prep("Creamos `b16_sensor`, lecturas por minuto de una tostadora de café con un pico aislado y un problema sostenido.", sql="""
CREATE OR REPLACE TABLE b16_sensor AS
SELECT timestampadd(MINUTE, CAST(id AS INT), TIMESTAMP '2026-06-01 08:00:00') AS momento,
       CASE WHEN id = 20 THEN 95 WHEN id BETWEEN 60 AND 90 THEN 84 + id % 3 ELSE 70 + id % 5 END AS grados
FROM range(120)""")
b.limpiar("DROP TABLE IF EXISTS b16_sensor")
b.resuelto("🟢", "¿Cuántas horas de atraso?", "Escribe la consulta de una alerta que mida los días desde la última venta, tomando el 2026-07-02 como hoy.", "En producción usarías `current_date()`. La condición sería, por ejemplo, `dias > 1`.", "SELECT datediff(DATE '2026-07-02', MAX(fecha)) AS dias FROM ventas")
b.resuelto("🟡", "Alerta ruidosa", "Cuenta cuántas veces se activaría una alerta sobre el valor instantáneo `grados > 80`.", "Incluye el pico aislado del minuto 20, que no es un problema real.", "SELECT COUNT_IF(grados > 80) AS minutos_sobre_80, MIN(CASE WHEN grados > 80 THEN momento END) AS primera\nFROM b16_sensor")
b.resuelto("🔴", "Alerta estable", "Usa el promedio de 15 minutos y encuentra cuándo se activaría por primera vez.", "La ventana promedia la fila actual y las 14 anteriores. El pico aislado ya no la activa.",
    """
WITH m AS (SELECT momento, AVG(grados) OVER (ORDER BY momento ROWS BETWEEN 14 PRECEDING AND CURRENT ROW) AS promedio_15 FROM b16_sensor)
SELECT MIN(momento) AS primera_alerta, ROUND(MAX(promedio_15), 1) AS promedio_maximo FROM m WHERE promedio_15 > 80""")
b.resuelto("🟣", "Alerta por tienda en una sola fila", "Devuelve una fila con el número de tiendas cuyo importe de junio de 2026 cayó más de 30 % frente a mayo y sus nombres.", "La alerta evalúa `tiendas > 0`. La lista de nombres sirve para el mensaje.",
    """
WITH t AS (SELECT tienda, SUM(importe) FILTER (WHERE MONTH(fecha) = 5) AS mayo, SUM(importe) FILTER (WHERE MONTH(fecha) = 6) AS junio
           FROM ventas WHERE fecha >= '2026-05-01' GROUP BY tienda)
SELECT COUNT(*) AS tiendas, array_join(sort_array(collect_list(tienda)), ', ') AS nombres FROM t WHERE COALESCE(junio, 0) < 0.7 * mayo""")

b.ejercicio("m1", "¿Compartidos o individuales?", """Escribe `compartidos` o `individuales`. Columnas: `caso`, `permisos`.

1. 300 personas sin acceso a las tablas ven las mismas cifras.
2. Cada vendedor ve solo sus clientes por un filtro de fila.
3. Un indicador público de la empresa en una pantalla de oficina.
4. Recursos Humanos ve salarios según el rol de cada persona.""", ["¿Todos deben ver lo mismo?"],
"CREATE OR REPLACE TEMP VIEW r_m1 AS\nSELECT * FROM VALUES (1, 'compartidos'), (2, 'individuales'), (3, 'compartidos'), (4, 'individuales') AS t(caso, permisos)")
b.ejercicio("m2", "Valor para una alerta", "Porcentaje de pedidos cancelados en junio de 2026, con un decimal. Una fila. Columna: `pct`.", ["`COUNT_IF(...) / COUNT(*)`."],
"CREATE OR REPLACE TEMP VIEW r_m2 AS\nSELECT ROUND(100 * COUNT_IF(estado = 'cancelado') / COUNT(*), 1) AS pct FROM pedidos WHERE fecha_pedido >= '2026-06-01' AND fecha_pedido < '2026-07-01'")
b.ejercicio("m3", "¿Alerta o suscripción?", """Escribe `alerta` o `suscripcion`. Columnas: `caso`, `opcion`.

1. Informe cada lunes.
2. Aviso si hay correos duplicados en clientes.
3. Aviso si la carga lleva 24 horas de atraso.
4. PDF de cierre el primer día del mes.""", ["¿Depende de una condición o del calendario?"],
"CREATE OR REPLACE TEMP VIEW r_m3 AS\nSELECT * FROM VALUES (1, 'suscripcion'), (2, 'alerta'), (3, 'alerta'), (4, 'suscripcion') AS t(caso, opcion)")
b.ejercicio("d1", "Promedio en ventana", "Con `b16_sensor`, ¿cuántos minutos tienen un promedio de los últimos 10 minutos (incluido el actual) mayor que 80? Columna: `minutos`.", ["`ROWS BETWEEN 9 PRECEDING AND CURRENT ROW`."],
"CREATE OR REPLACE TEMP VIEW r_d1 AS\nSELECT COUNT(*) AS minutos FROM (SELECT AVG(grados) OVER (ORDER BY momento ROWS BETWEEN 9 PRECEDING AND CURRENT ROW) AS p FROM b16_sensor)\nWHERE p > 80")
b.ejercicio("d2", "Estado de la alerta por mes", "La alerta mensual se activa si el importe del mes cae más de 20 % frente al mes anterior. Estado de cada mes de 2026 (`OK` o `TRIGGERED`). Columnas: `mes` (primer día, tipo fecha), `estado`.", ["Calcula `LAG` con toda la historia y filtra 2026 al final."],
"CREATE OR REPLACE TEMP VIEW r_d2 AS\nWITH m AS (SELECT CAST(date_trunc('MONTH', fecha) AS DATE) AS mes, SUM(importe) AS importe FROM ventas GROUP BY ALL),\nl AS (SELECT *, LAG(importe) OVER (ORDER BY mes) AS ant FROM m)\nSELECT mes, IF(importe < 0.8 * ant, 'TRIGGERED', 'OK') AS estado FROM l WHERE mes >= '2026-01-01'")
b.ejercicio("s1", "Cuántas notificaciones", """La alerta sobre `b16_sensor` evalúa cada minuto `grados > 80` y notifica solo cuando pasa de `OK` a `TRIGGERED`. ¿Cuántas notificaciones envía y a qué hora la primera y la última? Columnas: `notificaciones`, `primera`, `ultima`.""",
["Compara el estado con el del minuto anterior usando `LAG`."],
"""
CREATE OR REPLACE TEMP VIEW r_s1 AS
WITH e AS (SELECT momento, grados > 80 AS activa, LAG(grados > 80, 1, false) OVER (ORDER BY momento) AS antes FROM b16_sensor)
SELECT COUNT(*) AS notificaciones, MIN(momento) AS primera, MAX(momento) AS ultima FROM e WHERE activa AND NOT antes""")
b.ejercicio("s2", "Quién ve qué", """Se publica un dashboard con el total por región. El publicador ve todas las regiones; `sara` solo `Caribe` y `luis` solo `Centro` y `Pacífico`. Calcula el importe que ve cada usuario (`sara`, `luis`) con cada tipo de publicación. Columnas: `usuario`, `compartidos`, `individuales`.

```sql
SELECT * FROM VALUES ('sara', 'Caribe'), ('luis', 'Centro'), ('luis', 'Pacífico') AS t(usuario, region)
```""", ["Con permisos compartidos todos ven el total del publicador."],
"""
CREATE OR REPLACE TEMP VIEW r_s2 AS
WITH r AS (SELECT * FROM VALUES ('sara', 'Caribe'), ('luis', 'Centro'), ('luis', 'Pacífico') AS t(usuario, region))
SELECT r.usuario, (SELECT SUM(importe) FROM ventas) AS compartidos, SUM(v.importe) AS individuales
FROM r JOIN ventas v ON v.region = r.region GROUP BY r.usuario""")

q = b.q
q("Publicar", "Publicas con Share data permissions. ¿Qué necesita un usuario para ver los datos?", ("Solo acceso al dashboard", "Las consultas usan las credenciales de quien publica."), ("SELECT en todas las tablas", "Es para permisos individuales."), ("CAN MANAGE en el warehouse", "No lo necesita."), ("Ser dueño del esquema", "No lo necesita."))
q("Publicar", "Cada usuario debe ver solo las filas que su filtro de fila permite. ¿Cómo publicas?", ("Con Individual data permissions", "Las consultas usan las credenciales de cada usuario."), ("Con Share data permissions", "Todos verían lo mismo."), ("Como PDF por correo", "Es una imagen igual para todos."), ("Con un filtro de región visible", "Un filtro no es seguridad."))
q("Publicar", "¿Qué opción de credenciales es la predeterminada al publicar?", ("Share data permissions", "Usa las credenciales del publicador."), ("Individual data permissions", "Hay que elegirla."), ("Sin credenciales", "Siempre se usan."), ("Credenciales del administrador", "No es así."))
q("Publicar", "¿Qué riesgo tiene publicar con permisos compartidos?", ("Usuarios sin acceso a las tablas ven sus datos", "Revisa que no haya datos sensibles."), ("Cada usuario consume un warehouse propio", "No ocurre."), ("Los usuarios pueden modificar las tablas", "Un dashboard solo lee."), ("La caché deja de funcionar", "Es compartida."))
q("Permisos", "Un colega debe editar el borrador, sin cambiar permisos. ¿Qué nivel le das?", ("CAN EDIT", "Permite editar."), ("CAN VIEW", "Solo permite ver."), ("CAN MANAGE", "También cambia permisos."), ("CAN RUN", "Permite ver y actualizar."))
q("Permisos", "¿Qué puede hacer una persona de la cuenta sin acceso al workspace con un dashboard compartido?", ("Ver la versión publicada", "No puede editar."), ("Editar el borrador", "Necesita acceso al workspace."), ("Crear datasets", "Necesita acceso al workspace."), ("Nada en absoluto", "Puede ver lo publicado."))
q("Permisos", "¿Cuál es la mejor práctica para dar acceso a un departamento?", ("Compartir con un grupo", "Los cambios de personal se gestionan en el grupo."), ("Compartir con cada persona", "Es difícil de mantener."), ("Enviar tu contraseña", "Es inseguro."), ("Dar CAN MANAGE a todos", "Es excesivo."))
q("Insertar", "Clientes sin cuenta de Databricks deben ver un dashboard en tu aplicación web. ¿Qué usas?", ("Inserción para usuarios externos", "La aplicación usa un service principal."), ("Inserción básica con iframe", "Exige iniciar sesión en Databricks."), ("Copy link", "Exige una cuenta."), ("Una alerta por cliente", "No muestra dashboards."))
q("Insertar", "¿Qué debe hacer la administración para permitir la inserción en un portal?", ("Autorizar el dominio", "Se define dónde se permite insertar."), ("Dar CAN MANAGE al portal", "No es el mecanismo."), ("Desactivar Unity Catalog", "No es necesario."), ("Certificar el dashboard", "Es informativo."))
q("Insertar", "¿Cómo se autentica la aplicación en la inserción para usuarios externos?", ("Con un service principal y un token OAuth", "El token es de corta duración."), ("Con la contraseña de cada cliente", "Los clientes no tienen cuenta."), ("Con el correo del analista", "Es inseguro."), ("No se autentica", "Siempre hay autenticación."))
q("Programar", "Gerencia quiere recibir el dashboard cada lunes a las 7:00. ¿Qué configuras?", ("Una programación con suscriptores", "Envía una imagen en PDF por correo."), ("Una alerta con umbral 7", "Depende de una condición."), ("Un filtro de fecha", "No envía correos."), ("Un Query Profile", "Analiza rendimiento."))
q("Programar", "¿Qué efecto adicional tiene la actualización programada?", ("Deja los resultados en la caché", "El dashboard abre más rápido."), ("Aumenta el tamaño del warehouse", "No lo cambia."), ("Publica los cambios del borrador", "Hay que publicar aparte."), ("Elimina versiones antiguas de las tablas", "Eso es VACUUM."))
q("Programar", "Un suscriptor recibe el PDF filtrado por la región Centro. ¿Eso protege los demás datos?", ("No, un filtro no es control de acceso", "La persona puede abrir el dashboard y cambiarlo."), ("Sí, los filtros bloquean los datos", "No bloquean."), ("Sí, si el filtro es global", "Tampoco."), ("Solo si se envía por Slack", "El canal no influye."))
q("Programar", "¿A qué canales se puede enviar una suscripción, si la administración los configura?", ("Slack y Microsoft Teams, además de correo", "Son destinos de notificación."), ("Solo a correo personal", "Hay más destinos."), ("Solo a Unity Catalog", "No es un canal."), ("A ninguno, solo se descarga", "Se puede enviar."))
q("Alertas", "¿Qué hace una alerta de Databricks SQL?", ("Evalúa una consulta y avisa si se cumple una condición", "Se ejecuta por programación."), ("Bloquea consultas costosas", "No bloquea."), ("Corrige datos erróneos", "No modifica datos."), ("Envía un informe fijo cada semana", "Eso es una suscripción."))
q("Alertas", "Un sensor tiene picos aislados que generan falsas alarmas. ¿Cómo mejoras la alerta?", ("Evaluando el promedio de 15 minutos", "Suaviza los valores aislados."), ("Evaluando cada segundo", "Generaría más ruido."), ("Bajando el umbral", "Se activaría más."), ("Quitando los destinatarios", "Nadie se enteraría."))
q("Alertas", "¿Qué estado indica que la condición de la alerta se cumple?", ("TRIGGERED", "Se envía la notificación."), ("OK", "No se cumple."), ("ERROR", "La consulta falló."), ("FINISHED", "Es un estado de consulta."))
q("Alertas", "¿Para qué sirve Test condition?", ("Comprobar el resultado de la condición ahora", "Antes de programarla."), ("Enviar la alerta a todos los usuarios", "No envía."), ("Medir el rendimiento de la consulta", "Eso es Query Profile."), ("Crear datos de prueba", "No crea datos."))
q("Alertas", "La consulta de una alerta devuelve 50 filas y quieres evaluar el total. ¿Qué configuras?", ("Una agregación SUM en la condición", "Resume las filas en un valor."), ("50 alertas", "No es necesario."), ("Un LIMIT 1", "Evalúa solo una fila."), ("Un ORDER BY", "Solo cambia la primera fila."))
q("Alertas", "La consulta de la alerta no devolvió filas. ¿Qué debes haber definido?", ("El estado para resultado vacío", "Decide si es normal o un problema."), ("Un nuevo SQL warehouse", "No tiene relación."), ("Un filtro global", "Es de dashboards."), ("Una metric view", "No es necesaria."))
q("Alertas", "Quieres saber también cuándo se resuelve el problema. ¿Qué opción activas?", ("Notify on OK", "Avisa al volver a la normalidad."), ("Test condition", "Solo prueba."), ("Overwrite", "No es una opción de alertas."), ("Auto stop", "Es del warehouse."))
q("Alertas", "¿Qué consulta es mejor para avisar que una carga diaria se detuvo?", ("Horas desde el último registro", "Con un umbral, por ejemplo 24."), ("Total histórico de filas", "No indica atraso."), ("Nombre de las columnas", "No cambia."), ("Promedio de importe", "No mide atraso."))
q("Alertas", "¿Quién configura los destinos de notificación, como un canal de Slack?", ("La administración del workspace", "Después los usuarios los eligen en sus alertas."), ("Cada usuario desde su dashboard", "Solo los elige."), ("El equipo de Slack", "No tiene acceso a Databricks."), ("Genie", "No los configura."))
q("Publicar", "El publicador de un dashboard crítico deja la empresa. ¿Qué habría evitado el problema?", ("Publicar con un service principal", "No depende de una persona."), ("Publicar con CAN VIEW", "Es un permiso de los usuarios."), ("Exportarlo a PDF", "No se actualiza."), ("Usar más páginas", "No tiene relación."))
q("Publicar", "¿Con qué permisos se ejecutan las consultas del borrador?", ("Con los de quien lo está viendo", "Los permisos compartidos solo aplican a lo publicado."), ("Con los del publicador", "Eso es la versión publicada."), ("Con los del administrador", "No es así."), ("Sin permisos", "Siempre se comprueban."))
b.glosario(("Publicar", "Publish", "Crear la versión que ven los usuarios"), ("Permisos de datos compartidos", "Share data permissions", "Consultas con credenciales del publicador"), ("Permisos individuales", "Individual data permissions", "Consultas con credenciales de cada usuario"),
    ("Insertar", "Embed", "Mostrar un dashboard en otra aplicación"), ("Suscripción", "Subscription", "Envío programado"), ("Umbral", "Threshold", "Valor que activa la alerta"), ("Destino de notificación", "Notification destination", "Canal configurado por la administración"))
b.resumen("Permisos compartidos: credenciales del publicador, todos ven lo mismo. Individuales: cada quien ve lo suyo.", "Los filtros no son seguridad.", "Sin cuenta de Databricks: inserción para usuarios externos con service principal.",
    "Calendario: suscripción. Condición: alerta.", "Usa promedios en ventana y define qué pasa con cero filas.")
