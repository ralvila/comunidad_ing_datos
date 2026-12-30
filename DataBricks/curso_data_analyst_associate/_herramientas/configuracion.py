"""Celdas de configuración y de datos que llevan todos los notebooks (cada notebook es autosuficiente)."""

CONFIG = r'''
# ⚙️ CONFIGURACIÓN DEL CURSO: ejecuta esta celda primero (Shift + Enter). No hace falta entender el código.
CATALOGO = "workspace"        # catálogo por defecto en Databricks Free Edition
ESQUEMA = "curso_analista"
VOLUMEN = "datos"

import os
import shutil

EN_DATABRICKS = "DATABRICKS_RUNTIME_VERSION" in os.environ
RUTA_VOLUMEN = f"/Volumes/{CATALOGO}/{ESQUEMA}/{VOLUMEN}"

if EN_DATABRICKS:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOGO}.{ESQUEMA}")
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOGO}.{ESQUEMA}.{VOLUMEN}")
    spark.sql(f"USE CATALOG {CATALOGO}")
    spark.sql(f"USE SCHEMA {ESQUEMA}")
    RUTA_DATOS = RUTA_VOLUMEN
else:
    # Uso en tu computador (opcional): pip install pyspark==4.0.1 delta-spark==4.0.0, con Java 17 o 21
    import glob
    import tempfile
    import pyspark
    from pyspark.sql import SparkSession

    _base = os.environ.get("CURSO_CARPETA", os.path.join(tempfile.gettempdir(), "curso_analista"))
    RUTA_DATOS = os.path.join(_base, "datos")
    if SparkSession.getActiveSession() is None:
        shutil.rmtree(_base, ignore_errors=True)
    os.makedirs(RUTA_DATOS, exist_ok=True)
    _c = (SparkSession.builder.appName("curso-analista").master("local[2]")
          .config("spark.sql.shuffle.partitions", "4").config("spark.ui.enabled", "false")
          .config("spark.ui.showConsoleProgress", "false").config("spark.databricks.delta.snapshotPartitions", "2")
          .config("spark.sql.warehouse.dir", os.path.join(_base, "almacen"))
          .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
          .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
          .config("spark.sql.sources.default", "delta").config("spark.sql.session.timeZone", "UTC"))
    if not glob.glob(os.path.join(os.path.dirname(pyspark.__file__), "jars", "delta-spark*")):
        from delta import configure_spark_with_delta_pip
        _c = configure_spark_with_delta_pip(_c)
    spark = _c.getOrCreate()
    spark.sql(f"CREATE DATABASE IF NOT EXISTS {ESQUEMA}")
    spark.sql(f"USE {ESQUEMA}")

    def ejecutar_sql(linea, celda=None):
        """Imita la celda %sql de Databricks: ejecuta las sentencias separadas por ; y muestra la última."""
        texto = celda or linea
        if "🧱" in texto:
            print("🧱 Esta celda usa una función exclusiva de Databricks: aquí se omite.")
            return
        texto = texto.replace(RUTA_VOLUMEN, RUTA_DATOS).replace(f"{CATALOGO}.{ESQUEMA}", ESQUEMA)
        ultimo = None
        for sentencia in texto.split(";\n"):
            limpia = "\n".join(l for l in sentencia.splitlines() if not l.strip().startswith("--")).strip().rstrip(";")
            if limpia:
                ultimo = spark.sql(limpia)
        if ultimo is not None and ultimo.columns:
            ultimo.show(20, truncate=False)
        globals()["_sqldf"] = ultimo

    try:
        get_ipython().register_magic_function(ejecutar_sql, "cell", "sql")
    except NameError:
        pass

print(f"✅ Entorno listo. Tus tablas quedan en {CATALOGO}.{ESQUEMA}" if EN_DATABRICKS else "✅ Entorno local listo.")
'''

MD_CONFIG = """
## ⚙️ Configuración y datos (ejecuta las dos celdas siguientes primero)

* La primera crea el esquema `workspace.curso_analista` y el volumen `datos`, y los deja activos.
* La segunda crea las tablas de **Tienda Andina**, la tienda ficticia que usamos en todo el curso.
* Las celdas que empiezan con `%sql` son SQL, el idioma del examen. Las de Python son solo de apoyo.
* Si el cómputo se reinicia o vuelves otro día, ejecuta de nuevo estas celdas.
"""

DATOS = r'''
# 🏪 DATOS DE TIENDA ANDINA: 6 tablas pequeñas, sintéticas y siempre iguales. Ejecuta esta celda y sigue.
import random
from datetime import datetime, timedelta


def crear_datos():
    azar = random.Random(2026)
    elegir = lambda opciones: opciones[int(azar.random() * len(opciones))]

    def guardar(nombre, comentario, columnas, filas):
        """columnas: [(nombre, tipo, comentario)]. Todo se escribe como texto o número y SQL aplica el tipo final."""
        base = {"DATE": "STRING", "TIMESTAMP": "STRING"}
        df = spark.createDataFrame(filas, ", ".join(f"{c} {base.get(t, t)}" for c, t, _ in columnas))
        df.createOrReplaceTempView("_origen")
        definicion = ", ".join(f"{c} {t} COMMENT '{d}'" for c, t, d in columnas)
        spark.sql(f"CREATE OR REPLACE TABLE {nombre} ({definicion}) COMMENT '{comentario}'")
        spark.sql(f"INSERT INTO {nombre} SELECT " + ", ".join(f"CAST({c} AS {t})" for c, t, _ in columnas) + " FROM _origen")

    tiendas = [(1, "En línea", "Bogotá", "Nacional"), (2, "Chapinero", "Bogotá", "Centro"),
               (3, "El Poblado", "Medellín", "Noroccidente"), (4, "San Fernando", "Cali", "Pacífico"),
               (5, "El Prado", "Barranquilla", "Caribe"), (6, "Pasto Centro", "Pasto", "Pacífico")]
    guardar("tiendas", "Tiendas físicas y canal en línea. Una fila por tienda.",
            [("id_tienda", "INT", "Identificador de la tienda"), ("tienda", "STRING", "Nombre de la tienda"),
             ("ciudad", "STRING", "Ciudad de la tienda"), ("region", "STRING", "Región comercial")], tiendas)

    catalogo = [("Café en grano 500 g", "Café", 38000, 21000), ("Café molido 250 g", "Café", 19000, 11000),
                ("Café descafeinado 250 g", "Café", 23000, 14000), ("Cápsulas x 20", "Café", 32000, 20000),
                ("Chocolate de mesa", "Despensa", 12000, 7000), ("Panela orgánica", "Despensa", 9000, 5000),
                ("Miel de abejas", "Despensa", 26000, 15000), ("Arequipe artesanal", "Despensa", 15000, 8000),
                ("Taza cerámica", "Hogar", 24000, 10000), ("Set de 4 pocillos", "Hogar", 68000, 31000),
                ("Mantel tejido", "Hogar", 95000, 52000), ("Vela aromática", "Hogar", 29000, 12000),
                ("Cafetera francesa", "Equipos", 119000, 71000), ("Molino manual", "Equipos", 145000, 90000),
                ("Cafetera eléctrica", "Equipos", 289000, 198000), ("Báscula digital", "Equipos", 84000, 50000),
                ("Mochila arhuaca", "Artesanías", 210000, 130000), ("Sombrero vueltiao", "Artesanías", 180000, 105000),
                ("Ruana de lana", "Artesanías", 240000, 150000), ("Hervidor cuello de cisne", "Equipos", 156000, 99000)]
    productos = [(f"P{i:02d}", *fila) for i, fila in enumerate(catalogo, 1)]
    guardar("productos", "Catálogo de productos. Una fila por producto.",
            [("id_producto", "STRING", "Identificador del producto"), ("producto", "STRING", "Nombre del producto"),
             ("categoria", "STRING", "Café, Despensa, Hogar, Equipos o Artesanías"),
             ("precio", "INT", "Precio de lista en pesos colombianos"), ("costo", "INT", "Costo unitario en pesos")],
            productos)

    nombres = ["Ana", "Luis", "Marta", "Jorge", "Paula", "Andrés", "Lucía", "Diego", "Sara", "Felipe", "Camila", "Iván"]
    apellidos = ["Rojas", "Pérez", "Gómez", "Díaz", "Torres", "Ruiz", "Mora", "Castro", "Vega", "León"]
    ciudades = ["Bogotá", "Bogotá", "Medellín", "Medellín", "Cali", "Barranquilla", "Pasto"]
    clientes = []
    for i in range(1, 61):
        n, a = nombres[(i * 5) % 12], apellidos[(i * 7) % 10]
        alta = datetime(2024, 7, 1) + timedelta(days=int(azar.random() * 540))
        correo = f"{n}.{a}{i}@correo.co".lower().translate(str.maketrans("áéíóú", "aeiou"))
        clientes.append((f"C{i:03d}", f"{n} {a}", correo, f"300{1000000 + i * 7919}", elegir(ciudades),
                         elegir(["Hogar", "Hogar", "Empresa", "Estudiante"]), alta.strftime("%Y-%m-%d")))
    guardar("clientes", "Clientes registrados. Una fila por cliente. Contiene datos personales.",
            [("id_cliente", "STRING", "Identificador del cliente"), ("nombre", "STRING", "Nombre y apellido (PII)"),
             ("email", "STRING", "Correo electrónico (PII)"), ("telefono", "STRING", "Celular (PII)"),
             ("ciudad", "STRING", "Ciudad de residencia"), ("segmento", "STRING", "Hogar, Empresa o Estudiante"),
             ("fecha_registro", "DATE", "Día del registro")], clientes)

    pedidos, detalle = [], []
    for i in range(1, 1201):
        # 18 meses: enero de 2025 a junio de 2026, con más ventas en diciembre
        dia = int(azar.random() * 546)
        if azar.random() < 0.08:
            dia = 334 + int(azar.random() * 31)
        fecha = datetime(2025, 1, 1) + timedelta(days=dia, hours=8 + int(azar.random() * 12), minutes=int(azar.random() * 60))
        r = azar.random()
        estado = "entregado" if r < 0.82 else "enviado" if r < 0.88 else "cancelado" if r < 0.95 else "devuelto"
        cliente = None if azar.random() < 0.04 else f"C{1 + int(azar.random() ** 1.5 * 54):03d}"
        pedidos.append((i, cliente, elegir([1, 1, 1, 2, 2, 3, 3, 4, 5]), fecha.strftime("%Y-%m-%d %H:%M:%S"), estado,
                        elegir(["tarjeta", "tarjeta", "PSE", "efectivo"])))
        for linea in range(1, 2 + int(azar.random() * 3.3)):
            p = productos[int(azar.random() ** 1.3 * 19)]       # P20 nunca se vende
            precio = p[3] if fecha.year == 2025 else int(round(p[3] * 1.05, -2))
            detalle.append((i, linea, p[0], 1 + int(azar.random() ** 2 * 4), precio, elegir([0.0, 0.0, 0.0, 0.1, 0.2])))
    guardar("pedidos", "Pedidos. Una fila por pedido. id_cliente es nulo en compras sin registro.",
            [("id_pedido", "INT", "Identificador del pedido"), ("id_cliente", "STRING", "Cliente; nulo si compró sin registro"),
             ("id_tienda", "INT", "Tienda o canal del pedido"), ("fecha_pedido", "TIMESTAMP", "Fecha y hora del pedido (UTC)"),
             ("estado", "STRING", "entregado, enviado, cancelado o devuelto"),
             ("medio_pago", "STRING", "tarjeta, PSE o efectivo")], pedidos)
    guardar("detalle_pedidos", "Líneas de pedido. Una fila por producto dentro de un pedido.",
            [("id_pedido", "INT", "Pedido al que pertenece la línea"), ("linea", "INT", "Número de línea"),
             ("id_producto", "STRING", "Producto vendido"), ("cantidad", "INT", "Unidades"),
             ("precio_unitario", "INT", "Precio cobrado por unidad"), ("descuento", "DOUBLE", "Descuento entre 0 y 1")], detalle)
    spark.sql("""
        CREATE OR REPLACE TABLE ventas COMMENT 'Ventas válidas (entregadas o enviadas). Una fila por línea de pedido.' AS
        SELECT d.id_pedido, d.linea, CAST(p.fecha_pedido AS DATE) AS fecha, p.id_cliente, c.segmento, t.tienda, t.region,
               pr.producto, pr.categoria, d.cantidad,
               CAST(ROUND(d.cantidad * d.precio_unitario * (1 - d.descuento)) AS BIGINT) AS importe,
               CAST(d.cantidad * pr.costo AS BIGINT) AS costo
        FROM detalle_pedidos d
        JOIN pedidos p   ON d.id_pedido = p.id_pedido
        JOIN tiendas t   ON p.id_tienda = t.id_tienda
        JOIN productos pr ON d.id_producto = pr.id_producto
        LEFT JOIN clientes c ON p.id_cliente = c.id_cliente
        WHERE p.estado IN ('entregado', 'enviado')""")
    spark.catalog.dropTempView("_origen")


crear_datos()
print("✅ Tablas listas:", ", ".join(f"{t} ({spark.table(t).count()})" for t in
      ("clientes", "productos", "tiendas", "pedidos", "detalle_pedidos", "ventas")))
'''

COMPROBAR = r'''
# 🧰 Utilidad de comprobación (no la modifiques)
import datetime as _dt
import decimal as _dec
import hashlib


def _texto(v):
    if v is None:
        return "∅"
    if isinstance(v, bool):
        return str(v).lower()
    if isinstance(v, (int, float, _dec.Decimal)):
        t = f"{float(v):.2f}"
        return "0.00" if t == "-0.00" else t
    if isinstance(v, _dt.datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S")
    return str(v)


def _resumen(vista):
    df = spark.table(vista)
    filas = sorted("|".join(_texto(v) for v in f) for f in df.collect())
    return len(filas), len(df.columns), hashlib.sha256("\n".join(filas).encode("utf-8")).hexdigest()[:16]


def comprobar(ejercicio, vista, filas, columnas, huella):
    """Compara tu vista con el resultado esperado. No importan el orden de las filas ni los nombres de las columnas."""
    try:
        f, c, h = _resumen(vista)
    except Exception:
        print(f"⏳ {ejercicio}: todavía no existe la vista {vista}. Créala con CREATE OR REPLACE TEMP VIEW {vista} AS ...")
        return
    if h == huella:
        print(f"✅ ¡{ejercicio} correcto!")
    elif (f, c) != (filas, columnas):
        print(f"❌ {ejercicio}: tu vista tiene {f} filas y {c} columnas; se esperan {filas} filas y {columnas} columnas.")
    else:
        print(f"❌ {ejercicio}: el tamaño es correcto, pero algún valor no. Revisa filtros, orden de columnas y redondeo.")
'''
