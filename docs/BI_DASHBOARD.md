# Aurelia — Dashboard BI v1 (revisión)

**Referencia histórica:** el avance vigente del 03/12/2026 está en [Dashboard PLATHEL v2](BI_DASHBOARD_PLATHEL.md), copia independiente con identidad oficial y revisión real de las tres páginas. V14 fue confirmada por la propietaria; V16 sigue parcial por bloqueo de privacidad en el refresco Desktop. Los pendientes descritos abajo corresponden a las comprobaciones originales de v1.
Fecha: 2026-12-03. Caso de portfolio exclusivamente sintético.

## Alcance y reproducción
El generador `tools/bi/build_dashboard.py` copia un PBIP guardado a un destino nuevo bajo data/aurelia/bi. Conserva byte a byte la definición semántica; no modifica el proyecto fuente, el Warehouse, el EDA ni los CSV. No copia cachés, configuraciones locales ni evidencias privadas. Ejecutar desde la raíz con Python:
```powershell
py -B tools/bi/build_dashboard.py --source data/aurelia/bi/Aurelia_semantic_v1 --output data/aurelia/bi/Aurelia_dashboard_v1_review
```
El destino debe no existir; para repetir, elegir uno nuevo. La primera generación falló al intentar eliminar la página copiada por permisos de Windows; se corrigió omitiendo la carpeta pages al copiar y se generó otro destino. No utilizar el directorio parcial Aurelia_dashboard_v1.

## Diseño
- 01 Resumen ejecutivo: cinco tarjetas, pedidos por estado e importe medio esperado por estado, filtros de mes/estado de pedido.
- 02 Productos: cuatro tarjetas, unidades e importes PAID por producto, filtros de mes/producto. No incluye capturado ni saldo neto por producto.
- 03 Devoluciones y reembolsos: cinco tarjetas, estados físicos y financieros por separado, filtros de mes/estado de pedido.
- QA Control técnico: segmentador de producto y saldo neto para V14; retirar de la entrega comercial después de aceptar.
- Paleta Mineral / Mar oficial; acento musgo #52664B propuesto, no integrante de la paleta maestra. Tipografía Segoe UI para compatibilidad; identificación textual de marca, no recreación del logotipo. Pendiente revisión editorial y aplicación del wordmark oficial si corresponde.
- Visuales nativos y medidas existentes, no cifras estáticas. Los gráficos no propagan selecciones a otros visuales; los segmentadores sí. No hay predicciones ni afirmaciones comerciales reales.
- Referencia técnica: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report y ejemplos de autoría PBIR de Microsoft https://github.com/microsoft/skills-for-fabric/tree/main/skills/powerbi-report-cli/references/authoring .

## Evidencia observada
Guardado del PBIP fuente comprobado en disco (incluida caché), cierre/reapertura con nuevo PID y nueve tablas; validación de 16/16 contrastes. Después de reabrir se ejecutó refresco Full mediante TOM y se repitieron exitosamente los 16 contrastes. No se afirma refresco con el botón de Desktop.
La copia de revisión contiene cuatro páginas y 45 visuales. Validación estática: JSON legible, IDs únicos, geometría dentro del lienzo y sin superposiciones, definición semántica idéntica a la fuente. No equivale a validación exhaustiva de esquemas PBIR.
Se abrió la copia en un proceso Desktop independiente; se detectaron nueve tablas y marcador Aurelia. Refresco Full y ADOMD devolvieron metadata_pass=true y 16/16 contrastes. No se observó el render de las páginas ni se comprobó la interacción visual V14. V16 tiene evidencia de guardado/reapertura/refresco del motor de la fuente, pero el ciclo de botón de actualización Desktop sigue sin observarse.

## Cierre pendiente
1. Revisar las tres páginas en Desktop: títulos, tamaños, datos, filtros y formatos.
2. En QA, comprobar USD 906 sin filtro, blanco al seleccionar SIM-RING y USD 906 al borrar selección.
3. Actualizar desde Inicio en Desktop y guardar la copia; verificar reapertura y revalidar.
4. Retirar QA de la versión comercial y preparar informe ejecutivo/entregable BI. No comenzar ML hasta cerrar alcance analítico.
La copia, los datos, la caché y los recursos editoriales permanecen privados. Solo se versiona el generador y documentación. No se declara dashboard final ni aceptación de interfaz completa.

## Copia comercial candidata ? 2026-12-03

La usuaria confirm? que la tarjeta de saldo neto queda en blanco al seleccionar el producto en QA. El retorno a USD 906 mediante Borrar selecci?n a?n no se confirm? expl?citamente; V14 sigue parcial. Se gener? una copia privada independiente con tres p?ginas y 38 visuales mediante `py -B tools/bi/build_dashboard.py --commercial --output data/aurelia/bi/Aurelia_dashboard_commercial_v1`. Se verific? JSON, geometr?a y definici?n sem?ntica id?ntica. QA se conserva en la copia de revisi?n. Pendiente inspecci?n y aceptaci?n visual de las tres p?ginas y cierre de V14/V16.
