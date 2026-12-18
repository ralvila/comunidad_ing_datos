"""
Genera los datos sintéticos del curso (carpeta datos/). Semilla fija: siempre produce los mismos archivos.

Empresa ficticia: *TiendaDatos*, cadena de tiendas con venta física, web y app en 6 países.
Los datos imitan una "zona de aterrizaje" (landing) real: archivos que llegan por día, con errores
intencionales (duplicados, nulos, valores imposibles, formatos mezclados) para practicar ingesta y limpieza.

Uso: python generar_datos.py
"""
import csv
import json
import random
import shutil
from datetime import date, datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos"
LANDING = DATOS / "landing"
rnd = random.Random(2026)

PAISES = [("CO", "Colombia", "COP", ["Bogotá", "Medellín", "Cali"]),
          ("MX", "México", "MXN", ["Ciudad de México", "Guadalajara", "Monterrey"]),
          ("AR", "Argentina", "ARS", ["Buenos Aires", "Córdoba"]),
          ("CL", "Chile", "CLP", ["Santiago", "Valparaíso"]),
          ("PE", "Perú", "PEN", ["Lima", "Arequipa"]),
          ("ES", "España", "EUR", ["Madrid", "Barcelona", "Valencia"])]
NOMBRES = ["Ana", "Luis", "María", "Carlos", "Lucía", "Jorge", "Sofía", "Andrés", "Valentina", "Diego",
           "Camila", "Mateo", "Isabella", "Santiago", "Daniela", "Felipe", "Paula", "Tomás", "Laura", "Martín"]
APELLIDOS = ["García", "Rodríguez", "Martínez", "López", "Gómez", "Pérez", "Sánchez", "Díaz", "Torres",
             "Ramírez", "Flores", "Vargas", "Rojas", "Castro", "Ortiz", "Moreno"]
CATEGORIAS = {"Electrónica": (80, 900), "Hogar": (10, 200), "Deportes": (15, 300),
              "Libros": (8, 60), "Moda": (12, 180), "Alimentos": (2, 40)}
PROVEEDORES = [("Andina Import", "CO"), ("Pacífico Trade", "PE"), ("Austral SA", "CL"),
               ("Ibérica Dist", "ES"), ("Norte Global", "MX"), ("Plata Corp", "AR")]
ETIQUETAS = ["nuevo", "oferta", "eco", "importado", "top_ventas", "temporada"]


def limpiar():
    shutil.rmtree(DATOS, ignore_errors=True)
    LANDING.mkdir(parents=True)


def escribir_csv(ruta, encabezado, filas, delimitador=","):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delimitador, lineterminator="\n")
        w.writerow(encabezado)
        w.writerows(filas)


def escribir_jsonl(ruta, registros):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        for r in registros:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def referencia():
    escribir_csv(DATOS / "referencia" / "paises.csv", ["codigo_pais", "pais", "moneda"],
                 [(c, n, m) for c, n, m, _ in PAISES])


def tiendas():
    filas, n = [], 1
    for codigo, _, _, ciudades in PAISES:
        for ciudad in ciudades:
            for _ in range(1 if n % 3 else 2):
                if n > 20:
                    break
                filas.append((n, f"TiendaDatos {ciudad} {n}", ciudad, codigo,
                              (date(2018, 1, 1) + timedelta(days=rnd.randint(0, 2000))).isoformat(),
                              rnd.choice([120, 250, 400, 650])))
                n += 1
    escribir_csv(LANDING / "tiendas" / "tiendas.csv",
                 ["id_tienda", "nombre", "ciudad", "codigo_pais", "fecha_apertura", "metros_cuadrados"], filas)
    return [f[0] for f in filas]


def clientes():
    filas = []
    for i in range(1, 501):
        nombre = f"{rnd.choice(NOMBRES)} {rnd.choice(APELLIDOS)}"
        codigo, _, _, ciudades = rnd.choice(PAISES)
        usuario = nombre.lower().replace(" ", ".").translate(str.maketrans("áéíóúñ", "aeioun"))
        email = f"{usuario}{i}@correo.example"
        r = rnd.random()
        if r < 0.04:
            email = None                       # nulos intencionales
        elif r < 0.08:
            email = email.upper()              # mayúsculas inconsistentes
        elif r < 0.10:
            email = "  " + email + " "         # espacios sobrantes
        registro = date(2020, 1, 1) + timedelta(days=rnd.randint(0, 1800))
        fecha = registro.isoformat() if rnd.random() > 0.05 else registro.strftime("%d/%m/%Y")  # formato mezclado
        edad = rnd.randint(18, 80) if rnd.random() > 0.05 else None
        filas.append([i, nombre, email, edad, rnd.choice(ciudades), codigo, fecha,
                      rnd.choices(["estandar", "plata", "oro"], [70, 22, 8])[0]])
    for i in (12, 57, 230, 341, 499):          # 5 filas duplicadas exactas
        filas.append(list(filas[i - 1]))
    escribir_csv(LANDING / "clientes" / "clientes.csv",
                 ["id_cliente", "nombre", "email", "edad", "ciudad", "codigo_pais", "fecha_registro", "segmento"],
                 filas)
    return filas


def clientes_cdc(base):
    """Tres lotes de cambios (CDC) sobre clientes: INSERT, UPDATE y DELETE con número de secuencia."""
    seq = 1
    momento = datetime(2025, 2, 1, 8, 0, 0)
    siguiente_id = 501
    for lote in range(1, 4):
        filas = []
        for _ in range(40):
            op = rnd.choices(["UPDATE", "INSERT", "DELETE"], [60, 30, 10])[0]
            if op == "INSERT":
                idc = siguiente_id; siguiente_id += 1
                nombre = f"{rnd.choice(NOMBRES)} {rnd.choice(APELLIDOS)}"
                email = f"nuevo{idc}@correo.example"
                ciudad = rnd.choice(PAISES)[3][0]
            else:
                b = rnd.choice(base[:500])
                idc, nombre, ciudad = b[0], b[1], b[4]
                email = f"actualizado{idc}.{lote}@correo.example" if op == "UPDATE" else None
            momento += timedelta(minutes=rnd.randint(1, 90))
            filas.append([idc, nombre, email, ciudad, op, seq, momento.isoformat(sep=" ")])
            seq += 1
        # un cambio fuera de orden por lote: llega después aunque su secuencia es menor
        filas[5], filas[6] = filas[6], filas[5]
        escribir_csv(LANDING / "clientes_cdc" / f"clientes_cdc_{lote:03d}.csv",
                     ["id_cliente", "nombre", "email", "ciudad", "operacion", "secuencia", "fecha_cambio"], filas)


def productos():
    regs = []
    for i in range(1, 61):
        cat = list(CATEGORIAS)[(i - 1) % len(CATEGORIAS)]
        lo, hi = CATEGORIAS[cat]
        prov = rnd.choice(PROVEEDORES)
        regs.append({"id_producto": i, "nombre": f"{cat} modelo {i:03d}", "categoria": cat,
                     "precio_lista": round(rnd.uniform(lo, hi), 2),
                     "proveedor": {"nombre": prov[0], "codigo_pais": prov[1]},
                     "etiquetas": sorted(rnd.sample(ETIQUETAS, rnd.randint(0, 3))),
                     "activo": rnd.random() > 0.1})
    escribir_jsonl(LANDING / "productos" / "productos.json", regs)
    return regs


def pedidos(ids_tienda, prods):
    """14 archivos diarios de pedidos (JSON Lines) con ítems anidados y errores intencionales."""
    precio = {p["id_producto"]: p["precio_lista"] for p in prods}
    n = 100000
    anteriores = []
    for d in range(14):
        dia = date(2025, 1, 1) + timedelta(days=d)
        regs = []
        for _ in range(rnd.randint(110, 140)):
            n += 1
            canal = rnd.choices(["tienda", "web", "app"], [50, 30, 20])[0]
            items = []
            for idp in rnd.sample(range(1, 61), rnd.randint(1, 4)):
                cant = rnd.choices([1, 2, 3, 4, 5], [50, 25, 12, 8, 5])[0]
                items.append({"id_producto": idp, "cantidad": cant,
                              "precio_unitario": round(precio[idp] * rnd.uniform(0.9, 1.05), 2)})
            hora = datetime(dia.year, dia.month, dia.day, rnd.randint(7, 22), rnd.randint(0, 59), rnd.randint(0, 59))
            regs.append({
                "id_pedido": n,
                "fecha_hora": hora.isoformat(),
                "id_cliente": rnd.randint(1, 500) if rnd.random() > 0.015 else None,
                "canal": canal,
                "id_tienda": rnd.choice(ids_tienda) if canal == "tienda" else None,
                "estado": rnd.choices(["completado", "cancelado", "devuelto"], [88, 8, 4])[0],
                "metodo_pago": rnd.choice(["tarjeta_credito", "tarjeta_debito", "efectivo", "transferencia"])
                if canal == "tienda" else rnd.choice(["tarjeta_credito", "tarjeta_debito", "billetera"]),
                "descuento": rnd.choice([0, 0, 0, 0.05, 0.1, 0.15]),
                "items": items,
            })
        # errores intencionales
        regs[3]["items"][0]["cantidad"] = -regs[3]["items"][0]["cantidad"]   # cantidad imposible
        regs[7]["canal"] = regs[7]["canal"].upper()                          # mayúsculas inconsistentes
        if anteriores:                                                       # pedidos repetidos entre archivos
            regs += [dict(r) for r in rnd.sample(anteriores, 2)]
        anteriores = regs[:50]
        escribir_jsonl(LANDING / "pedidos" / f"pedidos_{dia.isoformat()}.json", regs)


def eventos_web():
    """5 archivos de eventos de navegación (JSON anidado). Desde el archivo 4 aparece el campo 'dispositivo'."""
    n = 1
    for lote in range(1, 6):
        regs = []
        for _ in range(80):
            ev = {"id_evento": f"ev-{n:05d}", "ts": (datetime(2025, 1, 10, 0, 0) +
                                                    timedelta(minutes=n * 7)).isoformat() + "Z",
                  "id_cliente": rnd.randint(1, 500),
                  "tipo": rnd.choices(["vista", "carrito", "compra", "busqueda"], [60, 20, 8, 12])[0],
                  "pagina": {"url": f"/producto/{rnd.randint(1, 60)}", "referer": rnd.choice(
                      ["google", "email", "directo", "redes"])},
                  "propiedades": {"tiempo_ms": rnd.randint(200, 60000), "busqueda": None}}
            if ev["tipo"] == "busqueda":
                ev["propiedades"]["busqueda"] = rnd.choice(["zapatillas", "televisor", "libro spark", "silla"])
            if lote >= 4:
                ev["dispositivo"] = {"tipo": rnd.choice(["movil", "escritorio", "tablet"]),
                                     "so": rnd.choice(["android", "ios", "windows", "macos"])}
            regs.append(ev); n += 1
        escribir_jsonl(LANDING / "eventos_web" / f"eventos_{lote:03d}.json", regs)


def pagos():
    """Pagos de pedidos web/app en CSV europeo: separador ';' y coma decimal."""
    filas = []
    for i in range(1, 301):
        monto = round(rnd.uniform(5, 1500), 2)
        filas.append([i, 100000 + rnd.randint(1, 1800), f"{monto:.2f}".replace(".", ","),
                      (date(2025, 1, 1) + timedelta(days=rnd.randint(0, 13))).strftime("%d/%m/%Y"),
                      rnd.choice(["aprobado", "aprobado", "aprobado", "rechazado"])])
    escribir_csv(LANDING / "pagos" / "pagos.csv", ["id_pago", "id_pedido", "monto", "fecha", "estado"], filas, ";")


def facturas():
    """Archivos no estructurados (texto) para practicar la lectura de archivos binarios."""
    for i in range(1, 4):
        ruta = LANDING / "facturas" / f"factura_{i:03d}.txt"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(f"TIENDADATOS S.A.S.\nFactura N.º F-{i:05d}\nPedido: {100000 + i * 37}\n"
                        f"Total: {rnd.uniform(20, 900):.2f} USD\nGracias por su compra.\n", encoding="utf-8")


def readme():
    (DATOS / "README.md").write_text("""# Datos del curso

Datos **sintéticos** de *TiendaDatos*, una cadena ficticia de tiendas con venta física, web y app en 6 países.
Se generan con `_herramientas/generar_datos.py` (semilla fija: siempre producen los mismos archivos).

La carpeta `landing/` imita la **zona de aterrizaje** de un lakehouse: archivos crudos que llegan de los sistemas
de origen, con errores intencionales para practicar ingesta y limpieza.

| Carpeta / archivo | Formato | Contenido |
|---|---|---|
| `landing/pedidos/pedidos_2025-01-DD.json` | JSON Lines, 14 archivos (uno por día) | ~1.800 pedidos con un array anidado `items`. Errores: cantidades negativas, canal en mayúsculas, `id_cliente` nulo, pedidos repetidos entre archivos. |
| `landing/clientes/clientes.csv` | CSV | 500 clientes + 5 filas duplicadas. Errores: emails nulos, en mayúsculas o con espacios; fechas en dos formatos; edades nulas. |
| `landing/clientes_cdc/clientes_cdc_00N.csv` | CSV, 3 lotes | Cambios (CDC) de clientes: `operacion` (INSERT/UPDATE/DELETE) y `secuencia`, con un cambio fuera de orden por lote. |
| `landing/productos/productos.json` | JSON Lines | 60 productos con un `struct` (`proveedor`) y un `array` (`etiquetas`). |
| `landing/tiendas/tiendas.csv` | CSV | 20 tiendas físicas. |
| `landing/eventos_web/eventos_00N.json` | JSON Lines, 5 archivos | Eventos de navegación anidados. Desde el archivo 4 aparece el campo nuevo `dispositivo` (evolución de esquema). |
| `landing/pagos/pagos.csv` | CSV con `;` y coma decimal | 300 pagos web/app (formato europeo). |
| `landing/facturas/factura_00N.txt` | Texto | 3 facturas (datos no estructurados). |
| `referencia/paises.csv` | CSV | 6 países con su moneda. |

### Modelo de datos

```
clientes (id_cliente) ──< pedidos >── items[] (id_producto) ──> productos
                             │
                             └── (id_tienda) tiendas ── (codigo_pais) paises
```

Total de un ítem: `cantidad * precio_unitario * (1 - descuento)`.
""", encoding="utf-8")


if __name__ == "__main__":
    limpiar()
    referencia()
    ids = tiendas()
    base = clientes()
    clientes_cdc(base)
    prods = productos()
    pedidos(ids, prods)
    eventos_web()
    pagos()
    facturas()
    readme()
    total = sum(p.stat().st_size for p in DATOS.rglob("*") if p.is_file())
    print(f"Datos generados en {DATOS} ({total / 1024:.0f} KB)")
    for p in sorted(DATOS.rglob("*")):
        if p.is_file():
            print("  ", p.relative_to(DATOS))
