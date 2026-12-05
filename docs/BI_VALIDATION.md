# Validación del modelo semántico — Aurelia sintética

**Actualización 2026-12-05:** [acta de aceptación acotada](BI_ACCEPTANCE.md) y [registro nuevo](BI_CLOSURE_VALIDATION.md). V14 confirmada por la propietaria y comprobada en UI; persistencia/reapertura aprobadas; actualización normal tras reapertura NO APROBADA por privacidad. Los estados pendientes de las tablas siguientes corresponden al registro histórico del 02/12, no reemplazan la evidencia posterior.

Fecha: 2026-12-02. **Referencia comprobada y modelo implementado/procesado en motor Power BI.** [Evidencia ejecutada](BI_RUNTIME_VALIDATION.md): 16 contrastes DAX coincidentes; V01–V13 y V15 aprobados en motor, V14/V16 parciales. No confundir estos resultados con guardar/reabrir o interactuar por UI en Desktop.

## Evidencia y reproducción

Ocho pruebas EDA históricas aprobadas; no reejecutadas. La aceptación de [EDA](EDA_ACCEPTANCE.md) utiliza esa evidencia. Para esta etapa se hizo un contraste acotado: seis CSV con hashes iguales al results.json del EDA; claves únicas de cada entidad, referencias de pedido/producto y lookup de devolución por línea. Ocho consultas de [REFERENCE.sql](bi/REFERENCE.sql) ejecutadas sobre SQLite read-only. El hash de SQLite coincide con el EDA y antes/después de leerlo. No se generaron datos.

Repetir desde la raíz con la biblioteca estándar:

```powershell
python -B docs/bi/check_reference.py
```

Requiere paquete local seed42/orders30 y results.json histórico del EDA. No descarga, regenera, deduplica o escribe archivos; si falta o cambia una entrada falla, sin omisión silenciosa. No usar python -O: las aserciones forman parte de la comprobación. Salida esperada:

```text
BI_REFERENCE_PASS queries=8 csv_hashes=6 unique_keys=6 fk_checks=passed sqlite_hash_unchanged=true
DAX_NOT_EXECUTED POWER_QUERY_NOT_EXECUTED DESKTOP_ACCEPTANCE_PENDING
```

## Niveles de validación

| Nivel | Estado de esta entrega | Evidencia requerida para aprobar BI |
|---|---|---|
| Referencia EDA/CSV/SQLite | Ejecutado satisfactoriamente | Hashes, claves, referencias y ocho consultas agregadas |
| Preparación M | Procesada; nueve particiones Ready y conteos observados | Tipos, errores cero, conteos, lookup many-to-one sin expansión |
| Relaciones | Ocho relaciones exactas observadas por TOM | Captura de ocho relaciones activas 1:* Simple y calendario marcado |
| Medidas DAX | 30 incorporadas; 21 públicas y contextos evaluados por ADOMD | Compilación en Desktop y todas las consultas esperadas |
| Interacción y filtros | DAX comprobado; interacción V14 UI pendiente | Casos positivos, incompatibilidades BLANK y combinaciones |
| Persistencia y refresco PBIX | Refresco TOM/reconexión comprobados; guardar/reabrir Desktop pendiente | Guardar/reabrir/refrescar copia nueva sin cambiar totales |

## Resultados globales de referencia

| Medida / control | Esperado sin filtros |
|---|---:|
| FactPedido / FactArticulo / FactPago / FactDevolucion / FactReembolso | 30 / 70 / 35 / 5 / 7 |
| DimPedido / DimProducto / DimFechaPedido | 30 / 3 / 365 |
| Pedidos / pedidos PAID | 30 / 15 |
| OPEN / CANCELLED | 10 / 5 |
| Unidades / unidades PAID | 135 / 64 |
| Importe esperado en pedidos PAID / artículos PAID | 920 / 920 USD |
| Capturado / completado / neto | 920 / 14 / 906 USD |
| Eventos devolución / unidades nominales / recibidas / pendientes | 5 / 5 / 3 / 1 |
| Eventos reembolso / comprometido / pendiente | 7 / 16 / 2 USD (últimos dos monetarios) |
| Media / mediana / mínimo / máximo esperado ALL | 62.50 / 52.50 / 5 / 185 USD |
| Media / mediana / mínimo / máximo esperado PAID | 61.333333… / 40 / 5 / 155 USD |

El calendario de 365 filas se observó en el motor mediante COUNTROWS, DataCategory=Time y Date.IsKey=true; la certificación visual Desktop sigue pendiente. Comprobar Date única, sin blancos ni huecos, año completo 2025; no interpretar días sin pedidos como filas perdidas.

## Desgloses comprobados como referencia

| Producto | Unidades ALL | Unidades PAID | Artículos PAID USD | Pedidos distintos con producto | Recibidas |
|---|---:|---:|---:|---:|---:|
| SIM-EARRING | 36 | 14 | 160 | 19 | 1 |
| SIM-PENDANT | 25 | 11 | 120 | 14 | 0 |
| SIM-RING | 74 | 39 | 640 | 30 | 2 |
| Total | 135 | 64 | 920 | 30 | 3 |

No sumar 19+14+30 para contar pedidos; DISTINCTCOUNT debe recalcular el total. PENDANT no tiene evento de devolución: la consulta SQL de eventos por producto no devuelve esa fila; el modelo muestra 0 porque DimProducto aporta la categoría y la medida usa COALESCE. No atribuir 14 USD de reembolsos a esos productos.

| Estado devolución | Eventos | Cantidad nominal | Recibidas | Pendientes |
|---|---:|---:|---:|---:|
| RECEIVED | 3 | 3 | 3 | 0 |
| REQUESTED | 1 | 1 | 0 | 1 |
| REJECTED | 1 | 1 | 0 | 0 |

| Estado reembolso | Eventos | Completado USD | Comprometido USD | Pendiente USD |
|---|---:|---:|---:|---:|
| COMPLETED | 5 | 14 | 14 | 0 |
| REQUESTED | 1 | 0 | 2 | 2 |
| FAILED | 1 | 0 | 0 | 0 |

El importe nominal del intento FAILED es 1 USD; no entra en completado/comprometido/pendiente ni debe sumarse a dinero transferido.

## Casos obligatorios en Desktop

Ejecutar [VALIDATE.dax](bi/VALIDATE.dax) con las medidas persistidas de [MEASURES.dax](bi/MEASURES.dax), sin diseñar todavía un dashboard. No se acepta una revisión visual del código como si fuera ejecución.

| Caso | Filtro / acción | Esperado | Estado |
|---|---|---|---|
| V01 | Sin filtro | Globales anteriores; diferencias en centavos=0 | APROBADO motor (ADOMD) |
| V02 | DimPedido estado OPEN | Pedidos=10; PAID=0; importe PAID/capturado/reembolso/neto=0 | APROBADO motor (ADOMD) |
| V03 | DimPedido estado CANCELLED | Pedidos=5; importe PAID/capturado/reembolso/neto=0 | APROBADO motor (ADOMD) |
| V04 | SIM-RING | Unidades 74, PAID 39, artículos PAID 640 USD, pedidos con artículos 30, recibidas 2; cabeceras/capturado/reembolso/neto BLANK | APROBADO motor (ADOMD) |
| V05 | SIM-PENDANT | Recibidas=0; no perder categoría; medidas financieras BLANK | APROBADO motor (ADOMD) |
| V06 | return_status=REQUESTED | Evento=1, nominal=1, recibidas=0, pendientes=1; otras familias BLANK | APROBADO motor (ADOMD) |
| V07 | refund_status=REQUESTED | Evento=1, completado=0, pendiente/comprometido=2 USD; capturado/neto BLANK | APROBADO motor (ADOMD) |
| V08 | payment_status=FAILED | Capturado=0; reembolso/neto BLANK | APROBADO motor (ADOMD) |
| V09 | Fecha pedido 01–15 enero | Pedidos=15; capturado 385, completado 14, neto 371 USD | APROBADO motor (ADOMD) |
| V10 | Fecha pedido 16–30 enero | Pedidos=15; capturado 535, completado 0, neto 535 USD | APROBADO motor (ADOMD) |
| V11 | 2025-02-01 | Conteos/sumas=0, distribución BLANK | APROBADO motor (ADOMD) |
| V12 | Producto + estado PAID | Desgloses de artículos PAID anteriores; no forzar cabecera ni importes financieros | APROBADO motor (ADOMD) |
| V13 | Producto + refund_status | Todas las familias incompatibles BLANK; no 0 artificial ni total ignorando filtro | APROBADO motor (ADOMD) |
| V14 | Quitar filtro incompatible | Restaurar totales; probar Borrar selección y no solo Seleccionar todo | PARCIAL: DAX correcto; UI pendiente |
| V15 | Totales por producto | Unidades/importes aditivos; pedidos distintos total=30; no mostrar tarjetas financieras dentro de un visual por producto | APROBADO motor (ADOMD) |
| V16 | Guardar, cerrar, reabrir, actualizar | Medidas persisten y mismas referencias/totales; sin archivos fuente modificados | PARCIAL: refresco/reconexión correctos; guardar/reabrir pendiente |

Una matriz puede recalcular 906 USD en su total general aunque cada fila de producto sea BLANK al retirar el contexto de producto. Eso no autoriza usarla para un desglose financiero por producto: mantener esos visuales fuera del diseño. No sustituir BLANK por cero para aparentar compatibilidad.

V13 no tiene aún una consulta específica en VALIDATE.dax: añadir en una consulta de QA `CALCULATETABLE(ROW("Neto", [Saldo neto capturado USD], "Unidades", [Unidades pedidas]), TREATAS({"SIM-RING"}, DimProducto[product_code]), TREATAS({"REQUESTED"}, FactReembolso[refund_status]))`. Ambos resultados deben ser BLANK. V12 puede ejecutarse combinando DimProducto y estado PAID con SUMMARIZECOLUMNS. V14/V16 requieren acciones de Desktop, no solo consulta DAX.

## Tolerancias y registro

Conteos y sumas de enteros: igualdad exacta; reconvertir las sumas USD a centavos para contrastar y exigir cero diferencia de centavos. Medias/medianas: comparar con la fracción original y presentación a dos decimales; el medio PAID es 920/15, no exactamente 61.33. No alterar datos para que un formato visual cuadre.

Registrar versión Desktop, fecha, ejecutor, rutas locales solo en evidencia privada, captura del modelo, resultado real de cada V01–V16 y desviaciones. No publicar PBIX/datos como evidencia automática. **BI solo podrá aceptarse totalmente cuando también se complete la interacción V14 y guardar/reabrir V16.** M, relaciones, medidas y contextos de filtro ya cuentan con evidencia del motor. Este documento y el cierre EDA no satisfacen por sí solos esa condición.
