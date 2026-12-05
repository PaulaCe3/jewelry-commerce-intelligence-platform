# Aurelia — dashboard PLATHEL v2

**Versión histórica conservada.** El refinamiento vigente está en [BI editorial v3](BI_EDITORIAL_V3.md): dos ediciones independientes, etiquetas comerciales, Space Grotesk/Switzer y guardas ampliadas de presentación. Este documento conserva las decisiones y evidencias de v2.

Fecha: 2026-12-03. Demostración exclusivamente sintética. Implementación de presentación; no modifica Data Engineering, EDA ni la lógica del modelo semántico. La aceptación estética de la propietaria permanece pendiente. No se genera todavía el informe ejecutivo final de BI.

## Actualización cromática — 2026-12-04

Por instrucción expresa de la propietaria se incorporan Fjord Blue `#3E5862` y verde musgo `#657B56`, manteniendo Mineral / Mar como base. Esta instrucción sustituye el musgo `#4F5948` del diseño inicial del 03/12 para este dashboard; no modifica los manuales ni los recursos originales de marca.

| Rol | Aplicación |
|---|---|
| Fjord Blue | Pestaña activa, descriptor institucional, capturado, importes de artículos y reembolsos pendientes; series financieras y de unidades pedidas. |
| Verde musgo | Pedidos/unidades pagados, unidades recibidas y reembolsos completados; segunda serie descriptiva con leyenda explícita. No significa completado en toda serie estadística. |
| Deep Rock | Bloque de saldo neto y títulos de mayor jerarquía. |
| Neutros Mineral / Mar | Fondos, estructura, etiquetas, operaciones físicas por estado y espacio negativo predominantes. |

Contraste calculado con luminancia relativa sRGB: Fjord/Foam **6,56:1**; musgo/Foam **4,03:1**; Deep Rock/Foam **15,77:1**. El musgo se limita a cifras grandes y marcas gráficas, no texto pequeño. Las etiquetas se mantienen oscuras. Leyendas, valores y posiciones diferencian series: no dependen solo del color. Esto no constituye una certificación integral de accesibilidad.

La pestaña activa es un textbox nativo con fondo Fjord y texto Foam; los otros dos destinos conservan botones de navegación. Se evita el estado deshabilitado que Desktop atenúa al apuntar un botón a su propia página. Se comprobaron visualmente las tres páginas y la navegación Resumen → Productos → Postventa → Resumen; las pruebas verifican acciones de limpieza, geometría y aislamiento de filtros. No se afirma una nueva ejecución exhaustiva de segmentadores ni de V16; siguen vigentes sus evidencias y limitaciones anteriores.

Variante privada independiente: `data/aurelia/bi/Aurelia_dashboard_PLATHEL_v2_fjord/Aurelia.pbip`. Se conservaron las versiones anteriores. La suite actual contiene **13 pruebas aprobadas**, incluidas cuatro nuevas de contraste, roles, presencia de ambos acentos y etiquetas/leyendas. Tema reutilizable actualizado sin distribuir recursos internos ni datos.

Validación del 04/12 tras guardar/reabrir: 16/16 contrastes DAX y metadatos correctos; 17 archivos semánticos idénticos a v2, consultas y posiciones idénticas en los 61 elementos, siete hashes de entrada iguales al baseline EDA y wordmark sin cambios. La única sustitución de tipo visual es la pestaña activa descrita arriba. Evidencia detallada privada en `qa/color_validation.json` y `qa/validation_results.json` de la variante Fjord.

## Reproducción

Requiere Python estándar, el proyecto PLATHEL v2 guardado y el manual oficial local de marca. También admite otra fuente compatible guardada bajo la carpeta BI privada. No descarga recursos ni instala tipografías. Desde la raíz:

```powershell
python -B tools/bi/build_plathel_dashboard.py --source data/aurelia/bi/Aurelia_dashboard_PLATHEL_v2 --output data/aurelia/bi/Aurelia_dashboard_PLATHEL_v2_fjord --brand-manual <manual-oficial.docx>
python -B tests/test_dashboard_plathel.py
```

El destino debe ser nuevo y estar bajo `data/aurelia/bi`; si existe, el comando rechaza la operación. Para reproducir, elegir otro nombre. Abrir `data/aurelia/bi/Aurelia_dashboard_PLATHEL_v2_fjord/Aurelia.pbip` en Desktop. Los datos requeridos son las seis exportaciones existentes; el generador no las recrea ni las incluye en Git. Una copia nueva no incorpora el caché del modelo: requiere actualización. Un fallo durante la generación de archivos puede dejar un directorio incompleto; no se debe abrir como entrega aceptada ni reutilizar como destino.

La extensión reutiliza los contratos PBIR del generador anterior sin modificarlo. Conserva byte a byte los archivos de definición semántica y omite `.pbi`. El proyecto generado, recursos oficiales extraídos, manifiesto y evidencias de ejecución permanecen privados. El manifiesto registra generación, no aceptación visual.

## Sistema de diseño

Se consultaron el Manual Maestro de Identidad, ADN Estética Marca y la edición aprobada del entregable DE del 02/12/2026. Wordmark oscuro: SVG original `word/media/image5.svg` del manual, copiado sin alterar sus paths; el manual permite wordmark solo. No se incorpora el isotipo pendiente de normalización ni se simula el logotipo con texto.

Paleta Mineral / Mar: Deep Rock `#141616`, Wet Graphite `#404245`, Basalt Grey `#5F5D5C`, Cold Platinum `#B9BABA`, Sea Mist `#D1D3D3`, Foam White `#EEEFEF`. Complementos vigentes autorizados el 04/12: Fjord `#3E5862` y musgo `#657B56`. Wine `#6B3037` reservado para alertas, sin necesidad de usarlo en estos gráficos. Los acentos anteriores `#52664B` y `#4F5948` no se usan en la variante Fjord. Tema reutilizable: `themes/PLATHEL_Mineral_Mar.json`.

Space Grotesk e Inter no se encontraron instaladas. Se utiliza Segoe UI para los visuales nativos; el wordmark vectorial conserva su tipografía original. No se distribuyen fuentes ni recursos internos. Lienzo 1440 × 900, márgenes 48, fondo claro, reglas vectoriales finas, tarjetas sin sombras ni bordes y bloque oscuro reservado al saldo neto.

## Tres páginas y preguntas analíticas

| Página | Contenido y alcance |
|---|---|
| 01 Resumen | Pedidos, pagados y ecuación dinámica capturado − reembolsado = neto; distribución por estado; media y mediana del importe esperado por pedido. No es ingreso contable ni beneficio. |
| 02 Productos | Unidades pedidas/pagadas, importes de artículos pagados y unidades devueltas recibidas. Tres gráficos por producto; no asigna pagos o reembolsos financieros a productos. |
| 03 Postventa | Regiones separadas: eventos físicos y unidades recibidas; eventos financieros, completados y pendientes. Estados locales filtran exclusivamente su región. |

Los nombres de presentación se ofrecen en una leyenda controlada: Pendientes / `SIM-EARRING`, Colgantes / `SIM-PENDANT`, Anillos / `SIM-RING`. Ejes, filtros y claves conservan los códigos originales. La leyenda no es una nueva dimensión ni cambia el modelo. No se afirma haber traducido las categorías nativas del motor.

Los importes son USD simulados y las fechas siguen el pedido original, no el evento financiero. Los gráficos no propagan selección cruzada; los segmentadores de mes/estado de pedido actúan sobre contextos compatibles. El producto solo se ofrece en su página. Tooltips incorporan contexto técnico compatible, sin asignaciones monetarias adicionales.

## Uso y control de calidad

La copia contiene tres páginas y 61 elementos PBIR, incluidos textos, filtros, imagen y botones; no son 61 gráficos ni 61 indicadores. En la variante Fjord, dos botones navegan a las otras páginas y una pestaña informa la página activa; se conserva la acción nativa `ClearAllSlicers` en cada página. En Desktop edición: seleccionar el botón y Ctrl+Enter; en lectura, activarlo normalmente. Restablecer limpia segmentadores de la página, no promete eliminar cualquier filtro del panel o estados de otras páginas.

Se inspeccionaron las tres páginas reales en Desktop 2.160.1151.0. Se corrigieron fondo interno de tarjetas, cifras truncadas, color predeterminado y scrollbars de textos mediante padding explícito. Se revisó el lienzo ajustado a pantalla; esta comprobación no equivale a certificación de todas las resoluciones, Power BI Service o accesibilidad con lector de pantalla. Las etiquetas nativas de ejes pueden abreviarse según escala: códigos completos disponibles en segmentador/leyenda y detalle contextual. La decisión estética final sigue siendo de la propietaria.

Pruebas de interacción ejecutadas: navegación Postventa → Resumen → Productos; seleccionar `RECEIVED` cambia eventos de 5 a 3 y mantiene reembolsos 7 / USD 14 completados / USD 2 pendientes; restablecer devuelve 5 eventos y los tres estados. No se afirma haber probado exhaustivamente cada combinación de filtros ni el tooltip con puntero.

V14: confirmada por la propietaria en su solicitud — producto seleccionado deja saldo neto en blanco y borrar devuelve USD 906. Es evidencia de la propietaria, distinta de las consultas DAX ejecutadas por el agente.

**V16 parcial:** guardado, cierre y reapertura de la copia realizados. La actualización mediante la interfaz se intentó y falló: siete consultas bloqueadas por privacidad; `FactDevolucion`, paso `Final`, informa que combina orígenes con niveles que no se pueden utilizar juntos (`Formula.Firewall`). No se cambió la configuración de privacidad, no se desactivó su comprobación y no se modificó M para ocultar el fallo. Resolver la clasificación de privacidad de los orígenes antes de aprobar la actualización normal de Desktop. El refresco Full por TOM de la primera sesión sí pasó; no sustituye el resultado de la interfaz.

Pruebas públicas actuales: 13 comprobaciones de estructura, geometría sin superposiciones, determinismo, medidas dinámicas, acciones, aislamiento de filtros, paleta, contraste y rechazo de destino existente. No requieren datos ni el manual, y no certifican renderizado. Los 16 contrastes DAX se ejecutan por separado con `tools/bi/validate_runtime.py`; los metadatos deben acreditar nueve tablas, ocho relaciones activas Many→One simples, 21 medidas públicas y nueve auxiliares.

### Resultados ejecutados el 03/12/2026

| Verificación | Resultado observado |
|---|---|
| `python -B tests/test_dashboard_plathel.py` | 9 pruebas, 0 fallos, 0 omisiones; última ejecución: 1,913 s. No es benchmark del dashboard. |
| ADOMD en sesión nueva tras reapertura | `metadata_pass=true`; 16/16 contrastes coincidentes; nueve tablas, ocho relaciones y 30 medidas verificadas. |
| Dos generaciones independientes | 91 archivos con rutas relativas y SHA-256 idénticos entre ambas copias, antes de abrirlas en Desktop. |
| Definición semántica | 17 archivos de la copia coinciden byte a byte con la fuente comercial guardada; comprobado también después del guardado en Desktop. |
| Fuentes | Los siete hashes coinciden con el baseline EDA: seis CSV y SQLite. No se regeneraron datos. |
| Entregable corporativo DE aprobado | SHA-256 conservado: `2005726348c7cb670a8d6548a56386c9dfc5ad50ed9587d462498950289bb834`. |
| Resumen sin filtros | 30 pedidos, 15 pagados; USD 920 capturados − USD 14 reembolsados = USD 906 netos. Exclusivamente sintético. |
| Productos, `SIM-RING` | 74 unidades pedidas, 39 pagadas, USD 640 de artículos pagados, 2 unidades devueltas recibidas; al restablecer: 135 / 64 / USD 920. |
| Guardado y reapertura | Efectuados en Desktop; persisten modelo, datos y presentación. Refresco de UI bloqueado por privacidad: V16 no aprobada integralmente. |

Las evidencias detalladas del motor están en el directorio privado `qa` del PBIP; no se publican rutas de máquina ni snapshots de datos. El validador genérico conserva la etiqueta `manual_pending` para V14/V16: este documento añade la evidencia específica sin modificar ese programa ni convertir V16 en aprobada.

## Referencias técnicas verificables

- [Formato de proyectos Power BI](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report).
- [Temas personalizados](https://learn.microsoft.com/en-us/power-bi/create-reports/report-themes-create-custom).
- [Botones nativos](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-buttons).
- [Autoría PBIR de Microsoft](https://github.com/microsoft/skills-for-fabric/tree/main/skills/powerbi-report-cli/references/authoring): theme con extensión `.json`, selectores de tarjetas y acciones nativas.

## Pendientes de aceptación

Resolver el refresco Desktop sin debilitar privacidad; repetir V16 completo; aprobación visual de la propietaria a escala de uso; revisar tamaños abreviados de ejes y verificar tooltips. No se declara terminado BI ni se modifica el cierre aceptado de DE/EDA.
