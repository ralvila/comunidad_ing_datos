"""Casos hipotéticos por bloque: situaciones de producción para decidir cuándo aplicar una herramienta y cuándo no.

CASOS[n][clave] = (título, [(situación, "si" | "no" | "depende", por qué), ...]). Los notebooks los insertan en la
sección correspondiente (plantilla.casos) y la guía PDF los reúne en una tabla (casos_pdf).
"""

CASOS = {
    1: {
        "multiplex": ("¿bronce multiplex o singleplex?", [
            ("Recibes 250 temas de Kafka de un mismo dominio (eventos de la app) y quieres operar pocos streams.",
             "si", "Multiplex: un stream de ingesta y una tabla bronce; luego un stream por tema (o por grupo de "
                   "temas) hacia plata."),
            ("Cada noche llegan 3 CSV de 3 sistemas distintos (ERP, CRM y nómina), con esquemas fijos y dueños "
             "distintos.", "no", "Singleplex: pocas fuentes, esquemas propios y equipos distintos. Juntarlos en una "
                                 "tabla multiplex no ahorra nada y complica los permisos."),
            ("Un tema de Kafka mueve 50 000 eventos por segundo y los demás 10 por minuto.", "depende",
             "Puedes usar multiplex para los temas pequeños y darle al tema enorme su propio stream y su propia "
             "tabla bronce, para que no frene ni encarezca a los demás."),
            ("El equipo de seguridad exige que solo ciertos analistas vean los eventos de pagos.", "depende",
             "En un multiplex todos los temas están en la misma tabla. O separas pagos en su propia tabla bronce, o "
             "nadie salvo el pipeline lee el bronce y los permisos se dan en plata."),
        ]),
        "kafka": ("¿leer directo del bus de mensajes?", [
            ("Necesitas reprocesar 6 meses de eventos y Kafka retiene 7 días.", "no",
             "Kafka ya no tiene esos datos: por eso existe el bronce en Delta. Reprocesa desde el bronce."),
            ("Un stream con checkpoint debe volver a leer el tema desde el principio, así que cambias "
             "startingOffsets a 'earliest'.", "no", "El checkpoint manda: startingOffsets solo cuenta en el primer "
                                                    "arranque. Hace falta un checkpoint nuevo (y que Kafka aún "
                                                    "retenga los mensajes)."),
            ("Un tablero operativo necesita ver pedidos con menos de 1 segundo de retraso.", "si",
             "Leer el bus en streaming continuo (o con real-time mode) tiene sentido. Igual conviene guardar el bronce."),
            ("Pones el usuario y la contraseña de Kafka en la opción kafka.sasl.jaas.config, escritos en el "
             "notebook.", "no", "Las credenciales van en un secret scope y se leen con dbutils.secrets.get."),
        ]),
        "autoloader": ("¿qué opción de Auto Loader?", [
            ("Los productores añaden columnas cada semana y el negocio quiere verlas en la tabla sin intervención.",
             "si", "Usa schemaEvolutionMode = addNewColumns, y que el job tenga reintentos: el stream falla una vez "
                   "por cambio y sigue al reiniciar."),
            ("Un contrato de datos prohíbe cambios de esquema sin aprobación.", "no",
             "addNewColumns no sirve aquí. Usa failOnNewColumns, para que el stream se detenga y alguien revise, o "
             "rescue, si no quieres que se detenga pero tampoco perder datos."),
            ("El directorio de origen tiene 40 millones de archivos y cada micro-lote tarda minutos solo en listar.",
             "si", "Activa los eventos de archivos (useManagedFileEvents o useNotifications) y deja "
                   "backfillInterval como respaldo."),
            ("Solo llegan 10 archivos al día y el job corre una vez cada noche.", "no",
             "Configurar notificaciones aquí no compensa. El listado por defecto basta."),
            ("Un campo numérico llega a veces como texto ('N/D') y no quieres que el stream falle.", "si",
             "Ese valor va a _rescued_data; después en plata decides si lo corriges o lo mandas a cuarentena."),
        ]),
        "formatos": ("¿qué formato o lector?", [
            ("Hay que guardar 2 millones de PDF de facturas para extraer texto después con IA.", "si",
             "Usa binaryFile con pathGlobFilter='*.pdf'. La columna content trae los bytes de cada archivo."),
            ("Un socio publica una tabla Iceberg en su catálogo y tú la quieres consultar desde Databricks.",
             "depende", "Si llega por un catálogo foráneo, Lakehouse Federation o un share, la lees como tabla de "
                        "UC. No hace falta convertirla a Delta."),
            ("Recibes CSV sin cabecera ni esquema documentado y los cargas sin esquema.", "no",
             "Todas las columnas serían texto y con nombres _c0, _c1... Define el esquema o usa schemaHints."),
        ]),
    },
    2: {
        "triggers": ("¿qué trigger?", [
            ("Un job cada hora debe procesar todo lo nuevo de Kafka y apagar el cómputo al terminar.", "si",
             "Usa availableNow: procesa lo pendiente, respeta maxOffsetsPerTrigger y se detiene."),
            ("Detección de fraude con tarjetas: hay que responder en menos de 100 ms.", "no",
             "availableNow no sirve aquí. Necesitas un stream siempre encendido, con real-time mode o un "
             "processingTime muy corto, en cómputo clásico."),
            ("Quieres usar trigger(processingTime='10 seconds') en un notebook serverless.", "no",
             "Serverless solo admite availableNow y once. Usa un job serverless con availableNow programado, o "
             "cómputo clásico."),
        ]),
        "modos": ("¿qué modo de salida?", [
            ("Conteo de visitas por hora para un informe diario; cada hora solo debe escribirse una vez y no cambiar.",
             "si", "Usa append con watermark: cada ventana se escribe una vez, cuando se cierra."),
            ("Un tablero debe mostrar el total acumulado por cliente al instante, aunque cambie en cada lote.",
             "si", "Usa update con foreachBatch y MERGE: solo se escriben los clientes que cambiaron."),
            ("Agregación por id_cliente (10 millones de clientes) en modo complete.", "no",
             "Reescribiría 10 millones de filas en cada lote y el estado nunca se limpia. Usa update con MERGE."),
        ]),
        "watermark": ("¿cuánto watermark?", [
            ("Los sensores pueden enviar datos con hasta 2 horas de retraso y el negocio no acepta perderlos.",
             "si", "Un watermark de al menos 2 horas. A cambio, el estado es más grande y los resultados en append "
                   "tardan 2 horas en salir."),
            ("Pones un watermark de 7 días \"por si acaso\" en una agregación por minuto con millones de claves.",
             "no", "El estado guardaría 7 días de ventanas. Mide el retraso real (p99) y ajusta el watermark a eso."),
            ("Llegan eventos de hace 3 días que deben corregir los totales.", "depende",
             "Un watermark no es la herramienta: descartaría esos eventos. Recalcula esos días por lotes, o usa un "
             "MERGE posterior sobre la tabla de agregados."),
        ]),
        "foreachbatch": ("¿foreachBatch?", [
            ("Cada micro-lote debe aplicar un MERGE (upsert) en una tabla Delta.", "si",
             "Es el caso típico de foreachBatch."),
            ("Solo hay que añadir filas a una tabla Delta, sin lógica especial.", "no",
             "toTable() o writeStream.format('delta') ya es idempotente y más simple."),
            ("El lote debe escribirse en una tabla Delta y además en una base PostgreSQL vía JDBC.", "si",
             "foreachBatch permite escribir en varios destinos. Haz idempotente cada escritura (txnVersion en Delta, "
             "upsert en PostgreSQL)."),
        ]),
        "joins": ("¿qué tipo de join en streaming?", [
            ("Enriquecer cada pedido con el nombre del producto de una tabla de productos que cambia pocas veces.",
             "si", "Usa un join stream-static: sin estado y siempre con la última versión de la tabla Delta."),
            ("Unir clics de anuncios con compras ocurridas hasta 1 hora después, ambos en streaming.", "si",
             "Usa un join stream-stream con watermark en ambos lados y la condición de tiempo 'compra BETWEEN clic "
             "AND clic + 1 hora'."),
            ("Un pedido puede llegar antes que el alta de su cliente en la dimensión y debe salir enriquecido igual.",
             "no", "Un join stream-static interno no basta: ese pedido se pierde. Usa stream-stream con espera, o "
                   "carga los pedidos sin enriquecer y completa después con un MERGE."),
        ]),
        "estado": ("¿transformWithState?", [
            ("Avisar si un cliente abandona el carrito: añadió productos y pasan 30 minutos sin compra.", "si",
             "Necesitas estado por cliente y un temporizador. Es justo para lo que sirve transformWithState."),
            ("Contar eventos por ventana de 5 minutos.", "no",
             "Basta una agregación con window() y watermark. El estado personalizado añade código sin necesidad."),
        ]),
    },
    3: {
        "restricciones": ("¿restricción de Delta?", [
            ("La columna id_pedido nunca puede ser nula: si lo es, el pipeline tiene un error grave.", "si",
             "Usa NOT NULL: falla en voz alta ante algo que nunca debería pasar."),
            ("El 2 % de los pedidos llega con cantidad 0 y el negocio quiere revisarlos sin detener la carga.", "no",
             "Un CHECK no sirve aquí: detendría el stream en cada lote malo. Usa cuarentena o expectations con "
             "DROP ROW."),
            ("Declaras PRIMARY KEY (id_cliente) en Unity Catalog para evitar duplicados.", "no",
             "Las claves primarias de UC son informativas y no se hacen cumplir. Deduplica con MERGE."),
        ]),
        "cuarentena": ("¿cuarentena?", [
            ("Hay que poder explicar a auditoría por qué se rechazó cada registro.", "si",
             "Guarda la cuarentena con los motivos, el lote y la hora."),
            ("Un registro malo invalida todo el archivo (p. ej. un fichero de nómina que debe cuadrar).", "no",
             "Aquí no se separan filas: se rechaza el lote entero. Valida antes y falla toda la carga."),
        ]),
        "dedup": ("¿cómo deduplicar?", [
            ("Los reenvíos del productor llegan minutos después del original, con la misma clave pero distinta hora "
             "de envío.", "si", "Usa dropDuplicatesWithinWatermark(['id']) con un watermark algo mayor que el "
                                "retraso típico de los reenvíos."),
            ("Un sistema puede reenviar un pedido semanas después.", "no",
             "El watermark no alcanza para eso. Usa un insert-only merge contra la tabla destino, que mira todo el "
             "histórico."),
            ("Usas dropDuplicates(['id']) sin watermark en un stream que corre 24/7.", "no",
             "El estado crece sin límite hasta que el stream falla o se vuelve lentísimo."),
            ("En un lote batch quieres quedarte con la versión más reciente de cada cliente.", "si",
             "Usa row_number() OVER (PARTITION BY id ORDER BY ts DESC) = 1, o QUALIFY en Databricks SQL."),
        ]),
        "normalizar": ("¿try_cast o cast?", [
            ("Un campo debería ser numérico pero a veces llega 'N/A', y esas filas deben ir a cuarentena.", "si",
             "Usa try_cast: devuelve NULL y una regla lo detecta."),
            ("Un campo debe ser siempre numérico y, si no lo es, el job debe fallar porque indica un error de "
             "origen.", "no", "try_cast no sirve aquí. Usa CAST con ANSI activo: falla y avisa."),
        ]),
    },
    4: {
        "cdc": ("¿CDC o copia completa?", [
            ("Una tabla de 500 millones de filas cambia un 0,1 % al día y hoy se copia entera cada noche.", "si",
             "CDC: solo viajan los cambios. La carga pasa de horas a minutos y la base sufre menos."),
            ("Una tabla de parámetros de 200 filas que cambia una vez al mes.", "no",
             "Copiarla entera es más simple y barato que montar CDC."),
            ("La base origen no tiene activado el log de cambios y el DBA no permite activarlo.", "no",
             "Sin log no hay CDC real. Lo alternativo es comparar snapshots (AUTO CDC FROM SNAPSHOT, Bloque 10) o "
             "cargas incrementales por una columna de fecha de modificación."),
        ]),
        "scd1": ("¿SCD tipo 1?", [
            ("Un cliente corrige un error de tecleo en su correo.", "si",
             "Nadie necesita el correo mal escrito: sobrescribir (SCD1) es lo correcto."),
            ("Las ventas históricas deben atribuirse a la región donde vivía el cliente al comprar.", "no",
             "SCD1 no sirve aquí: perdería la región antigua. Usa SCD2 para la ciudad o región."),
            ("Los cambios llegan por Kafka con varias particiones y pueden llegar desordenados.", "depende",
             "SCD1 sirve, pero solo si el MERGE compara la secuencia de la base (s.secuencia > t.secuencia)."),
        ]),
        "scd2": ("¿SCD tipo 2?", [
            ("Auditoría pide saber qué límite de crédito tenía cada cliente en cualquier fecha pasada.", "si",
             "Es justo para lo que sirve SCD2: una fila por versión con vigente_desde y vigente_hasta."),
            ("Una columna 'ultima_conexion' cambia en cada login (decenas de veces al día por cliente).", "no",
             "Con SCD2 la dimensión explotaría de versiones. Usa SCD1 para esa columna (TRACK HISTORY solo en las "
             "columnas que importan)."),
            ("Un cliente pide que borres sus datos personales (derecho al olvido) y la dimensión es SCD2.", "depende",
             "Cerrar la versión no basta: hay que borrar o anonimizar todas sus versiones y luego purgar los "
             "archivos (Bloque 5)."),
        ]),
        "autocdc": ("¿MERGE manual o AUTO CDC?", [
            ("Un pipeline declarativo recibe un feed CDC desordenado con borrados y necesita SCD2.", "si",
             "Usa AUTO CDC: SEQUENCE BY, APPLY AS DELETE y STORED AS SCD TYPE 2 resuelven todo sin código propio."),
            ("Un job de Structured Streaming existente (sin pipelines declarativos) aplica cambios simples por clave.",
             "depende", "Un foreachBatch con MERGE es razonable. Si la lógica crece (borrados tardíos, SCD2), "
                        "migrar a AUTO CDC ahorra errores."),
            ("Hay que corregir a mano 30 filas mal cargadas ayer.", "no",
             "AUTO CDC no hace falta aquí. Basta un MERGE o UPDATE puntual sobre la tabla."),
        ]),
    },
    5: {
        "cdf": ("¿Activar Change Data Feed?", [
            ("Una tabla de plata de clientes recibe MERGE diarios y alimenta tres tablas de oro que hoy se recalculan "
             "enteras cada noche.", "si",
             "Con CDF cada oro procesa solo las filas que cambiaron (incluidos los borrados), en lugar de releer toda "
             "la tabla."),
            ("Una tabla bronce de eventos de solo inserción (append) que se lee en streaming.", "no",
             "El streaming normal de Delta ya lee solo lo nuevo. CDF añadiría almacenamiento sin aportar nada."),
            ("Quieres leer los cambios de hace tres meses de una tabla en la que activaste CDF ayer.", "no",
             "CDF solo registra desde que se activa: esos cambios no existen en el feed. Habría que comparar versiones "
             "con time travel (si siguen dentro de la retención)."),
            ("Un sistema externo necesita recibir cada actualización de la tabla de productos con el valor anterior "
             "y el nuevo para auditarla.", "si",
             "update_preimage y update_postimage dan exactamente el antes y el después de cada cambio."),
            ("Necesitas propagar cambios, pero la tabla origen se reescribe entera cada día con overwrite.", "depende",
             "CDF lo registrará como borrado de todo y reinserción de todo: no ahorra nada. Mejor cambiar la carga a "
             "MERGE para que solo se registren los cambios reales."),
        ]),
        "skip": ("¿skipChangeCommits o CDF?", [
            ("Un stream copia bronce a plata. En bronce, cumplimiento borra de vez en cuando registros con DELETE, y "
             "plata ya tiene su propio proceso de borrado.", "si",
             "skipChangeCommits: el stream ignora las versiones del DELETE y sigue procesando las inserciones."),
            ("Un stream alimenta una tabla de oro que debe reflejar también las correcciones de precios hechas con "
             "UPDATE en la origen.", "no",
             "skipChangeCommits descartaría esas correcciones. Aquí hay que leer el CDF y aplicar MERGE."),
            ("Un MERGE en la tabla origen inserta filas nuevas y actualiza otras en el mismo commit.", "depende",
             "Con skipChangeCommits se ignora el commit completo, incluidas las inserciones. Si esas filas nuevas "
             "importan, usa CDF."),
        ]),
        "purga": ("¿Basta con DELETE o hace falta purgar?", [
            ("Un cliente ejerce el derecho al olvido y la ley da 30 días para borrar sus datos.", "no",
             "DELETE no basta: los datos siguen en versiones anteriores y en el CDF. Hace falta REORG ... APPLY (PURGE) "
             "si hay deletion vectors y VACUUM con una retención menor que el plazo."),
            ("Un analista borró por error 1.000 pedidos hace una hora.", "si",
             "Aquí conviene NO purgar: con time travel (RESTORE TABLE ... TO VERSION AS OF) se recuperan."),
            ("Para acelerar el cumplimiento, alguien propone VACUUM RETAIN 0 HOURS cada noche en producción.", "no",
             "Rompe lecturas y streams en curso y elimina el time travel. Usa una retención de unos días que cumpla "
             "el plazo legal."),
            ("La tabla tiene deletion vectors activados y ya se ejecutó VACUUM tras el DELETE.", "depende",
             "Con deletion vectors el archivo original sigue en uso (solo se marcó la fila), así que VACUUM no lo borra. "
             "Primero REORG ... APPLY (PURGE), después VACUUM."),
            ("Una tabla de oro se reconstruye cada noche desde plata con CREATE OR REPLACE.", "depende",
             "Si plata ya se purgó, el oro nuevo no tendrá al cliente, pero las versiones anteriores del oro sí: "
             "también necesita VACUUM."),
        ]),
    },
    6: {
        "joins": ("¿Qué tipo de join?", [
            ("Enriquecer 50 millones de ventas con la tienda; algunas ventas llegan antes que su tienda a la "
             "dimensión.", "depende",
             "INNER perdería esas ventas en silencio. Usa LEFT y vigila los huérfanos con un LEFT ANTI (o una "
             "expectation), o asigna una tienda 'desconocida'."),
            ("Listar los clientes que compraron al menos una vez, sin repetirlos.", "si",
             "LEFT SEMI: devuelve cada cliente una vez y no trae columnas de la tabla de ventas."),
            ("Encontrar los productos del catálogo que nunca se vendieron.", "si",
             "LEFT ANTI de productos contra ventas: las filas de la izquierda sin pareja."),
            ("Unir dos tablas grandes con CROSS JOIN 'para luego filtrar'.", "no",
             "Genera N×M filas antes del filtro. Escribe la condición en el join (o en un join por rango)."),
            ("Comparar la versión de ayer y la de hoy de una dimensión para detectar cambios en columnas opcionales.",
             "si", "Usa <=> (eqNullSafe): con = un cambio de NULL a 'Sur' pasa desapercibido."),
        ]),
        "asof": ("¿Join as-of?", [
            ("Valorar cada venta con el tipo de cambio vigente en su fecha (los tipos cambian en días hábiles).",
             "si", "No hay igualdad exacta de fechas: se toma el último tipo con fecha <= fecha de la venta."),
            ("Unir ventas con la tabla de productos por id_producto, que solo tiene la versión actual.", "no",
             "Es un join por igualdad normal; as-of solo hace falta cuando el valor depende del momento."),
            ("La consulta as-of se ejecuta cada hora sobre millones de filas.", "depende",
             "Mejor materializar vigencias (desde, hasta) con lead() o una SCD2 y unir por rango; en Databricks, "
             "con la pista RANGE_JOIN."),
        ]),
        "ranking": ("¿Qué función de ranking?", [
            ("Quedarse con exactamente un registro por cliente (el más reciente) para deduplicar.", "si",
             "row_number() con un orden único (fecha DESC, id): nunca devuelve empates."),
            ("Un concurso premia a los 3 primeros puestos y los empatados comparten puesto.", "si",
             "rank() (o dense_rank() si tras un empate no se debe saltar el siguiente puesto)."),
            ("Top 5 productos por tienda con row_number() ordenando solo por ventas, que tienen empates.", "no",
             "El resultado puede cambiar entre ejecuciones. Añade un desempate al ORDER BY de la ventana."),
            ("Filtrar el top 3 por grupo en Databricks SQL.", "si",
             "QUALIFY row_number() OVER (...) <= 3 evita la subconsulta."),
        ]),
        "marcos": ("¿ROWS o RANGE?", [
            ("Media móvil de los últimos 7 días de calendario y faltan días sin ventas.", "si",
             "RANGE BETWEEN INTERVAL 6 DAYS PRECEDING AND CURRENT ROW: respeta el calendario. ROWS tomaría filas de "
             "días más antiguos."),
            ("Media de las 3 últimas lecturas de un sensor, sean de cuando sean.", "no",
             "Aquí lo correcto es ROWS BETWEEN 2 PRECEDING AND CURRENT ROW: importa el número de lecturas, no el tiempo."),
            ("Un acumulado con ORDER BY fecha y varias filas por fecha.", "depende",
             "El marco por defecto (RANGE) suma todas las filas de la misma fecha a la vez. Si quieres fila a fila, "
             "escribe ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW con un orden único."),
        ]),
        "agregaciones": ("¿Agregación avanzada?", [
            ("Un informe necesita ventas por región y ciudad, subtotales por región y total general.", "si",
             "ROLLUP(region, ciudad) en una sola pasada, con grouping_id() para etiquetar niveles."),
            ("Hace falta el nombre del producto de la venta más grande de cada categoría.", "si",
             "max_by(nombre, monto) evita una ventana o un join adicional."),
            ("Mediana exacta de 2.000 millones de filas en un tablero que se refresca cada minuto.", "no",
             "percentile exacto es caro; percentile_approx da un error pequeño y acotado mucho más barato."),
            ("Un PIVOT por una columna con 10.000 valores distintos.", "no",
             "Generaría 10.000 columnas. PIVOT sirve para pocas categorías conocidas; si no, deja el formato largo."),
        ]),
    },
    7: {
        "variant": ("¿VARIANT, STRING o STRUCT?", [
            ("Eventos de una app móvil cuyo equipo añade campos nuevos cada semana sin avisar.", "si",
             "VARIANT: los campos nuevos se guardan sin tocar el esquema y los que faltan dan NULL."),
            ("Una tabla de plata de pedidos con 12 columnas fijas consultadas en todos los tableros.", "no",
             "Columnas tipadas (o STRUCT): forma estable, mejor compresión, estadísticas y restricciones."),
            ("Guardar el JSON crudo como STRING y consultarlo con get_json_object en cada consulta.", "no",
             "Cada lectura vuelve a parsear el texto. VARIANT lo guarda ya parseado en binario."),
            ("Respuestas de una API externa que solo se archivan y casi nunca se consultan.", "depende",
             "STRING basta si nunca se consultan; si alguna vez se exploran, VARIANT cuesta poco más y se consulta mejor."),
            ("Un JSON de 5 campos con forma fija que llega por Kafka.", "depende",
             "Con from_json y un esquema STRUCT es lo más eficiente. VARIANT solo si esperas que la forma cambie."),
        ]),
        "plata": ("¿Extraer a columnas o dejar en VARIANT?", [
            ("El campo pais aparece en el 100 % de los eventos y filtra casi todas las consultas.", "si",
             "Extráelo a una columna tipada: data skipping, clustering y consultas más simples."),
            ("El campo cupon aparece en el 0,1 % de los eventos.", "no",
             "Déjalo en la columna VARIANT de extras; extraerlo crearía una columna casi siempre nula."),
            ("Un precio a veces llega como número y a veces como texto.", "depende",
             "Extráelo con try_variant_get(..., 'double') y cuenta los NULL resultantes como métrica de calidad."),
        ]),
        "ia": ("¿Usar una función de IA?", [
            ("Clasificar 5.000 reseñas nuevas al día en 4 temas fijos para enrutarlas.", "si",
             "ai_classify con etiquetas claras, solo sobre las filas nuevas, resultado guardado en una tabla."),
            ("Validar que un correo electrónico tenga el formato correcto.", "no",
             "Una expresión regular es exacta, gratis e instantánea. La IA no aporta nada."),
            ("Un tablero ejecuta ai_query sobre toda la tabla de reseñas en cada refresco.", "no",
             "Paga una y otra vez por lo mismo. Enriquecer una vez (streaming table o CDF) y consultar el resultado."),
            ("Quitar correos y teléfonos de reseñas antes de compartirlas con un proveedor.", "si",
             "ai_mask detecta y oculta datos personales en texto libre, donde las reglas fijas fallan."),
            ("Extraer el número de pedido de correos de clientes escritos de mil formas.", "depende",
             "ai_extract funciona bien; si el número siempre sigue un patrón (PED-123456), una regex es mejor."),
        ]),
    },
    8: {
        "udf": ("¿Hace falta una UDF?", [
            ("Quitar espacios sobrantes y pasar a minúsculas una descripción.", "no",
             "trim, regexp_replace y lower son nativas: más rápidas y visibles para el optimizador."),
            ("Validar un número de documento con un algoritmo de dígito de control que ya está en una librería "
             "Python interna.", "si",
             "No hay función nativa equivalente y reescribirlo en SQL sería frágil: Pandas UDF (o UDF con Arrow)."),
            ("Convertir montos con una tabla de tasas que cabe en memoria.", "no",
             "Un join (con broadcast) o un CASE es nativo y más rápido que buscar la tasa en Python."),
            ("Puntuar filas con un modelo de scikit-learn entrenado por el equipo de ciencia de datos.", "si",
             "Pandas UDF con iterador: el modelo se carga una vez por partición y se puntúa por lotes."),
            ("Formatear fechas como 'dd/MM/yyyy'.", "no",
             "date_format hace exactamente eso."),
        ]),
        "tipo_udf": ("¿Qué tipo de UDF?", [
            ("Una función de Python que solo acepta un valor a la vez (una librería de parsing).", "depende",
             "UDF escalar con useArrow=True: sigue siendo fila a fila, pero la serialización es mucho más barata."),
            ("Una transformación vectorizable con numpy sobre una columna numérica.", "si",
             "Pandas UDF Series → Series: procesa lotes completos con numpy."),
            ("Hay que cargar un diccionario de 500 MB antes de transformar.", "si",
             "Pandas UDF Iterator[Series] → Iterator[Series]: se carga una vez por partición, no por lote."),
            ("Detectar anomalías por cliente comparando cada transacción con la media del cliente.", "depende",
             "applyInPandas por cliente funciona; pero con avg y stddev en una ventana nativa es más rápido y no "
             "tiene riesgo de memoria."),
            ("applyInPandas agrupando por país, con el 90 % de las filas en un país.", "no",
             "Todo el grupo debe caber en un ejecutor: ese grupo provocará errores de memoria. Agrupa por una clave "
             "más fina o usa funciones nativas."),
        ]),
        "uc": ("¿Función en Unity Catalog?", [
            ("Cinco equipos copian la misma fórmula de margen en sus notebooks.", "si",
             "Una función SQL en UC con COMMENT y GRANT EXECUTE: una sola definición, gobernada y reutilizable."),
            ("Una transformación temporal solo para explorar en tu notebook.", "no",
             "Basta una función de Python o spark.udf.register en la sesión."),
            ("Un tablero necesita 'ventas de un cliente entre dos fechas' con parámetros.", "si",
             "Una función de tabla (RETURNS TABLE) actúa como una vista con parámetros."),
            ("La lógica requiere una librería de Python que no existe en SQL.", "depende",
             "Función de UC LANGUAGE PYTHON si el cómputo la admite; si no, Pandas UDF en el pipeline."),
        ]),
    },
    9: {
        "pipeline": ("¿Pipeline declarativo o Structured Streaming?", [
            ("Mantener 15 tablas bronce, plata y oro con reglas de calidad y CDC de clientes.", "si",
             "Pipeline: grafo automático, expectations con métricas, AUTO CDC y reintentos gestionados."),
            ("Por cada micro-lote hay que llamar a una API externa y escribir en dos sistemas con lógica de "
             "reintentos propia.", "no",
             "Structured Streaming con foreachBatch en un job da el control que hace falta."),
            ("Detectar sesiones de usuario con estado personalizado y temporizadores.", "no",
             "transformWithState solo existe en Structured Streaming."),
            ("Un equipo pequeño sin experiencia en checkpoints necesita ingerir archivos cada hora.", "si",
             "El pipeline gestiona checkpoints, cómputo y reintentos: menos piezas que mantener."),
        ]),
        "dataset": ("¿Streaming table o vista materializada?", [
            ("Ingerir archivos JSON que llegan cada 10 minutos a un volumen.", "si",
             "Streaming table con Auto Loader: cada archivo se procesa una vez."),
            ("Ventas por día y región a partir de plata, que recibe correcciones con MERGE.", "no",
             "Streaming table fallaría (el origen no es append-only). Vista materializada: siempre correcta."),
            ("Un join entre pedidos (que crecen) y una dimensión de productos que cambia de vez en cuando.", "depende",
             "Vista materializada si el resultado debe reflejar la dimensión actual; stream-static join en una "
             "streaming table si cada pedido debe quedarse con el producto que había al llegar."),
            ("Un paso intermedio que solo usa otra tabla del mismo pipeline.", "si",
             "Vista temporal (@dp.temporary_view): no guarda datos ni se publica."),
        ]),
        "cambios": ("¿Se aplica el cambio a lo ya procesado?", [
            ("Cambias el filtro de una streaming table de plata y ejecutas una actualización normal.", "no",
             "Solo las filas nuevas usan el filtro nuevo. Para aplicarlo a todo: full refresh de esa tabla."),
            ("Cambias la agregación de una vista materializada de oro.", "si",
             "El siguiente refresco recalcula el resultado con la consulta nueva."),
            ("Añades un flujo nuevo con append_flow a una streaming table existente.", "si",
             "El flujo nuevo empieza desde el principio de su origen; los demás flujos no se reprocesan."),
        ]),
        "refresh": ("¿Hacer full refresh?", [
            ("La regla de plata cambió y bronce conserva todo el historial.", "si",
             "Full refresh solo de plata (full_refresh_selection): bronce no se toca."),
            ("Bronce lee de Kafka con retención de 7 días y la tabla tiene 2 años de datos.", "no",
             "Se perderían los datos que Kafka ya no tiene. Protege la tabla con pipelines.reset.allowed = false."),
            ("Una vista materializada de oro muestra datos viejos.", "no",
             "Una actualización normal la refresca; el full refresh no hace falta para una vista materializada."),
            ("Se corrompió el estado de una streaming table después de un cambio incompatible de esquema.", "depende",
             "Full refresh de esa tabla si su origen puede releerse completo; si no, reconstruir desde una copia."),
        ]),
    },
    10: {
        "autocdc": ("¿AUTO CDC o MERGE manual?", [
            ("Un pipeline declarativo recibe el feed de Debezium de 40 tablas y debe mantener SCD 1.", "si",
             "AUTO CDC: una llamada por tabla, con secuencia, borrados y lápidas resueltos."),
            ("Un job de Structured Streaming que ya existe y no usa pipelines necesita aplicar CDC.", "no",
             "AUTO CDC solo existe dentro de pipelines. Ahí sigue valiendo el MERGE en foreachBatch (Bloque 4)."),
            ("Una corrección puntual: cambiar la ciudad de 3 clientes a mano.", "no",
             "No es un feed CDC: un UPDATE (fuera del pipeline, sobre la tabla de origen) es lo adecuado."),
            ("Hace falta SCD 2 con historia solo de la región y del segmento.", "si",
             "STORED AS SCD TYPE 2 + TRACK HISTORY ON (region, segmento)."),
        ]),
        "secuencia": ("¿Qué usar en SEQUENCE BY?", [
            ("El LSN (número de secuencia del log) que trae cada evento de SQL Server.", "si",
             "Refleja el orden real de los cambios en la base, aunque los eventos lleguen desordenados."),
            ("La hora en que el archivo llegó al volumen.", "no",
             "Los archivos pueden llegar desordenados: un cambio viejo pisaría a uno nuevo."),
            ("Una marca de tiempo de la base con resolución de segundos y varios cambios por segundo.", "depende",
             "Usa STRUCT(ts, lsn) o STRUCT(ts, id_evento) para desempatar; con empates el orden es ambiguo."),
        ]),
        "snapshot": ("¿CDC desde fotos?", [
            ("Un ERP antiguo solo exporta la tabla de productos completa cada noche.", "si",
             "create_auto_cdc_from_snapshot_flow deduce inserciones, cambios y borrados comparando fotos."),
            ("La base tiene CDC nativo (binlog) disponible.", "no",
             "Mejor el feed de cambios: menos datos, más latencia baja y conserva cambios intermedios."),
            ("Hay 3 años de fotos diarias históricas en archivos y quieres reconstruir la historia.", "si",
             "Con una función como origen que devuelve (DataFrame, versión), procesa las fotos en orden."),
            ("La foto de 500 millones de filas llega cada 5 minutos.", "depende",
             "Comparar fotos tan grandes con tanta frecuencia es caro; si el origen puede dar cambios, úsalos."),
        ]),
    },
    11: {
        "accion": ("¿expect, drop o fail?", [
            ("El 3 % de los pedidos llega con el correo mal escrito, pero el pedido es válido y se debe facturar.",
             "si", "expect (solo avisar): la fila sigue y la métrica queda en el event log para seguir la tendencia."),
            ("Un pedido sin id_pedido rompería el MERGE de la capa oro y duplicaría ventas.", "si",
             "expect_or_fail: es mejor detener la actualización que publicar cifras falsas. Se corrige el origen y "
             "se relanza."),
            ("Usas expect_or_fail para filtrar montos negativos que llegan a diario.", "no",
             "Un error que llega todos los días no es excepcional: con fail el pipeline se cae a diario. Usa "
             "expect_or_drop y, si importa, una cuarentena."),
            ("Pones expect_or_drop en una regla que falla en el 40 % de las filas.", "depende",
             "Puede que la regla esté mal o que el origen tenga un problema grave. Descartar en silencio el 40 % "
             "esconde el problema: revisa la tendencia y considera fail o una alerta."),
            ("Quieres que una sola expectativa cubra 12 reglas con nombres distintos.", "si",
             "expect_all / expect_all_or_drop / expect_all_or_fail reciben un diccionario nombre → condición, y "
             "cada regla tiene su propia métrica."),
        ]),
        "cuarentena": ("¿cuarentena o simplemente descartar?", [
            ("Los pedidos rechazados se corrigen a mano y se vuelven a cargar.", "si",
             "Una tabla de cuarentena con la condición inversa (y el motivo) conserva lo descartado para corregirlo."),
            ("Las filas basura (bots, pruebas) no le interesan a nadie.", "no",
             "Con expect_or_drop basta; el event log ya guarda cuántas se descartaron."),
            ("Auditoría exige saber por qué se descartó cada fila.", "si",
             "El event log solo da conteos, no las filas. La cuarentena con una columna de reglas fallidas es la "
             "evidencia por fila."),
            ("Escribes la cuarentena con una condición distinta de la de plata.", "no",
             "Si no es exactamente la inversa, hay filas que se pierden (ni plata ni cuarentena) o se duplican. "
             "Genera las dos a partir del mismo diccionario de reglas."),
        ]),
        "eventlog": ("¿lo busco en el event log?", [
            ("¿Cuántas filas descartó la regla moneda_valida la semana pasada?", "si",
             "Eventos flow_progress: details:flow_progress.data_quality.expectations tiene passed y failed por regla."),
            ("¿Qué filas concretas descartó moneda_valida?", "no",
             "El event log guarda métricas, no filas. Para eso hace falta una cuarentena."),
            ("¿Por qué falló la actualización de anoche?", "si",
             "Filtra level = 'ERROR' (o event_type = 'update_progress' con estado FAILED) y lee message y error."),
            ("¿Quién cambió la configuración del pipeline?", "si",
             "Los eventos user_action registran quién hizo qué (iniciar, cambiar, borrar)."),
            ("Quieres un tablero del costo en dólares de cada pipeline.", "depende",
             "El event log da duración y backlog, pero el costo está en system.billing.usage (Bloque 16)."),
        ]),
        "monitoreo": ("¿cómo vigilo la salud del pipeline?", [
            ("Quieres un aviso si el porcentaje de descartes pasa del 5 %.", "si",
             "Consulta el event log (o una vista sobre él) y crea una alerta de Databricks SQL sobre ese porcentaje."),
            ("Revisas a mano la interfaz del pipeline cada mañana.", "no",
             "No escala. Automatiza con notificaciones del pipeline (fallo) y alertas SQL sobre el event log."),
            ("El pipeline nunca falla pero las ventas de oro bajaron un 30 % sin motivo de negocio.", "depende",
             "Puede ser un aumento de descartes: mira failed_records por regla en el event log antes de culpar al "
             "negocio."),
            ("Necesitas el event log desde otro workspace o con permisos para otro equipo.", "si",
             "Publica el event log como tabla en Unity Catalog (configuración event_log del pipeline) y da permisos "
             "sobre esa tabla."),
        ]),
    },
    12: {
        "copiar_o_federar": ("¿copiar con Lakeflow Connect o consultar con Federation?", [
            ("Un analista necesita cruzar una vez una tabla de PostgreSQL con datos del lakehouse para un informe "
             "puntual.", "si", "Federation: consultas sin copiar nada ni construir un pipeline."),
            ("Un tablero consulta cada minuto 200 millones de filas de SQL Server de producción.", "no",
             "Federation cargaría la base operativa en cada consulta. Copia con un conector CDC (o materializa "
             "con una vista materializada) y consulta la copia."),
            ("Hay que conservar la historia de cambios (SCD 2) de los clientes del ERP.", "si",
             "Lakeflow Connect con un conector CDC: la base de origen no guarda historia y Federation solo ve el "
             "estado actual."),
            ("Quieres una prueba de concepto antes de decidir si vale la pena ingerir una tabla.", "si",
             "Federation es ideal para explorar: si la tabla resulta útil y muy consultada, luego se ingiere."),
            ("Un proceso nocturno necesita una foto diaria de una tabla de Snowflake de 5 000 filas.", "depende",
             "Una vista materializada sobre el catálogo foráneo con refresco programado es lo más sencillo; no "
             "hace falta un conector CDC para una tabla pequeña."),
        ]),
        "conector": ("¿conector CDC o basado en consultas?", [
            ("El DBA no permite activar CDC ni dar acceso al binlog, pero la tabla tiene una columna "
             "actualizado_en fiable.", "si", "Conector basado en consultas con actualizado_en como cursor: no "
                                             "necesita CDC ni gateway."),
            ("La tabla se borra físicamente con frecuencia y necesitas reflejar los borrados.", "no",
             "Un conector por cursor no ve los borrados físicos (salvo configuración especial). Usa CDC, o pide "
             "borrados lógicos con una columna de baja."),
            ("Auditoría quiere cada estado intermedio de un pedido, aunque cambie tres veces en una hora.", "no",
             "Por cursor solo ves el estado en el momento de cada ejecución. El CDC lee cada cambio del log."),
            ("Una tabla de 2 TB de SQL Server con cambios constantes alimenta reportes casi en tiempo real.", "si",
             "Conector CDC: el gateway lee el log continuamente con poca carga para la base."),
            ("El presupuesto es muy ajustado y basta con datos de ayer.", "depende",
             "El gateway corre siempre en cómputo clásico y cuesta aunque no haya cambios. Una carga diaria por "
             "cursor puede bastar si no hay borrados físicos."),
        ]),
        "permisos": ("¿qué permiso hace falta?", [
            ("Un ingeniero debe crear la conexión a la base de PostgreSQL de finanzas.", "si",
             "CREATE CONNECTION sobre el metastore (lo da un administrador)."),
            ("Un analista debe consultar el catálogo foráneo ya creado.", "si",
             "USE CATALOG, USE SCHEMA y SELECT sobre el catálogo foráneo; no necesita nada sobre la conexión."),
            ("Pones el usuario y la contraseña de la base en OPTIONS (password 'Secreta123').", "no",
             "Usa secret('scope', 'clave'): la contraseña no debe quedar en el código ni en el historial."),
            ("Le das al analista la propiedad de la conexión para que pueda consultar.", "no",
             "Excesivo: el dueño de la conexión puede crear catálogos y cambiar credenciales. Mínimo privilegio."),
            ("Otro equipo crea un catálogo foráneo con tu conexión.", "depende",
             "Necesita CREATE FOREIGN CATALOG sobre la conexión (o ser su dueño) y CREATE CATALOG en el metastore."),
        ]),
    },
    13: {
        "compartir": ("¿compartir con OpenSharing?", [
            ("Un distribuidor con su propio Databricks necesita las ventas de su región cada día.", "si",
             "Share con la tabla filtrada por partición (o una vista) y un receptor Databricks-to-Databricks: sin "
             "copias ni archivos que mantener."),
            ("Un socio necesita los datos en Power BI y no tiene Databricks.", "si",
             "Databricks-to-Open: el socio se conecta con OIDC o un token y lee con su herramienta."),
            ("Exportas cada noche un CSV a un bucket compartido para el socio.", "no",
             "Copias, credenciales del bucket y archivos desactualizados. OpenSharing comparte sin copiar y con "
             "auditoría."),
            ("Dos empresas quieren saber cuántos clientes tienen en común sin enseñarse sus listas.", "no",
             "Un share expone los datos al receptor. Para cruzar sin ver los datos del otro, usa una clean room."),
            ("El receptor está en otra región de la nube y lee 5 TB al día.", "depende",
             "Habrá costos de egress. Considera replicar a su región (o compartir desde R2) y que lea la copia."),
        ]),
        "historia": ("¿compartir WITH HISTORY o con filtros?", [
            ("El receptor quiere leer la tabla compartida en streaming e incrementalmente.", "si",
             "WITH HISTORY: habilita streaming, viaje en el tiempo y el CDF del lado del receptor."),
            ("Cada distribuidor solo debe ver su región y no quieres un share por distribuidor.", "si",
             "PARTITION (region = CURRENT_RECIPIENT().region) con una propiedad en cada receptor: un solo share."),
            ("La tabla tiene una columna de margen que el receptor no debe ver.", "si",
             "Comparte una vista con solo las columnas permitidas (o una vista dinámica)."),
            ("Compartes una tabla con un filtro de filas de Unity Catalog esperando que el receptor lo herede.",
             "no", "No se pueden compartir tablas con filtros de filas o máscaras: comparte una vista que haga el filtro."),
        ]),
        "clean_room": ("¿clean room?", [
            ("Una tienda y un banco quieren medir la superposición de clientes por segmento.", "si",
             "Clean room: un notebook aprobado por ambos cruza los hashes y devuelve solo agregados."),
            ("Uno de los colaboradores no usa Databricks.", "no",
             "Todos los colaboradores de una clean room deben estar en Databricks."),
            ("El notebook devuelve la lista de correos en común.", "no",
             "Las salidas deben ser agregadas (y con un mínimo de filas por grupo); si no, se filtran datos "
             "personales. Por eso cada colaborador revisa y aprueba el notebook."),
            ("Quieres sumar a un undécimo socio.", "no",
             "Una clean room admite hasta 10 colaboradores y no acepta nuevos después de crearse."),
            ("Un proveedor quiere ofrecer el mismo análisis a muchos clientes sin aprobar cada uno.", "depende",
             "Las clean rooms empaquetadas (proveedor-consumidor) cambian el modelo de aprobación de todos."),
        ]),
    },
    14: {
        "control_flujo": ("¿qué control de flujo?", [
            ("Si la validación no encuentra filas, no hay que procesar y sí avisar.", "si",
             "Tarea If/else (condition_task) sobre un task value de la validación y dos ramas con outcome true/false."),
            ("Hay que procesar 40 países con el mismo notebook, con un parámetro distinto.", "si",
             "For each con la lista de países como entrada y una concurrencia razonable, en lugar de 40 tareas."),
            ("Una tarea de limpieza debe correr aunque fallen las anteriores.", "si",
             "Run if = ALL_DONE (o AT_LEAST_ONE_FAILED si solo debe correr cuando algo falle)."),
            ("Pones ALL_DONE en la tarea que publica el informe a gerencia.", "no",
             "Publicaría aunque los datos estén incompletos. Déjala en ALL_SUCCESS."),
            ("Quieres anidar un For each dentro de otro For each.", "no",
             "No se anidan directamente: la tarea interna de un For each puede ser una tarea Run job que llame a "
             "otro job con su propio For each."),
        ]),
        "reintentos": ("¿reintentar, ponerle timeout o reparar?", [
            ("La API del proveedor de tipos de cambio falla 1 de cada 50 llamadas por un rato.", "si",
             "Reintentos con intervalo (max_retries, min_retry_interval_millis): es un fallo transitorio."),
            ("Una tarea falla siempre por un error de sintaxis y tiene 5 reintentos.", "no",
             "Los reintentos solo retrasan el error y gastan cómputo. Corrige el código y repara la ejecución."),
            ("La tarea 7 de 10 falló tras 3 horas; las 6 primeras están bien.", "si",
             "Repair run: solo vuelve a ejecutar la fallida y sus dependientes, con los task values de las demás."),
            ("Una tarea a veces se queda colgada 8 horas y bloquea la siguiente ejecución.", "si",
             "timeout_seconds en la tarea (y retry_on_timeout si tiene sentido), más una regla de salud de duración."),
            ("Quieres reparar cambiando un parámetro solo para esta ejecución.", "si",
             "Repair admite parameter overrides sin cambiar la definición del job."),
        ]),
        "computo": ("¿qué cómputo para la tarea?", [
            ("Un job nocturno por lotes sin prisa por empezar.", "si",
             "Serverless en modo STANDARD: arranca en minutos, pero usa menos DBU."),
            ("Un job disparado por la llegada de archivos que debe terminar en minutos.", "si",
             "Serverless PERFORMANCE_OPTIMIZED (el modo por defecto): arranca en menos de un minuto."),
            ("Ejecutas el job de producción en el cluster all-purpose del equipo.", "no",
             "Más caro y compartido. Usa serverless o un job cluster que se crea y se destruye con la ejecución."),
            ("Una tarea necesita una librería nativa y una versión de Spark concreta que serverless no ofrece.",
             "si", "Un job cluster clásico con la versión del runtime y las librerías necesarias."),
            ("El notebook carga en pandas un archivo grande en el driver y se queda sin memoria.", "depende",
             "La memoria alta de serverless sube la memoria del REPL. Pero lo mejor suele ser procesar con Spark en "
             "lugar de pandas."),
        ]),
    },
    15: {
        "herramienta": ("¿interfaz, API o tablas de sistema?", [
            ("Quieres ver de un vistazo qué tarea de un job falla más a menudo este mes.", "si",
             "La vista de matriz de la página del job muestra el estado de cada tarea en cada ejecución."),
            ("Un script de guardia debe revisar cada mañana las ejecuciones fallidas de 300 jobs.", "si",
             "Jobs API (runs/list con paginación, runs/get-output) o el SDK; o mejor una consulta a "
             "system.lakeflow (Bloque 16)."),
            ("Llamas a runs/list una vez y asumes que tienes todas las ejecuciones.", "no",
             "La API pagina (has_more, next_page_token). Recorre todas las páginas o usa el SDK, que pagina solo."),
            ("Necesitas el mensaje de error de la tarea que falló.", "si",
             "runs/get para el run_id de la tarea y runs/get-output para error y error_trace."),
            ("Quieres el costo en dólares de cada ejecución.", "no",
             "La API de Jobs no da costos: usa system.billing.usage con list_prices (Bloque 16)."),
        ]),
        "alertas": ("¿cómo configuro la alerta?", [
            ("Avisar si la tasa de fallos de los jobs de las últimas 24 h supera el 10 %.", "si",
             "Alerta SQL sobre una consulta a las tablas de sistema, condición > 0.10, programada cada hora."),
            ("La consulta de la alerta a veces no devuelve filas porque no hubo ejecuciones.", "depende",
             "Elige el estado para resultado vacío: OK si no correr es normal, TRIGGERED si debería haber corrido."),
            ("El equipo recibe 24 correos al día por la misma alerta disparada.", "no",
             "Sin renotificación solo se avisa al cambiar de estado; usa la frecuencia de notificación con cuidado."),
            ("Quieres saber cuándo se resolvió el problema.", "si",
             "Activa la notificación al volver a OK."),
            ("Una alerta debe decidir si un job publica o no el informe.", "si",
             "Una tarea SQL alert dentro del job permite ramificar según el resultado de la alerta."),
        ]),
        "calidad": ("¿qué monitoreo de calidad?", [
            ("Quieres saber si alguna de las 400 tablas de un esquema dejó de actualizarse.", "si",
             "Anomaly detection a nivel de esquema: aprende la frecuencia de cada tabla y marca las atrasadas "
             "(freshness) o con pocas filas (completeness)."),
            ("Quieres la evolución diaria de nulos y la media de una columna crítica.", "si",
             "Data profiling con perfil TimeSeries: tablas de métricas de perfil y de deriva y un tablero."),
            ("Pones un perfil de data profiling en cada una de las 400 tablas para vigilar su frescura.", "no",
             "Caro e innecesario: la frescura y completitud las vigila anomaly detection por esquema."),
            ("Una regla de negocio exacta (monto > 0) debe impedir que entren filas malas.", "no",
             "Eso no es monitoreo: es una expectation en el pipeline (Bloque 11) o una restricción CHECK."),
        ]),
    },
    16: {
        "costo": ("¿cómo calculo el costo?", [
            ("Quieres el costo en dólares de cada job del mes.", "si",
             "usage × list_prices por sku_name, cloud y la vigencia del precio (usage_end_time entre "
             "price_start_time y price_end_time), agrupado por usage_metadata.job_id."),
            ("Unes usage con list_prices solo por sku_name.", "no",
             "Si el precio cambió en el mes, cada fila de uso se duplica con los dos precios. Une también por la "
             "vigencia del precio."),
            ("Finanzas quiere el gasto por equipo y la mitad de los recursos no tiene etiquetas.", "depende",
             "custom_tags reparte lo etiquetado; lo demás queda sin asignar. Obliga etiquetas con políticas de "
             "cómputo y presupuestos, y reporta el gasto sin etiqueta."),
            ("Quieres el nombre actual de cada job junto a su costo.", "si",
             "lakeflow.jobs guarda una fila por cambio: toma la más reciente por job (row_number o QUALIFY)."),
            ("Esperas ver el gasto de hace 10 minutos.", "no",
             "Las tablas del sistema no son tiempo real: se actualizan con horas de retraso."),
        ]),
        "auditoria": ("¿lo encuentro en las tablas del sistema?", [
            ("¿Quién intentó leer la tabla de salarios sin permiso esta semana?", "si",
             "system.access.audit: service_name = 'unityCatalog', request_params con la tabla y "
             "response.status_code = 403."),
            ("¿Qué tablas se verían afectadas si cambio la columna id de plata.clientes?", "si",
             "system.access.table_lineage (y column_lineage): recorre los destinos aguas abajo."),
            ("¿Qué consultas leyeron más datos en el warehouse?", "si",
             "system.query.history: read_bytes, total_duration_ms, executed_by y statement_text."),
            ("¿Cuál es el contenido de las filas que leyó un usuario?", "no",
             "La auditoría registra acciones y parámetros, nunca los datos leídos."),
            ("Necesitas auditoría de hace dos años.", "depende",
             "La auditoría se guarda 395 días (unos 13 meses): para más, copia periódicamente lo que necesites a tus propias tablas."),
        ]),
        "permisos": ("¿quién puede consultarlas?", [
            ("Un analista de FinOps necesita consultar billing.usage.", "si",
             "Un usuario que sea admin de la cuenta y del metastore le da USE CATALOG system, USE SCHEMA billing y "
             "SELECT sobre las tablas que necesita."),
            ("Das SELECT sobre todo el catálogo system a todos los usuarios.", "no",
             "access.audit y query.history contienen información sensible (IP, sentencias). Da solo lo necesario."),
            ("Quieres que cada equipo vea solo el costo de sus jobs.", "si",
             "Una vista sobre usage filtrada por etiqueta o por usuario (o una vista dinámica) y permisos sobre la vista."),
            ("Intentas hacer DELETE en system.billing.usage para limpiar pruebas.", "no",
             "Las tablas del sistema son de solo lectura."),
        ]),
    },
    17: {
        "particionar": ("¿particionar, liquid clustering o nada?", [
            ("Una tabla nueva de 50 GB que se filtra por cliente y por fecha.", "si",
             "Liquid clustering CLUSTER BY (id_cliente, fecha): sin elegir granularidad ni sufrir particiones "
             "pequeñas, y se pueden cambiar las claves."),
            ("Particionas por id_cliente una tabla con 2 millones de clientes.", "no",
             "Millones de particiones diminutas: el log y el listado de archivos se vuelven lentos. Alta "
             "cardinalidad → clustering."),
            ("Una tabla de 300 MB.", "no",
             "No la particiones: sería todo archivos pequeños. Con uno o pocos archivos ya se lee entera rápido."),
            ("Una tabla de 80 TB que se borra por mes completo por retención legal.", "depende",
             "Particionar por mes (particiones de más de 1 GB) facilita borrar y aislar; el clustering también "
             "funciona y hoy es lo recomendado salvo que necesites ese aislamiento."),
            ("No sabes qué columnas se filtrarán y la tabla es gestionada en Unity Catalog.", "si",
             "CLUSTER BY AUTO: la optimización predictiva elige las claves según las consultas reales."),
        ]),
        "mantenimiento": ("¿qué mantenimiento hace falta?", [
            ("Una tabla gestionada con la optimización predictiva activada.", "no",
             "Databricks ejecuta OPTIMIZE, VACUUM y ANALYZE cuando conviene; no programes jobs de mantenimiento."),
            ("Un streaming escribe cada minuto y la tabla tiene 80 000 archivos de 100 KB.", "si",
             "Compactar con OPTIMIZE (y activar optimized writes / auto compaction o la optimización predictiva)."),
            ("Haces OPTIMIZE ZORDER BY todas las noches sobre una tabla de 20 TB.", "depende",
             "ZORDER reescribe todo lo que toca y no es incremental. Migrar a liquid clustering hace el "
             "OPTIMIZE incremental."),
            ("Cambiaste las claves de clustering y quieres que los datos viejos se reorganicen ya.", "si",
             "OPTIMIZE ... FULL reagrupa todos los datos con las claves nuevas (sin FULL, solo los datos nuevos)."),
            ("Muchos DELETE pequeños en una tabla de 5 TB.", "si",
             "Deletion vectors: marcan filas borradas sin reescribir archivos; REORG ... APPLY (PURGE) o la "
             "optimización predictiva los limpian luego."),
        ]),
        "propiedades": ("¿toco esta propiedad?", [
            ("Las consultas filtran por la columna 40 y data skipping no funciona.", "si",
             "Las estadísticas se recogen de las primeras 32 columnas: usa delta.dataSkippingStatsColumns (o "
             "reordena) para incluirla."),
            ("Activas UniForm para que Snowflake lea la tabla como Iceberg.", "si",
             "delta.universalFormat.enabledFormats = 'iceberg' genera metadatos Iceberg sin copiar datos."),
            ("Subes delta.minReaderVersion para usar una función nueva sin revisar los lectores.", "no",
             "Las table features cambian el protocolo: lectores antiguos o externos pueden dejar de leer la tabla."),
            ("Fijas delta.targetFileSize = 1 MB para que los archivos sean pequeños y rápidos.", "no",
             "Archivos tan pequeños empeoran todo. Deja el tamaño automático salvo un motivo medido."),
        ]),
    },
    18: {
        "joins": ("¿qué estrategia de join conviene?", [
            ("Unes 2 000 millones de ventas con una tabla de 5 000 tiendas (2 MB).", "si",
             "Broadcast: la tabla pequeña se copia a cada ejecutor y la grande no se mueve (sin shuffle). Spark lo "
             "hace solo por debajo de autoBroadcastJoinThreshold; si no, pista BROADCAST."),
            ("Fuerzas BROADCAST sobre una tabla de clientes de 40 GB.", "no",
             "El driver y cada ejecutor tendrían que guardarla entera: errores de memoria. Para dos tablas grandes, "
             "sort-merge join."),
            ("Unes dos tablas de 2 TB por id_pedido.", "si",
             "Sort-merge join (el de por defecto para tablas grandes): shuffle de ambas por la clave. Si se repite a "
             "diario, clustering por la clave reduce lo que se lee."),
            ("Un join tarda horas y en la Spark UI una tarea tarda 50 veces más que la mediana.", "depende",
             "Es sesgo (skew). Con AQE el skew join parte la partición grande solo; si no basta, filtra la clave "
             "caliente aparte o usa salting."),
            ("La tabla pequeña es pequeña solo después de un filtro.", "si",
             "AQE ve el tamaño real en tiempo de ejecución y cambia sort-merge por broadcast sin que hagas nada."),
        ]),
        "cache": ("¿qué caché usar?", [
            ("Varios usuarios leen las mismas tablas Delta en un SQL warehouse.", "si",
             "La caché de disco (disk cache) guarda copias locales de los archivos Parquet de forma automática y se "
             "invalida sola cuando la tabla cambia."),
            ("df.cache() de un DataFrame que solo usas una vez.", "no",
             "Cachear cuesta memoria y tiempo de materializar; solo compensa si se reutiliza varias veces en la "
             "misma sesión."),
            ("Un notebook de exploración reutiliza 10 veces el mismo DataFrame filtrado en un cluster clásico.", "si",
             "df.cache() (o persist) evita recalcularlo; libera con unpersist() al terminar."),
            ("Usas cache() en serverless.", "no",
             "Serverless no admite cachear DataFrames; confía en la caché de disco y en la caché de resultados."),
            ("Cacheas una tabla que otro job actualiza cada 5 minutos.", "depende",
             "La caché de Spark no ve los cambios: leerías datos viejos. La caché de disco sí se invalida; para "
             "datos que cambian, mejor no cachear con Spark."),
        ]),
        "diagnostico": ("síntoma → causa → solución", [
            ("Query Profile: se leen 12 000 archivos de 12 000 con un filtro por fecha.", "si",
             "No hay pruning: organiza la tabla (liquid clustering por fecha) o revisa que la columna tenga "
             "estadísticas."),
            ("Spark UI: 'Spill (Disk)' de cientos de GB en una etapa de agregación.", "si",
             "Las particiones no caben en memoria: más particiones de shuffle (o AQE), nodos con más memoria, o "
             "reducir datos antes del shuffle."),
            ("El job es lento y subes el número de workers sin mirar nada.", "no",
             "Primero diagnostica: si el problema es sesgo o falta de pruning, más workers no ayudan y cuestan más."),
            ("Una consulta lenta de ayer en un warehouse: quieres ver cuánto leyó y quién la lanzó.", "si",
             "system.query.history (o el historial de consultas): read_bytes, total_duration_ms, executed_by."),
            ("Miles de tareas de pocos milisegundos en cada etapa.", "depende",
             "Demasiadas particiones o archivos pequeños: AQE coalesce, menos particiones de shuffle u OPTIMIZE de "
             "la tabla."),
        ]),
    },
    19: {
        "que_probar": ("¿merece una prueba unitaria?", [
            ("Una función que deduplica, filtra y normaliza pedidos.", "si",
             "Es lógica de negocio pura: con un DataFrame pequeño de entrada y otro esperado se prueba en segundos."),
            ("Un spark.read.table seguido de un write.saveAsTable sin lógica.", "no",
             "No hay lógica propia que probar: eso lo cubre una prueba de integración (o nada)."),
            ("Una UDF que calcula el dígito de verificación de un NIT.", "si",
             "Lógica con casos límite (vacíos, letras, longitudes): pytest.mark.parametrize con muchos casos."),
            ("Un notebook de 600 líneas con lógica mezclada con lecturas y escrituras.", "depende",
             "Así no se puede probar: primero extrae la lógica a funciones (DataFrame entra, DataFrame sale) en un "
             "archivo .py y prueba esas funciones."),
            ("El cálculo de un KPI que el área de finanzas reporta a la junta.", "si",
             "Cuanto más caro es un error, más vale la prueba: casos normales, vacíos, nulos y duplicados."),
        ]),
        "tipo_prueba": ("¿prueba unitaria, de integración o expectativa?", [
            ("Comprobar que limpiar_pedidos quita montos negativos.", "si",
             "Prueba unitaria: datos inventados en memoria, sin tablas, en el CI antes de desplegar."),
            ("Comprobar que el job completo escribe la tabla de oro con el esquema correcto.", "si",
             "Prueba de integración: ejecuta el pipeline sobre un esquema de pruebas con datos pequeños y verifica "
             "la tabla resultante."),
            ("Rechazar en producción filas con email nulo que llegan de un proveedor.", "no",
             "Eso no es una prueba de código: es calidad de datos en ejecución → expectativas del pipeline."),
            ("Probar el código contra un cluster real desde tu IDE.", "si",
             "Databricks Connect: pytest local con DatabricksSession, ejecutando en el cómputo remoto."),
            ("Una prueba unitaria que lee la tabla de producción.", "no",
             "Lenta, frágil y cambia cada día: las pruebas unitarias crean sus propios datos."),
        ]),
        "comparar": ("¿qué opción de assertDataFrameEqual?", [
            ("El resultado de un groupBy sale en distinto orden en cada ejecución.", "si",
             "checkRowOrder=False (por defecto): compara sin importar el orden."),
            ("El total calculado es 100.00000001 y el esperado 100.0.", "si",
             "Tolerancia rtol/atol (por defecto 1e-5 y 1e-8): los decimales de coma flotante no rompen la prueba."),
            ("Pruebas un orderBy y el orden importa.", "si", "checkRowOrder=True."),
            ("La columna sale nullable=True y tu esquema esperado dice False.", "depende",
             "ignoreNullable=True es el valor por defecto; ponlo en False solo si la nulabilidad es parte del contrato."),
            ("Comparas solo df.count() del resultado con el esperado.", "no",
             "Contar no detecta valores mal calculados: compara el contenido con assertDataFrameEqual."),
        ]),
    },
    20: {
        "donde_codigo": ("¿módulo en el repo, wheel o %run?", [
            ("Funciones de limpieza que usan tres notebooks del mismo repositorio.", "si",
             "Módulo .py en el Git folder (o en src/ del bundle) importado con import: versionado con el código y "
             "testeable."),
            ("Una librería interna que usan diez equipos con repos distintos.", "si",
             "Empaquétala como wheel con versión, publícala en un repositorio privado o en un volumen de Unity "
             "Catalog e instálala con la versión fijada."),
            ("Reutilizar funciones con %run ./utilidades en todos los notebooks.", "depende",
             "Funciona para notebooks sueltos, pero mete todo en el espacio global y no se puede probar ni "
             "versionar bien; para código de producción, módulos e import."),
            ("Copiar y pegar la misma función en cada notebook.", "no",
             "Cada copia diverge con el tiempo; un error se corrige en un sitio y sigue en los demás."),
            ("Guardar el wheel en la raíz de DBFS.", "no",
             "DBFS para librerías está obsoleto (deshabilitado por defecto desde DBR 15.1): usa volúmenes o "
             "archivos del workspace."),
        ]),
        "instalar": ("¿dónde instalar la dependencia?", [
            ("Un notebook en serverless necesita una librería de PyPI.", "si",
             "Panel Environment → Dependencies (o %pip install en el notebook). Fija la versión del entorno para "
             "que el job sea repetible."),
            ("Todos los notebooks de un cluster compartido necesitan la misma versión.", "si",
             "Librería del cómputo (compute-scoped), instalada desde un volumen o PyPI con versión fijada."),
            ("Un notebook necesita otra versión distinta de la del cluster.", "si",
             "%pip install en el notebook: tiene más precedencia que la librería del cómputo y solo afecta a esa "
             "sesión."),
            ("Instalar pyspark con %pip en serverless para tener otra versión.", "no",
             "Nunca instales pyspark ni librerías que dependan de él: rompe la sesión. Usa la versión del runtime."),
            ("Usar un init script para instalar librerías de Python.", "depende",
             "Funciona en clásico, pero Databricks no lo recomienda (la precedencia es impredecible) y serverless "
             "no los admite: prefiere librerías del cómputo o del entorno."),
        ]),
        "conflictos": ("¿cómo resolver el conflicto?", [
            ("Tras %pip install, el import sigue usando la versión antigua.", "si",
             "Reinicia Python con dbutils.library.restartPython() para que se carguen los módulos nuevos."),
            ("Dos librerías piden pandas<2 y pandas>=2.1.", "no",
             "No hay versión que cumpla ambas: no existe solución con esas versiones. Cambia la versión de una de las "
             "dos librerías o sepáralas en tareas con entornos distintos."),
            ("Un job empezó a fallar sin cambios de código tras una nueva versión de una dependencia.", "si",
             "Fija versiones (==) o un archivo de requisitos bloqueado, y fija también la versión del entorno "
             "serverless o del runtime."),
            ("Cambiaste tu wheel sin subir la versión y el job sigue usando el código viejo.", "si",
             "Sube la versión (0.1.0 → 0.1.1): los entornos se guardan en caché y la misma versión no se "
             "reinstala."),
            ("Una librería con extensiones en C funciona en tu portátil y falla en serverless.", "depende",
             "La arquitectura del cómputo (x86_64 o aarch64) no está garantizada: usa wheels de Python puro o "
             "variantes por plataforma."),
        ]),
    },
    21: {
        "herramienta": ("¿bundle, CLI, REST API o interfaz?", [
            ("Desplegar dos jobs y un pipeline en dev, staging y prod con la misma definición.", "si",
             "Un bundle: databricks.yml con targets; la misma configuración en Git, distinta por entorno."),
            ("Lanzar un job ya desplegado desde un orquestador externo (Airflow, otro sistema).", "si",
             "REST API (POST /api/2.2/jobs/run-now) o el SDK; el bundle no es para disparar ejecuciones externas."),
            ("Crear a mano en la interfaz el job de producción y editarlo allí.", "no",
             "Sin historia en Git ni revisión: el siguiente despliegue o un error humano lo cambia. Si ya existe, "
             "tráelo al bundle con bundle generate job y deployment bind."),
            ("Un script de CI que despliega el bundle tras aprobar un pull request.", "si",
             "databricks bundle validate + deploy -t prod con un service principal; la CLI es lo que ejecuta el CI."),
            ("Probar rápido un cambio en tu notebook de desarrollo.", "depende",
             "Puedes editarlo en tu Git folder; para probar el job completo, bundle deploy -t dev (modo development, "
             "con prefijo y programaciones en pausa)."),
        ]),
        "modo": ("¿development o production?", [
            ("Cada ingeniero despliega su copia del job para probar sin pisar a los demás.", "si",
             "mode: development: nombres con [dev usuario], programaciones en pausa y carpeta bajo el usuario."),
            ("El target que despliega el CI en el workspace de producción.", "si",
             "mode: production con run_as de un service principal, git.branch: main y permisos explícitos."),
            ("Usar mode: development en el target de producción.", "no",
             "En development las programaciones quedan en pausa y los nombres llevan prefijo: el job de producción "
             "no correría."),
            ("Desplegar a prod desde una rama feature/x.", "no",
             "Con git.branch: main el despliegue falla salvo --force; el control de la rama protege producción."),
            ("Que el job de producción se ejecute como tu usuario personal.", "no",
             "Si te vas de la empresa o cambian tus permisos, el job falla. run_as con un service principal."),
        ]),
        "cicd": ("¿qué hace el pipeline de CI/CD?", [
            ("En cada pull request: pruebas unitarias y bundle validate.", "si",
             "Detecta errores de código y de configuración antes de fusionar."),
            ("Guardar el token personal de un ingeniero como secreto del CI.", "no",
             "Usa un service principal con OAuth (o federación de identidad OIDC): sin tokens personales de larga "
             "duración."),
            ("Al fusionar en main: bundle deploy -t staging, pruebas de integración y luego -t prod.", "si",
             "Promoción por entornos con la misma definición; producción solo recibe lo que pasó staging."),
            ("Mantener un Git folder de producción actualizado a main.", "depende",
             "Con la Repos API (PATCH /api/2.0/repos/{id} con branch) se puede, pero los bundles son la forma "
             "recomendada de desplegar jobs y pipelines."),
            ("Ejecutar bundle destroy al final de cada despliegue a prod.", "no",
             "destroy borra los recursos desplegados: solo para entornos temporales (por ejemplo, uno por PR)."),
        ]),
    },
    22: {
        "privilegios": ("¿qué privilegio conceder?", [
            ("Un analista debe leer todas las tablas del esquema ventas.oro, también las que se creen después.", "si",
             "USE CATALOG en ventas, USE SCHEMA y SELECT en ventas.oro: lo concedido en el esquema se hereda en sus "
             "tablas actuales y futuras."),
            ("Dar ALL PRIVILEGES en el catálogo a todo el equipo de analítica para que no pidan permisos.", "no",
             "Rompe el mínimo privilegio: podrían modificar o borrar. Concede solo lo que necesitan, a un grupo."),
            ("Que todos vean qué tablas existen (para descubrirlas) sin poder leer sus datos.", "si",
             "BROWSE en el catálogo: ven metadatos en el Catalog Explorer y pueden pedir acceso."),
            ("Conceder SELECT a cada persona por separado.", "no",
             "Concede a grupos: altas y bajas se gestionan en el grupo, no en cientos de concesiones."),
            ("El job de producción escribe en ventas.plata.", "depende",
             "Al service principal del job: USE CATALOG, USE SCHEMA, SELECT en las fuentes y MODIFY (y CREATE TABLE "
             "si crea tablas) solo en ese esquema."),
        ]),
        "mecanismo": ("¿vista dinámica, filtro/máscara o política ABAC?", [
            ("Ocultar el email en una tabla concreta excepto para el grupo de soporte.", "si",
             "Máscara de columna en la tabla (ALTER TABLE ... ALTER COLUMN email SET MASK) o una política ABAC si "
             "hay más tablas con emails."),
            ("Cientos de tablas con columnas de PII que cambian cada mes.", "si",
             "ABAC: etiqueta las columnas con governed tags (pii) y una política en el catálogo las enmascara a "
             "todas, incluidas las tablas nuevas."),
            ("Copiar la tabla filtrada para cada región.", "no",
             "Duplica datos y permisos: un filtro de filas (o una política) da a cada usuario solo su región sobre "
             "la misma tabla."),
            ("Una vista que combina tablas y debe mostrar datos distintos por grupo.", "si",
             "Vista dinámica con is_account_group_member() / current_user(): la lógica vive en la vista."),
            ("Un filtro manual en la tabla y además una política ABAC de filtro sobre la misma tabla.", "no",
             "Un filtro o máscara aplicados a mano entran en conflicto con los de ABAC en el mismo objetivo: elige uno."),
        ]),
        "abac": ("¿cómo diseñar la política ABAC?", [
            ("Enmascarar todas las columnas etiquetadas pii = email en el catálogo.", "si",
             "CREATE POLICY ... ON CATALOG ... COLUMN MASK ... MATCH COLUMNS has_tag_value('pii','email') AS c ON "
             "COLUMN c: una sola política para todo el catálogo."),
            ("Dos políticas distintas que enmascaran la misma columna para el mismo usuario.", "no",
             "Solo puede resolverse una máscara distinta por columna y usuario: la consulta falla con MULTIPLE_MASKS."),
            ("El equipo de cumplimiento debe ver los datos reales.", "si",
             "Inclúyelo en EXCEPT de las políticas: es la forma de quedar exento (ser dueño o admin no exime)."),
            ("Crear una política sin permisos sobre el esquema.", "no",
             "Hace falta MANAGE sobre el objeto (o ser su dueño) y EXECUTE sobre la función."),
            ("Etiquetar la tabla con sensibilidad = alta y filtrar solo esas tablas.", "si",
             "WHEN has_tag_value('sensibilidad','alta'): la condición de tabla también ve las etiquetas heredadas del "
             "catálogo o esquema."),
        ]),
    },
    23: {
        "tecnica": ("¿qué técnica de privacidad?", [
            ("Unir datos de ventas y soporte por cliente sin que los analistas vean la cédula.", "si",
             "Seudonimizar con hash con sal (o token): el mismo cliente tiene el mismo seudónimo en ambas tablas y "
             "se puede unir."),
            ("Hash SHA-256 de la cédula sin sal.", "no",
             "Las cédulas son pocos millones de valores: se calcula el hash de todas y se revierte por diccionario. "
             "Usa una sal secreta."),
            ("Soporte necesita, en casos justificados, recuperar el email real del cliente.", "si",
             "Tokenización con bóveda: el token se puede revertir solo con acceso a la tabla de correspondencias."),
            ("Publicar un conjunto de datos abierto sobre salud.", "depende",
             "Seudonimizar no basta (sigue siendo dato personal): suprime identificadores, generaliza edad y "
             "código postal y comprueba k-anonimato."),
            ("Guardar la sal del hash en el código del notebook.", "no",
             "Quien vea el código puede revertir los seudónimos: guárdala en un secreto (dbutils.secrets)."),
        ]),
        "deteccion": ("¿cómo detectar la PII?", [
            ("Emails y teléfonos con formato fijo en una columna de texto libre.", "si",
             "Reglas (expresiones regulares): baratas, deterministas y sirven en lotes y streaming."),
            ("Nombres de personas y direcciones en comentarios libres.", "si",
             "Las reglas fallan con nombres: ai_mask (o un modelo) reconoce entidades en lenguaje natural."),
            ("Descubrir qué columnas de 3 000 tablas tienen datos sensibles.", "si",
             "Clasificación de datos de Unity Catalog: escanea y etiqueta con class.* de forma incremental."),
            ("Confiar en que nadie escribirá datos personales en el campo 'comentario'.", "no",
             "Siempre acaban llegando: detecta y enmascara en la ingesta."),
            ("Enmascarar con una regex de 7-10 dígitos sin más contexto.", "depende",
             "Atrapa cédulas, pero también números de pedido: ordena los patrones de más a menos específico y "
             "revisa falsos positivos."),
        ]),
        "olvido": ("¿qué hacer con el derecho al olvido?", [
            ("Un cliente pide que se borren sus datos de una tabla Delta.", "si",
             "DELETE y después VACUUM cuando pase la retención: hasta entonces los datos siguen en versiones "
             "anteriores (time travel)."),
            ("Hacer DELETE y considerar el trabajo terminado.", "no",
             "Los archivos antiguos siguen ahí hasta el VACUUM; con deletion vectors, hasta reescribirlos (REORG ... "
             "APPLY (PURGE))."),
            ("La tabla tiene Change Data Feed activado.", "depende",
             "Los cambios (con los valores borrados) quedan en el CDF hasta que la retención y el VACUUM los eliminen."),
            ("Guardar los datos personales separados en una tabla de identidad, y el resto con un seudónimo.", "si",
             "Borrar al cliente es borrar una fila de la tabla de identidad (o su token): el resto queda anónimo."),
            ("Bajar la retención a 0 horas para borrar todo ya.", "no",
             "Rompe lectores y streams en curso; usa la retención configurada y planifica el VACUUM."),
        ]),
    },
    24: {
        "modelo": ("¿cómo modelar los datos de consumo?", [
            ("Analistas de negocio que filtran ventas por cliente, producto y fecha en un tablero.", "si",
             "Esquema en estrella: un hecho en el centro, dimensiones desnormalizadas alrededor; joins simples y "
             "consultas fáciles para BI y Genie."),
            ("Guardar el costo de envío del pedido en cada línea del hecho de ventas.", "no",
             "Mezcla granos: al sumar por línea se cuenta el envío varias veces. Ponlo en un hecho de grano pedido "
             "(o reparte el envío entre las líneas)."),
            ("Normalizar la dimensión producto en producto → subcategoría → categoría (copo de nieve).", "depende",
             "Ahorra algo de espacio, pero añade joins. En el lakehouse suele preferirse la estrella; usa copo de "
             "nieve solo si una jerarquía grande se comparte entre muchas dimensiones."),
            ("Una sola tabla ancha (One Big Table) para un caso de uso de ciencia de datos concreto.", "si",
             "Válido en oro para un consumo concreto; puede construirse a partir de la estrella como vista "
             "materializada."),
            ("Declarar el grano del hecho antes de elegir sus columnas.", "si",
             "Es el primer paso de Kimball: 'una fila = una línea de pedido'. Todas las medidas y claves deben "
             "respetar ese grano."),
        ]),
        "claves": ("¿qué claves y restricciones usar?", [
            ("La dimensión cliente se alimenta de dos CRM con identificadores que pueden chocar.", "si",
             "Clave sustituta (BIGINT GENERATED ALWAYS AS IDENTITY) independiente de los sistemas de origen; la "
             "clave natural queda como atributo."),
            ("Confiar en que la PRIMARY KEY impedirá insertar duplicados.", "no",
             "En Databricks las PK y FK son informativas: no se validan. Comprueba la unicidad en el pipeline "
             "(MERGE, expectations)."),
            ("Declarar la PK con RELY en una dimensión que el pipeline garantiza única.", "si",
             "RELY permite al optimizador reescribir consultas (por ejemplo, eliminar joins innecesarios). Si la "
             "restricción no se cumple, los resultados pueden ser incorrectos."),
            ("Llega una venta de un cliente que todavía no existe en la dimensión.", "si",
             "Asígnala al miembro 'Desconocido' (sk = -1) o crea un miembro provisional; nunca la descartes en "
             "silencio ni dejes la FK en NULL."),
            ("Esperar que los valores IDENTITY sean consecutivos y sin huecos.", "no",
             "Son únicos y crecientes, pero pueden tener huecos; además IDENTITY impide escrituras concurrentes "
             "sobre la tabla."),
        ]),
        "consumo": ("¿vista, vista materializada o metric view?", [
            ("Un agregado diario costoso que leen muchos tableros.", "si",
             "Vista materializada: se precalcula y se refresca (programado, TRIGGER ON UPDATE o REFRESH), "
             "incrementalmente cuando es posible."),
            ("Margen % que se consulta por ciudad, por mes o por categoría según el usuario.", "si",
             "Metric view: la medida SUM(margen)/SUM(ingresos) se reagrega correctamente al nivel que pida cada "
             "consulta con MEASURE()."),
            ("Promediar los porcentajes de margen ya calculados por mes y categoría para obtener el total.", "no",
             "El promedio de ratios no es el ratio total: hay que reagregar numerador y denominador."),
            ("Una lógica sencilla que debe reflejar siempre los datos al instante.", "depende",
             "Una vista normal no se queda desactualizada pero calcula en cada consulta; una vista materializada "
             "es rápida pero tan fresca como su último refresco."),
            ("Hacer OPTIMIZE y VACUUM manuales sobre una vista materializada.", "no",
             "No están soportados: el mantenimiento de las vistas materializadas es automático."),
        ]),
    },
}


def casos_pdf(n):
    """Filas (tema, situación, ¿aplica?, por qué) de todos los casos de un bloque, para la guía PDF."""
    simb = {"si": "Sí", "no": "No", "depende": "Depende"}
    filas = []
    for titulo, lista in CASOS.get(n, {}).values():
        for situacion, veredicto, porque in lista:
            tema = "¿" + titulo[1].upper() + titulo[2:] if titulo.startswith("¿") else titulo[0].upper() + titulo[1:]
            filas.append([tema, situacion, f"<b>{simb[veredicto]}</b>", porque])
    return filas


def seccion_casos_pdf(n, numero):
    """Elementos de la guía PDF: sección con la tabla de casos hipotéticos del bloque."""
    from reportlab.lib.units import cm
    from reportlab.platypus import CondPageBreak

    from pdf_estilos import P, tabla
    el = [CondPageBreak(9 * cm), P(f"{numero}. Casos hipotéticos: cuándo aplicar y cuándo no", "h1"),
          P("Situaciones de producción como las del examen. Tapa las dos últimas columnas, decide y luego compara.")]
    el += tabla(["Tema", "Situación", "¿Aplica?", "Por qué"], casos_pdf(n), anchos=[1.1, 2.7, 0.8, 3.0])
    return el
