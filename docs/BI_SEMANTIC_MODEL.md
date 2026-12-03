# Modelo semántico BI v1 — Aurelia Jewelry

Estado al 2026-12-02: **IMPLEMENTADO y procesado mediante TOM en motor local Power BI; 16 contrastes DAX correctos. Aceptación Desktop final pendiente de V14/V16.** [Evidencia y alcance real](BI_RUNTIME_VALIDATION.md). Exclusivamente sintético. EDA [aceptado](EDA_ACCEPTANCE.md); Data Engineering v1 y entregable corporativo aprobados permanecen intactos.

## Decisión de diseño

Modo Import desde las seis exportaciones del mismo paquete aceptado. Ocho tablas de datos: cinco hechos, dos dimensiones de negocio sintéticas y un calendario. Una tabla adicional Medidas sirve solo de contenedor DAX, sin relaciones. No se modifica SQLite, CSV ni contratos: las proyecciones y el enriquecimiento descritos se hacen únicamente en Power Query.

DimPedido es una dimensión compartida de cabeceras (30 filas), sin medidas expuestas; FactPedido conserva las medidas de esas cabeceras. La separación permite filtrar todos los hechos por pedido, estado y fecha sin relaciones entre detalles. Se acepta esta pequeña duplicación de clave/cabecera en BI para mantener una sola ruta de filtros. No crear un segundo filtro de estado del pedido en cada hecho.

analytics_products es un agregado del snapshot, **no una dimensión utilizable tal cual**. De él se proyecta exclusivamente product_code para DimProducto; sus medidas permanecen en una consulta de control sin carga. No inventar nombre, categoría, coste, cliente ni atributos externos.

## Diagrama: flechas = propagación unidireccional activa

```mermaid
flowchart TB
    Fecha["DimFechaPedido<br/>1 fila por fecha"] -->|"1:* Date → OrderDate"| Pedido["DimPedido<br/>1 fila por order_id"]
    Pedido -->|"1:* order_id"| FP["FactPedido<br/>cabecera e importes"]
    Pedido -->|"1:* order_id"| FI["FactArticulo<br/>línea de pedido"]
    Pedido -->|"1:* order_id"| PG["FactPago<br/>intento/componente"]
    Pedido -->|"1:* order_id"| DV["FactDevolucion<br/>evento físico"]
    Pedido -->|"1:* order_id"| RF["FactReembolso<br/>evento financiero"]
    Producto["DimProducto<br/>solo product_code"] -->|"1:* product_code"| FI
    Producto -->|"1:* product_code enriquecido"| DV
```

No hay flecha Producto→Pedido/Pago/Reembolso. Tampoco Pago→Reembolso, Articulo→Devolucion, Devolucion→Reembolso, bidireccionales, muchos-a-muchos o relaciones inactivas. Las claves de detalle se conservan para inspección, no se conectan entre hechos. El diagrama tiene ocho relaciones activas.

## Diccionario de tablas

| Tabla / filas de referencia | Origen y proyección | Grano / clave única | Campos y uso |
|---|---|---|---|
| DimPedido / 30 | Referencia a stgOrders | order_id | order_status, OrderDate (Date), order_at_utc (UTC). Sin importes expuestos. Fuente común de slicers de pedido. |
| FactPedido / 30 | stgOrders | order_id | expected_item_cents; originales/capturado/reembolsado/neto/returned_units solo como controles ocultos. Importe esperado y distribución por pedido. |
| FactArticulo / 70 | stgItems | (order_id,item_no) | product_code; quantity, unit_price_cents, line_amount_cents. returned_units/reserved_return_units ocultos como controles, para no duplicar la medida canónica de devolución. |
| FactPago / 35 | stgPayments | (order_id,payment_no) | payment_status, original_captured_cents. recorded/posted/committed/net/available para trazabilidad y QA; no sumar intentos FAILED como cobros. |
| FactDevolucion / 5 | stgReturns + lookup validado en stgItems | return_id | order_id, item_no, product_code; return_status; event_quantity, received_units, reserved_units, received_value_cents y timestamps de solicitud/recepción. |
| FactReembolso / 7 | stgRefunds | refund_id | order_id, payment_no, return_id nullable; refund_status, refund_reason; recorded_amount_cents, posted_refund_cents, committed_refund_cents; timestamps. Sin product_code. |
| DimProducto / 3 | Proyección de stgProducts | product_code | Código sintético textual; sin medidas de analytics_products. |
| DimFechaPedido / 365 | Tabla DAX de años completos observados en DimPedido | Date | Año, mes numérico, año-mes y orden; 2025-01-01..2025-12-31 para el snapshot actual. |
| Medidas / 1 | DATATABLE auxiliar | Sin clave relacional | Contenedor de medidas; columna auxiliar oculta. |

stgOrders/Items/Products/Payments/Returns/Refunds son las seis consultas fuente con carga deshabilitada. Seis fuentes no significan seis tablas finales: la capa BI proyecta dimensiones y hechos sin duplicar medidas en el reporte.

Todos los IDs/códigos son texto; item_no/payment_no y cantidades/centavos, enteros Int64. Valores USD solo se obtienen dividiendo centavos por 100 dentro de medidas explícitas; formato monetario USD, no moneda inferida por configuración regional. synthetic=1 y currency=USD se comprueban al importar; no necesitan dimensiones de un solo valor. Fechas nulas siguen nulas.

## Relaciones exactas

| Lado 1 | Lado * | Cardinalidad configurada | Estado / filtro |
|---|---|---|---|
| DimFechaPedido[Date] | DimPedido[OrderDate] | 1:* | Activa, simple, fecha→pedido |
| DimPedido[order_id] | FactPedido[order_id] | 1:* | Activa, simple, dimensión→hecho |
| DimPedido[order_id] | FactArticulo[order_id] | 1:* | Ídem |
| DimPedido[order_id] | FactPago[order_id] | 1:* | Ídem |
| DimPedido[order_id] | FactDevolucion[order_id] | 1:* | Ídem |
| DimPedido[order_id] | FactReembolso[order_id] | 1:* | Ídem |
| DimProducto[product_code] | FactArticulo[product_code] | 1:* | Activa, simple, producto→línea |
| DimProducto[product_code] | FactDevolucion[product_code] | 1:* | Activa, simple, producto→evento físico |

FactPedido contiene hoy un registro por pedido: ambos lados son únicos en los datos. Configurar explícitamente 1:* con DimPedido en lado 1, en lugar de aceptar una relación 1:1 bidireccional autodetectada. El grano sigue siendo una cabecera; la cardinalidad configurada no autoriza duplicarla. Si Desktop no permite esa configuración, detener la implementación y revisar; no sustituir por bidireccional.

DimProducto llega por dos caminos a hechos distintos, pero ningún hecho propaga hacia otras dimensiones. No hay dos caminos de filtro de una dimensión al mismo hecho. Comprobarlo en la vista Modelo.

## Producto en devoluciones

Un lookup en Power Query desde devoluciones hacia artículos por (order_id,item_no) añade product_code. La clave de artículos debe ser única y cada devolución debe tener exactamente una coincidencia. La expansión debe conservar cinco filas y todas las medidas originales. Es trazabilidad física de la línea, **no asignación de reembolso**. No unir por order_id solo ni conectar hechos para conseguir el filtro. El bloque M completo está en la [guía](BI_IMPLEMENTATION.md).

## Calendario y significado temporal

Sí se necesita un calendario: permite días sin pedidos, orden de mes y un filtro común controlado. Única ruta activa: fecha→DimPedido→hechos. Deshabilitar Auto date/time y marcar DimFechaPedido como tabla de fechas con Date. Para esta versión se analiza **cohorte por fecha del pedido**, también cuando se muestran devoluciones y reembolsos. El filtro enero significa eventos asociados a pedidos de enero, no eventos ocurridos en enero.

No activar relaciones desde este calendario a requested_at/received_at/completed_at. No hay fecha real de captura. Una futura vista por fecha de evento requiere calendarios de rol separados y medidas/validación específicas; no se incluye para evitar una semántica temporal ambigua. No construir YoY, tendencias comerciales o estacionalidad con esta muestra.

## Campos expuestos y filtros seguros

Exponer DimPedido[order_status], DimFechaPedido[Date]/[AnioMes], DimProducto[product_code] y únicamente los estados/motivos locales de los hechos. Ocultar IDs, fechas de evento, campos técnicos y medidas numéricas base; ajustar No resumir para claves y usar solo las medidas del catálogo. Para QA se pueden usar los IDs en una página técnica temporal.

Las protecciones DAX detectan filtros directos de producto/estado de pago/estado de devolución/estado o motivo de reembolso. No sustituyen permisos ni impiden que un autor exponga una columna oculta o escriba otra medida. Son parte de un modelo gobernado, no seguridad RLS.

## Matriz de compatibilidad

✓ compatible; — debe devolver BLANK, no cero ni el total repetido. Todos los ✓ de fecha son por fecha de pedido. Filtros aplicados simultáneamente deben ser compatibles todos; basta uno incompatible para invalidar una medida. Sin filtros incompatibles, un subconjunto sin filas devuelve 0 en sumas/conteos y BLANK en distribución.

| Familia de medidas | Fecha pedido | Estado/id pedido | Producto | payment_status | return_status | refund_status / refund_reason |
|---|---|---|---|---|---|---|
| Pedidos, importe y distribución de cabecera | ✓ | ✓ | — | — | — | — |
| Artículos, unidades, importe PAID, pedidos con artículos | ✓ | ✓ | ✓ | — | — | — |
| Capturado desde pagos | ✓ | ✓ | — | ✓ | — | — |
| Reembolsos, comprometido, pendiente | ✓ | ✓ | — | — | — | ✓ |
| Saldo neto capturado | ✓ | ✓ | — | — | — | — |
| Devoluciones físicas, eventos y unidades | ✓ | ✓ | ✓ | — | ✓ | — |

Pedidos con artículos es DISTINCTCOUNT de order_id en FactArticulo: permite hablar de pedidos que contienen un producto, pero no sustituye Pedidos de cabecera ni es aditivo entre productos. El importe de artículos PAID sí puede desglosarse por producto; el capturado y neto no, aunque en el total PAID haya coincidencia aritmética.

Estado de pedido PAID se aplica con KEEPFILTERS: si el usuario selecciona OPEN, el importe PAID es 0, no se reemplaza su selección por PAID. Seleccionar todas las opciones de un slicer incompatible puede seguir ser un filtro directo y devolver BLANK; usar Borrar selección para recuperar un total válido. Un estado local aplicado como filtro de página invalida otras familias según esta matriz; usar alcances locales en las futuras páginas de informe.

## Referencias primarias consultadas

Diseño fundamentado en la separación hechos/dimensiones y direcciones de filtro de [Microsoft: esquema estrella](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema). Calendario explícito y rango completo: [guía de tablas de fechas](https://learn.microsoft.com/en-us/power-bi/guidance/model-date-tables). Son referencias de técnica Power BI, no evidencia comercial ni certificación del modelo propuesto.

Siguiente: [medidas](BI_MEASURES.md), [validación](BI_VALIDATION.md) y [pasos Desktop](BI_IMPLEMENTATION.md). PBIP/TMDL generado y modelo DAX ejecutado en el motor. Sin dashboard ni guardado/reapertura Desktop certificados; completar [cierre manual](BI_AUTOMATION.md).
