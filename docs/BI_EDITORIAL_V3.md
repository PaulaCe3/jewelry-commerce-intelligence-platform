# Aurelia — refinamiento editorial v3

**Aceptación posterior, 2026-12-05:** la propietaria aprobó estéticamente esta versión. [Acta](BI_ACCEPTANCE.md): snapshot local aceptado; V14 y persistencia/reapertura comprobadas. V16 sigue parcial por fallo de actualización tras reapertura. Las menciones a aceptación estética pendiente de la narración de implementación siguiente quedan como antecedente histórico.

Actualización: 2026-12-05. Demostración sintética original de PLATHEL. Conserva la dirección Mineral / Mar, Fjord Blue y musgo; no sustituye ni sobrescribe las versiones anteriores. No implica aceptación estética final, cierre de BI ni resolución del refresco Desktop pendiente.

## Ediciones y reproducción

Dos copias locales independientes:

- `data/aurelia/bi/Aurelia_editorial_v3_es/Aurelia.pbip`: Resumen ejecutivo, Product Intelligence y Devoluciones y reembolsos; navegación corta «Postventa».
- `data/aurelia/bi/Aurelia_editorial_v3_en/Aurelia.pbip`: Executive Overview, Product Intelligence y Returns & Refunds.

Desde la raíz, con Python estándar y la copia Fjord guardada disponible:

```powershell
python -B tools/bi/build_editorial_dashboard.py --locale es --output data/aurelia/bi/Aurelia_editorial_v3_es
python -B tools/bi/build_editorial_dashboard.py --locale en --output data/aurelia/bi/Aurelia_editorial_v3_en
python -B tests/test_dashboard_editorial.py
python -B tests/test_dashboard_plathel.py
```

El destino debe ser nuevo y estar dentro de `data/aurelia/bi`. Para repetir, elegir otro nombre. El generador conserva el SVG original del wordmark de la fuente guardada y no copia cachés ni fuentes tipográficas. Una generación puede dejar una carpeta incompleta si falla la escritura: no se considera una entrega válida. No requiere descargar recursos ni regenerar datos. Los proyectos, PDFs de control, snapshots y bases se mantienen excluidos de Git.

La edición inglesa traduce la presentación; conserva cultura del modelo y sus formatos monetarios históricos. No promete formato regional estadounidense: los separadores siguen la configuración existente. Se evaluó separar USD del importe y se conservó el prefijo monetario dinámico, retirando su repetición en las etiquetas de tarjetas. No se añadieron medidas de texto ni cifras estáticas para simular importes.

Los textos nativos del control, como «Todas» cuando no hay selección, siguen el idioma español de Desktop incluso en la copia inglesa. No son estados del negocio ni se sustituyen alterando datos. No se cambió el idioma global de la aplicación: la revisión de una interfaz enteramente inglesa queda pendiente en el entorno consumidor correspondiente.

## Presentación sin cambiar claves ni cálculos financieros

Se agregan cinco columnas calculadas de texto en cada copia. Las columnas originales permanecen, se ocultan en el panel y siguen sosteniendo las relaciones y las condiciones originales de las medidas. No cambian fuentes, consultas M, granularidades ni relaciones.

| Tabla / columna nueva | Clave original | Español | Inglés |
|---|---|---|---|
| DimProducto / product_label | product_code | Anillos; Aros; Colgantes | Rings; Earrings; Pendants |
| DimPedido / order_status_label | order_status | Pagado; Abierto; Cancelado | Paid; Open; Cancelled |
| FactPago / payment_status_label | payment_status | Capturado; Fallido | Captured; Failed |
| FactDevolucion / return_status_label | return_status | Recibida; Solicitada; Rechazada | Received; Requested; Rejected |
| FactReembolso / refund_status_label | refund_status | Completado; Pendiente; Fallido | Completed; Pending; Failed |

El catálogo controlado y sus correspondencias exactas están en `LABELS` del generador. Un valor no catalogado produce el marcador técnico `Unmapped`; la aceptación exige cero marcadores o blancos en las cinco columnas mediante un control DAX específico. No se interpreta un estado desconocido como operación válida. La primera implementación con `ERROR()` se rechazó en ejecución por tipo variant en columna calculada; fue corregida y se reejecutaron los contrastes.

`_Filtro Producto` ya inspecciona toda DimProducto y detecta product_label sin cambios. Se amplían **solo tres guardas técnicas**: `_Filtro Pago`, `_Filtro Devolucion` y `_Filtro Reembolso` agregan OR ISFILTERED de su columna de presentación. Esto impide que un filtro sobre etiquetas eluda las restricciones anteriores. Los cálculos y formatos de las 21 medidas públicas permanecen intactos; no se atribuyen pagos o reembolsos financieros a productos. Se mantienen nueve tablas, ocho relaciones y 30 medidas, incluidas nueve auxiliares.

## Diseño y tipografía

- Sin numeración de navegación ni secciones. Se retiran las dos leyendas que únicamente traducían códigos; permanecen la advertencia sintética y las notas metodológicas.
- Tres páginas y 59 elementos nativos, incluyendo textos, filtros, marca y acciones; no son 59 indicadores.
- Retícula 1440 × 900, márgenes de 48, franja común de filtros, dos regiones físicas/financieras separadas en postventa. Segmentadores de 96 px de altura, títulos legibles y valores completos. El reset conserva una acción nativa ClearAllSlicers; no borra filtros de panel ni de otras páginas.
- Barras horizontales de productos, categorías ordenadas por la medida principal y sin etiquetas inclinadas. En los gráficos de unidades recibidas y reembolsos se desactivan etiquetas de datos para retirar ceros repetidos; se conservan categorías de cero, ejes, barras, tarjetas y consulta contextual. No se eliminan registros ni categorías.
- El gráfico de reembolsos utiliza la medida preexistente Reembolsos comprometidos USD por estado: completados y pendientes se distinguen mediante categorías y color; fallidos permanece como categoría de importe cero. Así se evitan dos series casi vacías y una leyenda redundante, conservando barras legibles y el orden por importe. No cambia el cálculo de esa medida ni el neto.
- Fjord `#3E5862`: navegación e información analítica. Musgo `#657B56`: pagados, recibidos y completados. Graphite `#404245`: neutral. Platinum `#B9BABA`: cancelaciones/rechazos secundarios. Deep Rock `#141616`: identidad y saldo neto. La segunda serie estadística es neutral, no una operación completada.
- Space Grotesk en títulos, encabezados y cifras; Switzer en cuerpo y gráficos, Medium en etiquetas y Semibold en navegación y reset. Configuración individual por visual además del tema reutilizable. Inter no forma parte de esta edición vigente; no se reescriben los entregables históricos protegidos.

Space Grotesk Regular/Bold se instaló para el usuario desde los archivos locales, con autorización expresa de la propietaria; sin descargas. Switzer ya estaba instalada. Se verificaron nombres reales de familia y se activaron los recursos de fuentes en Windows. La primera sesión de Desktop y su exportación usaban Times New Roman por sustitución; se documentó el fallo y no se lo aceptó como validación. Tras cerrar las sesiones previas y abrir una sesión limpia, se revisó el renderizado y la exportación PDF nativa.

Los PDF de control español e inglés acreditan SpaceGrotesk-Regular, SpaceGrotesk-Bold, Switzer-Regular, Switzer-Medium y Switzer-Semibold en sus recursos tipográficos. La presencia residual de Segoe UI corresponde al texto nativo «Power BI Desktop», no a contenido PLATHEL. El wordmark se conserva vectorial, sin editar sus paths ni proporciones. No se publican archivos de fuentes ni recursos internos.

Se detectó además transparencia predeterminada de 50 % en el relleno de los botones. El generador la fija explícitamente a cero y configura la forma y el espacio de icono mediante el contrato nativo de dos entradas. El reset se reconoce por fondo Fjord opaco, etiqueta Semibold y foco/tooltip nativos. Contraste Fjord/Foam: 6,56:1; musgo/Foam: 4,03:1, limitado a cifras grandes y marcas, con etiquetas pequeñas oscuras. No es una certificación integral de accesibilidad.

## Validación ejecutada

- Nueve pruebas editoriales y 13 pruebas de la variante anterior ejecutadas y aprobadas. Comprueban geometría, determinismo, bindings comerciales, tipografía configurada, contratos de botones, conservación de expresiones financieras en fixtures y casos DAX preparados. Las pruebas de configuración no certifican renderizado.
- Dos generaciones completas independientes desde la misma fuente produjeron **89 archivos con SHA-256 idénticos**. Se usaron destinos temporales propios bajo el área BI privada y se limpiaron al finalizar, sin tocar las copias de entrega.
- En **cada edición**: 28/28 contrastes DAX coincidentes: 16 históricos, 11 contextos equivalentes usando etiquetas y un control de cobertura de los cinco catálogos. Los alias de salida del validador se mantienen estables; se corrigió una sustitución que traducía accidentalmente el alias PAID, y se normalizó a cero el conteo vacío del control de cobertura. No se cambiaron resultados esperados para encubrir fallos del modelo.
- El motor verificó nueve tablas, ocho relaciones activas simples, 21 medidas públicas y nueve auxiliares, calendario y conteos históricos. Evidencia privada: `qa/validation_results.json` de cada proyecto. El validador histórico se reutiliza sin modificar su código ni sus 16 casos.
- Interacción española comprobada: Anillos devuelve 74 unidades, 39 pagadas y USD 640; Restablecer filtros devuelve 135 / 64 / USD 920. También se comprobó Pagado y su restablecimiento durante la iteración. Las guardas sobre todas las etiquetas de estados se contrastan mediante DAX; no se afirma prueba manual exhaustiva de todas las combinaciones.
- Interacción inglesa comprobada: Rings devuelve 74 / 39 / USD 640 y Reset filters devuelve 135 / 64 / USD 920. Navegación entre las tres páginas y revisión de sus textos comerciales efectuadas en Desktop; las tres páginas exportadas se inspeccionaron visualmente en imágenes de 1440 px.
- Revisión de las tres páginas españolas en Desktop, a ajuste de página y detalle a 100 %, y exportación nativa de control. Se distinguen menús, barras de selección, toolbars y paneles de edición de los elementos del lienzo. Un PDF es una representación estática; no prueba el modo interactivo de Power BI Service, donde no se publicaron modelos ni datos.

La última simplificación del gráfico financiero español se comprobó adicionalmente en una apertura nueva de sus archivos guardados. El PDF español de tipografía/layout se obtuvo durante la iteración anterior a esa simplificación; no se presenta como captura exacta de ese último gráfico. El PDF inglés sí contiene el gráfico final de una sola serie. Las evidencias de motor y las comprobaciones de integridad corresponden a las dos copias actuales.

Se contrastaron además las expresiones de las 30 medidas con la fuente Fjord: solo difieren las tres guardas declaradas. Las 21 medidas públicas, los ocho enlaces y los cuerpos de todas las particiones originales se conservan; los siete hashes de entradas coinciden con el baseline EDA. No se vuelve a afirmar acceso o comprobación del hash de la base REES46 retenida.

Para repetir el contraste contra la sesión propia identificada con `discover_runtime.py`:

Entorno ejecutado: Power BI Desktop 2.160.1151.0 y SDK TOM/ADOMD incluidos en su instalación, mediante Windows PowerShell 5.1/.NET Framework. No se instalaron dependencias de Python ni herramientas adicionales.

```powershell
python -B tools/bi/validate_editorial.py --server localhost:<puerto> --database <id> --project data/aurelia/bi/Aurelia_editorial_v3_es --pbi-pid <pid> --locale es
```

Para inglés, cambiar proyecto y locale a `en`, con su puerto, ID y PID reales. No reutilizar los de otra sesión. La copia nueva debe estar procesada con `apply_runtime.py` o actualización autorizada de Desktop antes de evaluar los casos. La salida genérica conserva `manual_pending` para V14/V16: V14 tiene confirmación histórica de la propietaria; no significa que se haya repetido toda la interacción visual sobre cada contexto.

## Límites y siguiente paso

V16 sigue parcial por el bloqueo previo Formula.Firewall en el refresco de interfaz; esta entrega no desactiva privacidad, no cambia M ni afirma resolverlo. Guardado/reapertura y refresco técnico TOM se distinguen del refresco normal Desktop. Resolverlo y completar V16 sigue pendiente.

Las fuentes personalizadas deben estar instaladas en cada equipo consumidor: Power BI no las distribuye dentro del PBIP. Esta versión de Desktop puede retener la caché anterior; reiniciar todas sus sesiones tras instalar fuentes. Se observó también que exportar desde ajuste de página puede conservar una escala reducida en la primera página: para el PDF de control se comprobó zoom 100 % y se verificó la salida, sin reparar o redibujar el PDF. Los PDF son evidencias privadas de QA, no el informe ejecutivo final de BI.

Falta aceptación estética de la propietaria y validación en la resolución y entorno de consumo definitivos. No se declara cerrado BI ni se inicia ML. DE y EDA conservan su cierre aceptado.

Referencias técnicas: [TMDL de Microsoft](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview), [fuentes personalizadas y limitaciones](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-troubleshoot), [formato visual sin cambiar el modelo](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-custom-format-strings), [contrato de botones PBIR de Microsoft](https://github.com/microsoft/skills-for-fabric/blob/main/skills/powerbi-report-cli/references/authoring/button.md).
