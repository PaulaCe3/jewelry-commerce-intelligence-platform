# Entregable corporativo — Data Analytics & BI v1

Edición: 2026-12-05. Aurelia Jewelry, demostración sintética original de PLATHEL. [Aceptación y límites](BI_ACCEPTANCE.md).

## Archivos locales

Directorio final, excluido de Git:

`ENTREGABLES/PLATHEL_Aurelia_Analytics_BI_v1/edicion_2026-12-05_final/`

- `PLATHEL_Aurelia_Data_Analytics_BI_v1.pdf`: 12 páginas A4 horizontal, composición propia; capturas nativas de las tres páginas del dashboard.
- `fuente/entregable.html`: fuente editorial editable; no es una conversión de Markdown. Mantiene la retícula, textos, tablas y diagrama vectorial. Las imágenes dependen de recursos relativos y las fuentes de la instalación local.
- `fuente/recursos/`: copias oficiales sin modificar del wordmark y capturas renderizadas desde el PDF nativo, sin recrear gráficos.
- `evidencias/`: PDF nativo y resultados ejecutados de metadatos/DAX.
- `qa/`: páginas renderizadas, verificación y control de calidad. La primera composición de trabajo queda separada de la edición final; no se sobrescribió ningún entregable DE ni BI previo.

El informe no declara cierre operativo integral: V16 continúa parcial. Se documentan la aprobación estética de la propietaria, V14 y el alcance aceptado del snapshot.

## Sistema editorial

Continuidad con el informe DE aprobado: portada Deep Rock, wordmark oficial íntegro, espacio negativo, retícula y líneas discretas. El formato horizontal permite mostrar las páginas del dashboard con mayor legibilidad. Se usa Space Grotesk en títulos e indicadores y Switzer en texto/etiquetas; sin Inter. Mineral / Mar es la base, con Fjord Blue y musgo según las instrucciones vigentes de la propietaria, que actualizan la tipografía del manual histórico.

No se descargaron fuentes, instalaron dependencias ni alteraron originales de marca. No se distribuyen archivos tipográficos. El PDF contiene los recursos necesarios de representación de texto: subconjuntos de Space Grotesk y glifos vectoriales Type3 de Switzer generados por Chrome; no confundirlos con fuentes OTF editables adjuntas.

## Generación reproducible

El script editorial no importa el pipeline ni consulta datos de negocio. Exige evidencia ejecutada de 28 casos correctos, metadatos 9/8 y los recursos nativos previamente disponibles. Rechaza salidas fuera de ENTREGABLES y un PDF existente. No crea capturas falsas ni descarga recursos.

```powershell
python -B tools/bi/build_closure_report.py --output ENTREGABLES/PLATHEL_Aurelia_Analytics_BI_v1/otra-edicion --chrome "<ruta-al-Chrome-instalado>" --fonts "<directorio-de-fuentes-locales>"
```

Antes de ejecutarlo, preparar en esa edición nueva `fuente/recursos/image3.svg`, `image5.svg`, `dashboard-1.png` a `dashboard-3.png`, además de `evidencias/validation_results.json` y `observed.json` procedentes de la validación. La fuente editable puede ajustarse directamente; el script ofrece la composición base. No ejecutar Python con `-O`, porque desactiva los controles de evidencia mediante assert.

Requisitos de producción ya disponibles: Python, Chrome, fuentes locales y pypdf/Poppler para QA. No son nuevas dependencias de ejecución de DE o EDA. El PDF incluye fecha de creación del motor: no se promete identidad binaria entre impresiones; las cifras y fuentes de evidencia se controlan por separado.

## Evidencias utilizadas

[EDA_ACCEPTANCE](EDA_ACCEPTANCE.md), [AURELIA_EDA](AURELIA_EDA.md), [BI_SEMANTIC_MODEL](BI_SEMANTIC_MODEL.md), [BI_MEASURES](BI_MEASURES.md), [BI_VALIDATION](BI_VALIDATION.md), [BI_EDITORIAL_V3](BI_EDITORIAL_V3.md) y [registro ejecutado](BI_CLOSURE_VALIDATION.md). Referencia editorial: entregable DE aprobado y manual maestro local de PLATHEL; aprobación estética expresa de la propietaria en esta sesión.

El PDF y su fuente privada no se publican automáticamente en GitHub. Se versionan el generador, el acta, los registros agregados y esta guía; datos, bases, capturas, recursos de marca, cachés y tipografías permanecen excluidos.

## Control de calidad ejecutado

Se abrieron y renderizaron las 12 páginas finales con PdfReader/pdfinfo y Poppler; se inspeccionaron visualmente una por una, además de las tres capturas nativas. No se observaron recortes o superposiciones en la edición final. Se corrigió la proximidad inicial entre título y nota de captura en una edición nueva, sin sobrescribir las anteriores. Se verificaron paginación, contraste y tipografías efectivas; el PDF final usa SpaceGrotesk-Regular, Switzer-Regular y Switzer-Semibold, autocontenidas, sin Inter ni Arial/Times de sustitución.

Los 28 hashes de control de código/pruebas y PDF DE coinciden; los siete hashes de entradas Aurelia siguen iguales al baseline. SHA-256 del PDF final: `fefe9e6cfd5c83aeaa697b64de6ad78fc4a7c5b08075fbdc0faba367af0cbeff`. Detalle privado en qa/verificacion.json. No se certifica accesibilidad integral ni el entorno consumidor de Power BI Service.

También se ejecutaron dos controles negativos del generador: salida fuera de ENTREGABLES rechazada con ValueError y PDF existente rechazado con FileExistsError, antes de escribir. La generación real y el renderizado de las 12 páginas son comprobaciones ejecutadas, no una nueva suite histórica de DE/EDA.
