"""
Generador de los datasets del curso.

Crea datos sintéticos (inventados, sin información real de personas) de una
cadena de tiendas ficticia llamada "TiendaDatos". Los datos se generan con una
semilla fija, así que cada ejecución produce exactamente los mismos archivos.

Uso (desde la raíz del curso):
    python _herramientas/generar_datos.py

Requisitos: pandas, pyarrow, openpyxl
"""
import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

SEMILLA = 2026
RAIZ = Path(__file__).resolve().parents[1] / "datos"

PAISES = {
    "Colombia": ["Bogotá", "Medellín", "Cali", "Barranquilla", "Bucaramanga"],
    "México": ["CDMX", "Guadalajara", "Monterrey", "Puebla"],
    "España": ["Madrid", "Barcelona", "Valencia", "Sevilla"],
    "Argentina": ["Buenos Aires", "Córdoba", "Rosario"],
    "Chile": ["Santiago", "Valparaíso"],
    "Perú": ["Lima", "Arequipa"],
}
NOMBRES = ["Ana", "Luis", "María", "Carlos", "Sofía", "Jorge", "Valentina", "Andrés",
           "Camila", "Diego", "Laura", "Mateo", "Isabella", "Santiago", "Daniela",
           "Felipe", "Paula", "Sebastián", "Lucía", "Juan", "Mariana", "Tomás",
           "Gabriela", "Nicolás", "Sara", "Alejandro", "Natalia", "Emilio"]
APELLIDOS = ["García", "Rodríguez", "Martínez", "López", "González", "Pérez",
             "Sánchez", "Ramírez", "Torres", "Flores", "Rivera", "Gómez", "Díaz",
             "Vargas", "Castro", "Rojas", "Moreno", "Herrera", "Medina", "Ortiz"]
SEGMENTOS = ["Bronce", "Plata", "Oro", "Platino"]
CATEGORIAS = {
    "Tecnología": ["Portátil", "Mouse", "Teclado", "Monitor", "Audífonos", "Tablet",
                   "Disco SSD", "Cámara web"],
    "Hogar": ["Lámpara", "Silla", "Mesa", "Cafetera", "Licuadora", "Cojín"],
    "Deportes": ["Balón", "Bicicleta", "Raqueta", "Pesas", "Colchoneta", "Guantes"],
    "Libros": ["Novela", "Libro de Spark", "Libro de Python", "Cómic", "Enciclopedia"],
    "Ropa": ["Camiseta", "Pantalón", "Chaqueta", "Zapatos", "Gorra"],
}
METODOS_PAGO = ["tarjeta_credito", "tarjeta_debito", "efectivo", "transferencia", "billetera_digital"]
CANALES = ["tienda", "web", "app"]


def generar_clientes(rnd: random.Random, n: int = 500) -> pd.DataFrame:
    filas = []
    for i in range(1, n + 1):
        pais = rnd.choice(list(PAISES))
        nombre = rnd.choice(NOMBRES)
        apellido = rnd.choice(APELLIDOS)
        fecha_registro = date(2021, 1, 1) + timedelta(days=rnd.randint(0, 1460))
        # Se introducen algunos datos "sucios" a propósito para practicar limpieza
        email = f"{nombre.lower()}.{apellido.lower()}{i}@correo-ejemplo.com"
        if rnd.random() < 0.04:
            email = None
        edad = rnd.randint(18, 80) if rnd.random() > 0.03 else None
        filas.append({
            "id_cliente": i,
            "nombre": nombre,
            "apellido": apellido,
            "email": email,
            "edad": edad,
            "pais": pais,
            "ciudad": rnd.choice(PAISES[pais]),
            "segmento": rnd.choices(SEGMENTOS, weights=[50, 30, 15, 5])[0],
            "fecha_registro": fecha_registro.isoformat(),
        })
    df = pd.DataFrame(filas)
    df["edad"] = df["edad"].astype("Int64")
    return df


def generar_productos(rnd: random.Random) -> list[dict]:
    productos = []
    pid = 1
    for categoria, items in CATEGORIAS.items():
        for item in items:
            for variante in ("Básico", "Pro"):
                caros = {"Portátil", "Monitor", "Tablet", "Bicicleta", "Cámara web"}
                precio_base = rnd.uniform(150, 900) if item in caros else rnd.uniform(5, 120)
                precio = round(precio_base * (1.8 if variante == "Pro" else 1.0), 2)
                productos.append({
                    "id_producto": pid,
                    "nombre": f"{item} {variante}",
                    "categoria": categoria,
                    "precio_unitario": precio,
                    "activo": rnd.random() > 0.08,
                    # Estructura anidada (struct) y arreglo (array) para bloques posteriores
                    "proveedor": {"nombre": f"Proveedor {rnd.randint(1, 12):02d}",
                                  "pais": rnd.choice(list(PAISES))},
                    "etiquetas": rnd.sample(["oferta", "nuevo", "popular", "eco", "importado",
                                             "exclusivo"], k=rnd.randint(0, 3)),
                })
                pid += 1
    return productos


def generar_tiendas(rnd: random.Random) -> pd.DataFrame:
    filas = []
    tid = 1
    for pais, ciudades in PAISES.items():
        for ciudad in ciudades:
            filas.append({"id_tienda": tid, "nombre_tienda": f"TiendaDatos {ciudad}",
                          "pais": pais, "ciudad": ciudad,
                          "metros_cuadrados": rnd.randint(80, 900)})
            tid += 1
    return pd.DataFrame(filas)


def generar_ventas(rnd: random.Random, clientes, productos, tiendas, n: int = 20000) -> pd.DataFrame:
    precios = {p["id_producto"]: p["precio_unitario"] for p in productos}
    ids_prod = list(precios)
    ids_tienda = tiendas["id_tienda"].tolist()
    filas = []
    inicio = datetime(2024, 1, 1)
    for i in range(1, n + 1):
        idp = rnd.choice(ids_prod)
        cantidad = rnd.choices([1, 2, 3, 4, 5, 10], weights=[50, 22, 12, 7, 6, 3])[0]
        descuento = rnd.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20])
        momento = inicio + timedelta(seconds=rnd.randint(0, 2 * 365 * 24 * 3600))
        canal = rnd.choice(CANALES)
        # Sesgo intencional: el cliente 7 compra muchísimo (útil para hablar de "skew")
        id_cliente = 7 if rnd.random() < 0.06 else rnd.randint(1, len(clientes))
        filas.append({
            "id_venta": i,
            "fecha_hora": momento.strftime("%Y-%m-%d %H:%M:%S"),
            "id_cliente": id_cliente,
            "id_producto": idp,
            "id_tienda": rnd.choice(ids_tienda) if canal == "tienda" else None,
            "canal": canal,
            "cantidad": cantidad,
            "precio_unitario": precios[idp],
            "descuento": descuento,
            "metodo_pago": rnd.choice(METODOS_PAGO),
        })
    df = pd.DataFrame(filas)
    df["id_tienda"] = df["id_tienda"].astype("Int64")
    return df


TEXTO_SPARK = """Apache Spark es un motor unificado de análisis para el procesamiento de datos a gran escala.
Spark ofrece APIs de alto nivel en Python, Scala, Java, R y SQL.
Spark ejecuta el trabajo en paralelo sobre un cluster de máquinas.
Un cluster de Spark tiene un driver y uno o varios executors.
El driver planifica el trabajo y los executors ejecutan las tareas.
Los datos se dividen en particiones y cada partición se procesa con una tarea.
Spark guarda datos intermedios en memoria cuando es posible y por eso es rápido.
Hadoop MapReduce escribe resultados intermedios en disco y por eso es más lento.
Spark SQL permite consultar datos con SQL y con la API de DataFrames.
Structured Streaming usa la misma API de DataFrames para datos en movimiento.
MLlib es la librería de aprendizaje automático de Spark.
La API de Pandas sobre Spark permite usar sintaxis de pandas con datos distribuidos.
Spark Connect separa el cliente del servidor de Spark.
Databricks es una plataforma de datos e inteligencia artificial construida sobre Spark.
Databricks fue fundada por los creadores originales de Apache Spark.
Delta Lake agrega transacciones ACID a los archivos de un data lake.
Unity Catalog gobierna los datos y los permisos en Databricks.
Los datos crecen en volumen, velocidad y variedad.
Procesar muchos datos en una sola máquina tiene límites de memoria y de CPU.
Escalar horizontalmente significa agregar más máquinas al cluster.
Escalar verticalmente significa comprar una máquina más grande.
Spark es tolerante a fallos porque puede recalcular particiones perdidas.
La evaluación perezosa permite a Spark optimizar el plan antes de ejecutarlo.
Una acción como count o show dispara la ejecución de un job.
Una transformación como filter o select solo construye el plan.
"""


def main() -> None:
    rnd = random.Random(SEMILLA)
    for sub in ("csv", "json", "parquet", "texto", "excel"):
        (RAIZ / sub).mkdir(parents=True, exist_ok=True)

    clientes = generar_clientes(rnd)
    productos = generar_productos(rnd)
    tiendas = generar_tiendas(rnd)
    ventas = generar_ventas(rnd, clientes, productos, tiendas)

    clientes.to_csv(RAIZ / "csv" / "clientes.csv", index=False, encoding="utf-8")
    tiendas.to_csv(RAIZ / "csv" / "tiendas.csv", index=False, encoding="utf-8")
    ventas.to_csv(RAIZ / "csv" / "ventas.csv", index=False, encoding="utf-8")

    # JSON Lines (un objeto JSON por línea): el formato que Spark lee por defecto
    with open(RAIZ / "json" / "productos.json", "w", encoding="utf-8") as f:
        for p in productos:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    ventas.to_parquet(RAIZ / "parquet" / "ventas.parquet", index=False)
    tiendas.to_excel(RAIZ / "excel" / "tiendas.xlsx", index=False)
    (RAIZ / "texto" / "spark_frases.txt").write_text(TEXTO_SPARK, encoding="utf-8")

    print(f"Clientes: {len(clientes)} | Productos: {len(productos)} | "
          f"Tiendas: {len(tiendas)} | Ventas: {len(ventas)}")
    print(f"Archivos escritos en {RAIZ}")


if __name__ == "__main__":
    main()
