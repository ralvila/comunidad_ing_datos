# Datos del curso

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
