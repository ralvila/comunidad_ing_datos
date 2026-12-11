# Datos del curso

Datos **sintéticos** de una cadena de tiendas ficticia, *TiendaDatos*, con operación en 6 países.
Se generan con `_herramientas/generar_datos.py` (semilla fija: siempre producen los mismos archivos).

| Archivo | Filas | Descripción |
|---|---|---|
| `csv/clientes.csv` | 500 | Clientes. Incluye nulos intencionales en `email` y `edad` para practicar limpieza. |
| `csv/tiendas.csv` | 20 | Tiendas físicas por ciudad. |
| `csv/ventas.csv` | 20.000 | Ventas 2024-2025. `id_tienda` es nulo en ventas web y app. El cliente 7 concentra ~6 % de las ventas (sesgo intencional para estudiar *data skew*). |
| `json/productos.json` | 60 | Productos en formato JSON Lines, con un `struct` (`proveedor`) y un `array` (`etiquetas`). |
| `parquet/ventas.parquet` | 20.000 | Las mismas ventas en formato Parquet (columnar, con esquema). |
| `excel/tiendas.xlsx` | 20 | Tiendas en Excel (para mostrar cómo leer Excel vía pandas). |
| `texto/spark_frases.txt` | 25 | Frases sobre Spark para el ejercicio de *word count*. |

### Modelo de datos

```
clientes (id_cliente) ──< ventas >── (id_producto) productos
                             │
                             └──── (id_tienda) tiendas
```

### Columnas de `ventas`

`id_venta`, `fecha_hora`, `id_cliente`, `id_producto`, `id_tienda`, `canal` (tienda/web/app),
`cantidad`, `precio_unitario`, `descuento` (0 a 0,20), `metodo_pago`.

Total de una venta: `cantidad * precio_unitario * (1 - descuento)`.
