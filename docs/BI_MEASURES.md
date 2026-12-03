# Catálogo DAX v1 — Aurelia sintética

Estado: **21 medidas públicas y nueve auxiliares incorporadas al motor Power BI y ejecutadas mediante ADOMD**. Las 21 medidas globales y 16 contextos DAX coincidieron con los resultados esperados. [Evidencia](BI_RUNTIME_VALIDATION.md); faltan interacción V14 y ciclo de guardado/reapertura V16 en Desktop. Fecha: 2026-12-02.

[Modelo, tablas y matriz de filtros](BI_SEMANTIC_MODEL.md). [Archivo completo](bi/MEASURES.dax) incluye nueve auxiliares booleanos y 21 medidas públicas; [consultas de aceptación](bi/VALIDATE.dax) suponen las medidas incorporadas al modelo. Los nombres son exactos, sin renombrar tablas o columnas a mitad de la guía.

## Importación y formatos

MEASURES.dax usa DEFINE MEASURE: son medidas de ámbito de consulta hasta agregarlas al modelo mediante Update model with changes/CodeLens en la vista de consultas DAX. Una consulta que devuelve valores no significa que las medidas quedaron persistidas. Alternativa: Nueva medida, copiar cada definición como `Nombre = expresión`, sin DEFINE/MEASURE/EVALUATE. Requiere Medidas como contenedor. No se generan ni modifican medidas en Desktop automáticamente desde este repositorio.

Las expresiones usan separador coma. Si Desktop tiene separadores DAX localizados, ajustar la opción o la sintaxis en el editor; no cambiar los decimales de los datos CSV. Aplicar formatos desde Modelado, sin usar FORMAT para convertir importes a texto. Para USD usar formato personalizado `"USD "#,0.00` (la tabla abrevia como USD #,0.00). Enteros `#,0`. Medias y medianas pueden ser fraccionarias en centavos: el formato a dos decimales es presentación, no una nueva regla monetaria.

## Protecciones obligatorias

Ocultar los nueve auxiliares con prefijo `_` y colocarlos en carpeta Controles. ISFILTERED evalúa solo filtros directos, lo que permite conservar los filtros comunes que llegan por relaciones. Las únicas columnas locales expuestas como slicers son payment_status, return_status, refund_status y refund_reason. Si se añaden otras dimensiones locales o se exponen fechas/IDs de hechos, hay que extender guardas y validación: esta primera especificación no las cubre.

Cada medida pública usa `IF([_Contexto Familia], cálculo)`. Incompatible → BLANK. Compatible sin datos → 0 para sumas/conteos; media/mediana/min/max → BLANK. No reemplazar esas guardas por REMOVEFILTERS: mostraría un total que parece responder al filtro y no lo hace. El archivo DAX es la definición completa de todas las fórmulas.

| Medida | Grano fuente | Formato | Esperado global | Definición y límite |
|---|---|---|---:|---|
| Pedidos | FactPedido | #,0 | 30 | Cantidad de cabeceras; no cuenta líneas ni eventos. Familia Pedido; compatibilidad según matriz. |
| Pedidos pagados | FactPedido | #,0 | 15 | Cabeceras cuyo estado del pedido es PAID; no conversión. Familia Pedido; compatibilidad según matriz. |
| Importe pedidos pagados USD | FactPedido | USD #,0.00 | 920.00 | Importe esperado en pedidos PAID. No ingreso contable ni capturado por producto. Familia Pedido; compatibilidad según matriz. |
| Importe medio esperado USD | FactPedido | USD #,0.00 | 62.50 | Media de importes esperados en las cabeceras filtradas; ALL por defecto. PAID filtrado: 61.333333… USD. Familia Pedido; compatibilidad según matriz. |
| Mediana importe esperado USD | FactPedido | USD #,0.00 | 52.50 | Mediana del esperado; PAID filtrado: 40 USD. No mediana del cobro neto. Familia Pedido; compatibilidad según matriz. |
| Min importe esperado USD | FactPedido | USD #,0.00 | 5.00 | Mínimo esperado; sin filas debe ser BLANK. Familia Pedido; compatibilidad según matriz. |
| Max importe esperado USD | FactPedido | USD #,0.00 | 185.00 | Máximo esperado; PAID filtrado: 155 USD; sin filas BLANK. Familia Pedido; compatibilidad según matriz. |
| Unidades pedidas | FactArticulo | #,0 | 135 | Unidades en todos los estados, incluidas OPEN/CANCELLED; no demanda real ni unidades netas. Familia Articulo; compatibilidad según matriz. |
| Unidades pagadas | FactArticulo | #,0 | 64 | Unidades de líneas en pedidos PAID, antes de devoluciones. Familia Articulo; compatibilidad según matriz. |
| Importe articulos pagados USD | FactArticulo | USD #,0.00 | 920.00 | Importe de líneas PAID; desglose por producto permitido. No asigna pagos/reembolsos al producto. Familia Articulo; compatibilidad según matriz. |
| Pedidos con articulos | FactArticulo | #,0 | 30 | Pedidos que contienen líneas bajo el filtro de producto. No aditivo entre productos. Familia Articulo; compatibilidad según matriz. |
| Pagos capturados USD | FactPago | USD #,0.00 | 920.00 | Solo capturas contractuales; el campo ya aporta cero para FAILED. Fecha siempre del pedido. Familia Pago; compatibilidad según matriz. |
| Reembolsos completados USD | FactReembolso | USD #,0.00 | 14.00 | Solo COMPLETED; posted ya aporta cero para REQUESTED/FAILED. Sin reparto por producto. Familia Reembolso; compatibilidad según matriz. |
| Saldo neto capturado USD | FactPago + FactReembolso | USD #,0.00 | 906.00 | Diferencia de agregados para la misma cohorte de pedidos. No beneficio ni ingreso contable. Familia Pedido; compatibilidad según matriz. |
| Devoluciones eventos | FactDevolucion | #,0 | 5 | Eventos físicos; desglosar por return_status. No pedidos distintos. Familia Devolucion; compatibilidad según matriz. |
| Unidades por evento devolucion | FactDevolucion | #,0 | 5 | Cantidad nominal de eventos de cualquier estado; no equivale a unidades recibidas. Familia Devolucion; compatibilidad según matriz. |
| Unidades devueltas recibidas | FactDevolucion | #,0 | 3 | Solo unidades RECEIVED; los otros estados aportan cero. Producto se obtiene de la línea original. Familia Devolucion; compatibilidad según matriz. |
| Unidades devolucion pendientes | FactDevolucion | #,0 | 1 | Unidades solicitadas aún pendientes, sin sumarlas a recibidas. Familia Devolucion; compatibilidad según matriz. |
| Reembolsos eventos | FactReembolso | #,0 | 7 | Eventos financieros de cualquier estado; no pedidos distintos. Familia Reembolso; compatibilidad según matriz. |
| Reembolsos comprometidos USD | FactReembolso | USD #,0.00 | 16.00 | REQUESTED + COMPLETED; no sumarlo otra vez al completado ni restarlo para calcular neto capturado. Familia Reembolso; compatibilidad según matriz. |
| Reembolsos pendientes USD | FactReembolso | USD #,0.00 | 2.00 | Importe pendiente que reserva capacidad; no dinero completado. Familia Reembolso; compatibilidad según matriz. |

## Fórmulas públicas exactas

```dax
Pedidos =
    IF([_Contexto Pedido], COALESCE(COUNTROWS(FactPedido), 0))
```

```dax
Pedidos pagados =
    IF([_Contexto Pedido], COALESCE(CALCULATE(COUNTROWS(FactPedido), KEEPFILTERS(DimPedido[order_status] = "PAID")), 0))
```

```dax
Importe pedidos pagados USD =
    IF([_Contexto Pedido], DIVIDE(COALESCE(CALCULATE(SUM(FactPedido[expected_item_cents]), KEEPFILTERS(DimPedido[order_status] = "PAID")), 0), 100))
```

```dax
Importe medio esperado USD =
    IF([_Contexto Pedido], DIVIDE(AVERAGE(FactPedido[expected_item_cents]), 100))
```

```dax
Mediana importe esperado USD =
    IF([_Contexto Pedido], DIVIDE(MEDIAN(FactPedido[expected_item_cents]), 100))
```

```dax
Min importe esperado USD =
    IF([_Contexto Pedido], DIVIDE(MIN(FactPedido[expected_item_cents]), 100))
```

```dax
Max importe esperado USD =
    IF([_Contexto Pedido], DIVIDE(MAX(FactPedido[expected_item_cents]), 100))
```

```dax
Unidades pedidas =
    IF([_Contexto Articulo], COALESCE(SUM(FactArticulo[quantity]), 0))
```

```dax
Unidades pagadas =
    IF([_Contexto Articulo], COALESCE(CALCULATE(SUM(FactArticulo[quantity]), KEEPFILTERS(DimPedido[order_status] = "PAID")), 0))
```

```dax
Importe articulos pagados USD =
    IF([_Contexto Articulo], DIVIDE(COALESCE(CALCULATE(SUM(FactArticulo[line_amount_cents]), KEEPFILTERS(DimPedido[order_status] = "PAID")), 0), 100))
```

```dax
Pedidos con articulos =
    IF([_Contexto Articulo], COALESCE(DISTINCTCOUNT(FactArticulo[order_id]), 0))
```

```dax
Pagos capturados USD =
    IF([_Contexto Pago], DIVIDE(COALESCE(SUM(FactPago[original_captured_cents]), 0), 100))
```

```dax
Reembolsos completados USD =
    IF([_Contexto Reembolso], DIVIDE(COALESCE(SUM(FactReembolso[posted_refund_cents]), 0), 100))
```

```dax
Saldo neto capturado USD =
    IF([_Contexto Pedido], [Pagos capturados USD] - [Reembolsos completados USD])
```

```dax
Devoluciones eventos =
    IF([_Contexto Devolucion], COALESCE(COUNTROWS(FactDevolucion), 0))
```

```dax
Unidades por evento devolucion =
    IF([_Contexto Devolucion], COALESCE(SUM(FactDevolucion[event_quantity]), 0))
```

```dax
Unidades devueltas recibidas =
    IF([_Contexto Devolucion], COALESCE(SUM(FactDevolucion[received_units]), 0))
```

```dax
Unidades devolucion pendientes =
    IF([_Contexto Devolucion], COALESCE(CALCULATE(SUM(FactDevolucion[event_quantity]), KEEPFILTERS(FactDevolucion[return_status] = "REQUESTED")), 0))
```

```dax
Reembolsos eventos =
    IF([_Contexto Reembolso], COALESCE(COUNTROWS(FactReembolso), 0))
```

```dax
Reembolsos comprometidos USD =
    IF([_Contexto Reembolso], DIVIDE(COALESCE(SUM(FactReembolso[committed_refund_cents]), 0), 100))
```

```dax
Reembolsos pendientes USD =
    IF([_Contexto Reembolso], DIVIDE(COALESCE(CALCULATE(SUM(FactReembolso[recorded_amount_cents]), KEEPFILTERS(FactReembolso[refund_status] = "REQUESTED")), 0), 100))
```

## Ejemplos de contexto esperado

- Estado pedido OPEN: Pedidos=10; Pedidos pagados=0; importe PAID=0; capturado/reembolso/neto=0. KEEPFILTERS conserva la intersección, no fuerza PAID.
- Producto SIM-RING: unidades=74, unidades PAID=39, importe de artículos PAID=640 USD, pedidos con artículos=30, recibidas=2. Pedidos de cabecera, capturado, reembolsos y neto deben ser BLANK.
- return_status=REQUESTED: eventos físicos=1, cantidad nominal=1, recibidas=0, pendientes=1. Medidas financieras y de cabecera deben ser BLANK.
- refund_status=REQUESTED: eventos financieros=1, completado=0 USD, pendiente/comprometido=2 USD; capturado y neto BLANK.
- payment_status=FAILED: capturado=0 USD; reembolsos y neto BLANK; no interpretar importe intentado como dinero capturado.

Los pedidos con artículos por producto son 19, 14 y 30 para SIM-EARRING, SIM-PENDANT y SIM-RING; el total distinto es 30, no 63. Un total de matriz DAX recalcula la medida en su contexto total; no debe sumar conteos distintos por producto.

No se incluyen margen, beneficio, ingresos contables, conversión, clientes, cohortes de clientes o RFM. No hay base suficiente. Los ejemplos temporales del plan son cohortes por fecha de pedido, no cohortes de clientes.

## Referencias oficiales

- [ISFILTERED](https://learn.microsoft.com/en-us/dax/isfiltered-function-dax): filtro directo de tabla/columna; fundamento de guardas.
- [KEEPFILTERS](https://learn.microsoft.com/en-us/dax/keepfilters-function-dax): intersección con selección existente.
- [Vista de consultas DAX](https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view): diferencia entre medida de consulta y persistencia en el modelo.

Las referencias verifican técnica/sintaxis documentada. La ejecución real se acredita por BI_RUNTIME_VALIDATION.md, no por las referencias. La aceptación completa Desktop sigue pendiente.
