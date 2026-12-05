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

## Edición Word editable — 2026-12-05

Nueva entrega privada, sin sobrescribir la edición HTML/PDF anterior:

`ENTREGABLES/PLATHEL_Aurelia_Analytics_BI_v1/edicion_word_2026-12-05_entrega/`

- `PLATHEL_Aurelia_Data_Analytics_BI_v1_Word.docx`: documento nativo, con párrafos, encabezados, campos de paginación y tablas editables. Las tres capturas y el diagrama son figuras; no se presentan como gráficos Power BI editables dentro de Word.
- `PLATHEL_Aurelia_Data_Analytics_BI_v1_Word.pdf`: exportación real del mismo DOCX mediante Microsoft Word 16.0; 12 páginas, inspeccionadas una por una después del renderizado Poppler.
- `fuente/recursos/`: figuras y wordmarks oficiales. Los SVG originales del wordmark se incorporan íntegros al DOCX, con PNG de compatibilidad. El diagrama conserva su fuente SVG junto al documento.
- `evidencias/`: copia de los resultados de cierre previamente ejecutados. `qa/`: páginas finales, hashes y control editorial. Las composiciones de trabajo son antecedentes internos, no entregables finales.

El contenido cubre resumen, objetivos, método, modelo, 21 indicadores agrupados, tres páginas del dashboard, hallazgos, utilidad para un cliente, calidad, límites y cierre. Se conserva **ACEPTADO CON CONDICIONES para el snapshot**, no cierre operativo integral. V14 y los 16 contrastes históricos se sustentan en el registro ya ejecutado; no se reejecutaron para producir Word. DE, EDA y dashboard no se modificaron.

### Reproducir el DOCX

Con las bibliotecas ya disponibles de producción editorial (python-docx, lxml, ReportLab, Pillow y Poppler), sin añadir dependencias al pipeline:

```powershell
python -B tools/bi/build_word_report.py --source ENTREGABLES/PLATHEL_Aurelia_Analytics_BI_v1/edicion_2026-12-05_final --output ENTREGABLES/PLATHEL_Aurelia_Analytics_BI_v1/nueva-edicion-word --poppler "<ruta-a-pdftoppm>"
```

Preparar `qa/` en el destino nuevo y disponer de los recursos privados de la edición fuente. El generador valida 28 casos correctos y 12 páginas de contenido revisado, no consulta datasets ni abre Power BI. Rechaza una ubicación fuera de ENTREGABLES y un DOCX existente. No promete identidad binaria de documentos o exportaciones. Para obtener el PDF, abrir el DOCX en Word con las fuentes oficiales disponibles y usar Exportar > PDF; comprobar paginación y renderizar todas las páginas. La entrega se comprobó mediante la API de documentos de Word, en modo solo lectura, sin modificar opciones globales.

### Fuentes: configuración frente a renderizado

Los estilos y runs usan Space Grotesk, Switzer y Switzer Semibold; no Inter. El archivo local de Space Grotesk declara su familia tipográfica pública en name ID 16, pero un nombre heredado distinto en name ID 1. Se verificó su PostScript name SpaceGrotesk-Regular. El parámetro opcional `--space-alias` incorpora ese nombre heredado como alternativa en la tabla de fuentes de Word, conservando el nombre público Space Grotesk. Solo debe utilizarse después de comprobar que corresponde al mismo archivo oficial; nunca para introducir otra tipografía. No se editó el archivo de fuente.

El PDF nativo de Word representa Switzer mediante imágenes de glifos y texto auxiliar para búsqueda con opacidad cero. Se comprobó esa opacidad en una prueba de fuente y se revisó visualmente el resultado: no debe confundirse el recurso auxiliar Calibri del PDF con la tipografía visible. Space Grotesk se exporta como subconjunto de la familia heredada verificada. **No se afirma que Switzer esté incrustada vectorialmente en este PDF.** El DOCX conserva texto editable y requiere fuentes instaladas en cada equipo consumidor. No se incrustan ni distribuyen los archivos TTF/OTF en el DOCX o en Git.

El primer borrador presentó saltos adicionales en las figuras; se corrigieron dimensiones, márgenes y pies, con una nueva edición de entrega. El PDF anterior generado desde HTML se conserva con sus características vectoriales originales. No se certifica renderizado idéntico en otros editores, versiones de Word o equipos sin fuentes.

### Controles de la edición Word ejecutados

DOCX reabierto en Word y exportado a PDF de 12 páginas; las 12 se inspeccionaron visualmente. Paquete Word verificado: texto y tablas nativos, paginación por campos, dos SVG de wordmark idénticos a los originales y tres imágenes de dashboard idénticas a las capturas fuente. Sin archivos de fuentes adjuntos ni relaciones externas. Se verificó ausencia de Inter en el contenido del documento.

La inspección de los operadores PDF identificó 299 fragmentos auxiliares de búsqueda con opacidad cero y **cero fragmentos visibles** de Calibri/Cambria. No se presenta el mero listado de fuentes del PDF como prueba de sustitución visual. Los 29 hashes de control (código/pruebas y los PDF DE/BI previos) permanecen iguales. Dos pruebas negativas del generador ejecutadas: destino externo rechazado y DOCX existente rechazado antes de escribir. No son nuevas pruebas de DE, EDA o Power BI.

SHA-256 DOCX: `2fe9be262577865b3540203e176a82b2bc431b847457d509f586cf15e8553f32`. SHA-256 PDF Word: `ae1c5de45274856a1f399687d4d8c3ee9f6bcaeae541c71dd00e455546e0e27d`. Registro completo privado: `qa/verificacion_word.json` de la edición de entrega.
