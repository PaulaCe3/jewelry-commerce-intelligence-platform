# Aceptación de Data Analytics & Business Intelligence v1

Fecha: 2026-12-05. Aurelia Jewelry es una empresa ficticia; todos los importes y operaciones son sintéticos.

> Actualización 2026-12-22: la condición V16 registrada en esta acta quedó resuelta y aprobada para Power BI Desktop local, sin desactivar privacidad. El detalle ejecutado y sus límites están en [BI_V16_CLOSURE.md](BI_V16_CLOSURE.md); el resto de esta acta conserva la evidencia histórica del 05/12.

## Dictamen y alcance

**ACEPTADO CON CONDICIONES para consulta e interacción del snapshot local validado. El cierre operativo integral de BI continúa pendiente de V16.** No se declara que la actualización normal sea reproducible después de reabrir Desktop.

El EDA v1 conserva su [cierre aceptado](EDA_ACCEPTANCE.md), sin modificaciones ni nuevas ejecuciones. La propietaria aprobó estéticamente la última versión editorial v3 del dashboard, según su instrucción expresa en esta sesión. Se registra además su confirmación histórica de V14; el restablecimiento se volvió a ejecutar en Desktop en esta entrega. La aprobación estética no sustituye el control de actualización.

Versión aceptada: generador, tema y etiquetas publicados en `0ab89d0c90964afe811825b2387ae92092386637`. Proyecto principal local: `data/aurelia/bi/Aurelia_editorial_v3_es/Aurelia.pbip`; edición inglesa independiente: `data/aurelia/bi/Aurelia_editorial_v3_en/Aurelia.pbip`. No se modificó su diseño ni las fórmulas financieras para este cierre. El guardado normal de Desktop conserva el snapshot; no supone regenerar el Warehouse.

## Evidencia ejecutada para esta aceptación

Power BI Desktop 2.160.1151.0, TOM/ADOMD instalado, Windows PowerShell 5.1. La sesión nueva se abrió desde el proyecto español guardado. Evidencia privada: `evidencias/validation_results.json` y `observed.json` del entregable corporativo.

- Nueve tablas, ocho relaciones activas 1:* de filtro simple, 21 medidas públicas y nueve auxiliares comprobadas; particiones Ready en la sesión reabierta.
- **28/28 contrastes DAX coincidentes**: los 16 históricos, 11 contextos con etiquetas comerciales y un control de cobertura sin blancos ni `Unmapped`.
- Siete SHA-256 de entradas (seis CSV y SQLite Aurelia) iguales al baseline EDA antes/después de la validación. No se comprobó el hash de la base SQLite REES46 retenida.
- Navegación mediante botones nativos entre Postventa, Product Intelligence y Resumen ejecutivo comprobada en Desktop. En modo edición se activa la acción con Ctrl+Enter.
- Filtro Anillos: 74 unidades, 39 pagadas, USD 640 en artículos pagados; Restablecer filtros devuelve 135 / 64 / USD 920.
- Filtro físico Recibida: tres eventos y tres unidades recibidas; reembolsos financieros permanecen en siete eventos, USD 14 completados y USD 2 pendientes. Restablecer devuelve cinco eventos físicos. Comprueba alcance local, no todas las combinaciones posibles de UI.
- Guardar, cerrar y reabrir comprobados: el resumen conserva 30 pedidos, 15 pagados, USD 920 capturados, USD 14 reembolsados y USD 906 netos. Los contrastes se ejecutaron después de reabrir y del intento de actualización descrito abajo.
- Exportación PDF nativa nueva de las tres páginas españolas, sin filtros; utilizada como fuente de las capturas del informe. No se reconstruyeron gráficos ni se publicaron datos en Power BI Service.

## V16: resultado mixto, pendiente explícito

La primera actualización mediante Inicio > Actualizar en la sesión previamente abierta completó y volvió al lienzo. Después de guardar, cerrar y reabrir, se repitió la misma acción: **falló** con siete consultas bloqueadas. Mensaje observado en FactDevolucion, paso Final: acceso a orígenes con niveles de privacidad que no se pueden utilizar juntos. Es el bloqueo de combinación de Power Query documentado previamente como Formula.Firewall.

Los datos persistidos siguieron disponibles y los 28 contrastes posteriores coincidieron. Esto **no prueba** que la última actualización se haya completado ni que haya sustituido íntegramente los datos. No se cambió privacidad, no se desactivó el firewall ni se modificaron las consultas M para presentar un éxito aparente.

V16 se divide por tanto en persistencia/reapertura **APROBADA** y actualización normal reproducible **NO APROBADA**. La aceptación del snapshot no habilita prometer refresco fiable, publicación productiva o actualización programada.

## Aceptado y excluido

Aceptados: EDA descriptivo histórico, modelo y medidas del snapshot, separación de granularidades, guardas y etiquetas, diseño v3 aprobado, navegación/restablecimiento comprobados y documento corporativo. La edición inglesa conserva la evidencia de 28 contrastes de la entrega editorial anterior; no se repitió su ciclo completo de UI en este cierre. Mantiene idioma nativo y cultura numérica dependientes del entorno documentado.

Excluidos: cierre operativo integral, Power BI Service, gateway, RLS, refresco programado, pruebas exhaustivas de todos los filtros/resoluciones, datos empresariales reales, ingresos contables, beneficio, rentabilidad por producto, clientes/cohortes/RFM, causalidad y ML. Las guardas DAX no son una política de seguridad.

Para ampliar la aceptación: resolver la combinación de consultas sin debilitar privacidad, repetir guardar/cerrar/reabrir/actualizar en una sesión limpia, verificar que todas las cargas terminan y reejecutar los contrastes y hashes. No se exige otra auditoría documental general.

## Entregable y continuidad

[Informe corporativo y reproducción](BI_DELIVERABLE.md). [Registro de controles](BI_CLOSURE_VALIDATION.md). DE, EDA y el entregable corporativo anterior permanecen intactos. Machine Learning no se inicia.
