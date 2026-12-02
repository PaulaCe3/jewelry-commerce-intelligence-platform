# Aceptación funcional del EDA v1 — Aurelia Jewelry

Fecha: 2026-12-02. Caso exclusivamente sintético; empresa ficticia.

## Decisión y fundamento

**EDA v1: CERRADO Y ACEPTADO dentro del alcance descriptivo documentado.** Se registra la instrucción de la propietaria de formalizar el cierre sobre la evidencia existente. No es una auditoría nueva ni se atribuye esta aceptación al futuro modelo Power BI.

Implementación publicada en el commit `5f5023e` (`feat: add reproducible Aurelia synthetic EDA`). [Informe y método](AURELIA_EDA.md); código y pruebas históricos permanecen intactos.

Evidencia registrada el 2026-10-21: ocho pruebas aprobadas en 1.001 s, cero fallos/errores/omisiones; EDA ejecutado con conciliación PASSED. Se verificaron coincidencia celda a celda CSV/SQLite, agregados entre granularidades, detección de alteraciones y doble conteo, reproducción byte a byte, protección de entradas y parseo de SVG. Estos resultados son históricos: las pruebas no se reejecutaron para firmar este cierre.

Resultados aceptados del snapshot seed42/orders30: 30 pedidos, 70 líneas, 3 productos, 35 pagos, 5 devoluciones y 7 reembolsos; 135 unidades pedidas, 64 en pedidos PAID; importe de pedidos PAID y capturado 920 USD; reembolso completado 14 USD; neto 906 USD. Pedidos PAID/OPEN/CANCELLED: 15/10/5. Devoluciones RECEIVED/REQUESTED/REJECTED: 3/1/1 eventos.

## Contraste acotado en esta etapa

El 2026-12-02 se leyeron las seis exportaciones existentes, sin regenerarlas. Sus SHA-256 coinciden con los registrados por results.json del EDA. Se comprobaron cardinalidades y claves necesarias para el diseño BI, y la posibilidad de añadir product_code a cada devolución por su línea original. Las consultas SQLite de referencia se ejecutan en modo read-only; resultados y alcance en [plan de validación BI](BI_VALIDATION.md).

## Qué se acepta y qué no

Se aceptan el código EDA, tablas agregadas, visualizaciones exploratorias estáticas, diccionario de indicadores, conciliación y reproducción dentro del entorno y muestra probados. No se acredita representatividad estadística, causalidad, calidad predictiva, retorno económico ni resultados observados de un comercio real. El parseo SVG y sus pruebas no se confunden con una aceptación visual de un dashboard.

No incluye modelo Power BI implementado, compilación/ejecución de nuevas medidas DAX, validación de las seis vistas en Desktop ni dashboard definitivo. La aceptación inicial Power BI de Data Engineering cubría solo analytics_orders y tres medidas; se conserva ese alcance. No se reabre Data Engineering v1, no se altera el entregable corporativo aprobado y no se incorporan otras fuentes.

## Continuidad

Siguiente etapa autorizada: especificación del modelo semántico, medidas, filtros y validación. [Modelo](BI_SEMANTIC_MODEL.md), [catálogo](BI_MEASURES.md), [implementación Desktop](BI_IMPLEMENTATION.md). La implementación/aceptación BI sigue pendiente. La documentación de aceptación se versiona junto con la especificación BI.
