"""Compose the private BI closure report from executed evidence and native captures.

No data processing, model writes or downloads. Requires installed Chrome, Poppler
and the local PLATHEL resources. Outputs remain under ignored ENTREGABLES.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def build(output, chrome, fonts):
    output = output.resolve()
    if ROOT / 'ENTREGABLES' not in output.parents:
        raise ValueError('Use a private output under ENTREGABLES')
    pdf = output / 'PLATHEL_Aurelia_Data_Analytics_BI_v1.pdf'
    if pdf.exists():
        raise FileExistsError('Choose a new edition; never overwrite a deliverable')
    resources = output / 'fuente/recursos'
    evidence = output / 'evidencias'
    results = json.loads((evidence / 'validation_results.json').read_text(encoding='utf-8'))
    observed = json.loads((evidence / 'observed.json').read_text(encoding='utf-8-sig'))
    assert results['metadata_pass'] and len(results['cases']) == 28
    assert all(case['dax_pass'] for case in results['cases'])
    assert len(observed['tables']) == 9 and len(observed['relationships']) == 8
    baseline = results['cases'][0]['observed'][0]
    assert [baseline[k] for k in ['Pedidos', 'Pagos capturados USD', 'Reembolsos completados USD', 'Saldo neto capturado USD']] == [30, 920, 14, 906]
    for name in ['image3.svg', 'image5.svg', 'dashboard-1.png', 'dashboard-2.png', 'dashboard-3.png']:
        if not (resources / name).is_file():
            raise FileNotFoundError(name)
    font_files = [('Space', 'SpaceGrotesk-Regular.ttf', 400), ('Space', 'SpaceGrotesk-Bold.ttf', 700),
                  ('Switzer', 'Switzer-Regular.otf', 400), ('Switzer', 'Switzer-Medium.otf', 500), ('Switzer', 'Switzer-Semibold.otf', 600)]
    faces = ''
    for family, name, weight in font_files:
        p = fonts / name
        if not p.is_file():
            raise FileNotFoundError(name)
        faces += f"@font-face{{font-family:{family};font-weight:{weight};src:url('{p.resolve().as_uri()}')}}"
    css = faces + '''
    @page { size: A4 landscape; margin:0; }
    * {box-sizing:border-box;} html,body {margin:0;padding:0;color:#141616;background:#EEEFEF;}
    body {font-family:Switzer,sans-serif;font-size:11pt;line-height:1.5;}
    .page{width:297mm;height:210mm;position:relative;padding:28mm 17mm 17mm;break-after:page;overflow:hidden;}
    .page:last-child{break-after:auto;} .top{position:absolute;top:10mm;left:17mm;right:17mm;height:9mm;border-bottom:.5pt solid #D1D3D3;display:flex;justify-content:space-between;align-items:flex-start;}
    .logo{width:32mm;height:auto;} .top span{font-size:7pt;color:#5F5D5C;letter-spacing:.5pt;padding-top:1mm;}
    footer{position:absolute;left:17mm;right:17mm;bottom:9mm;border-top:.5pt solid #B9BABA;padding-top:3mm;display:flex;justify-content:space-between;font-size:7pt;color:#5F5D5C;letter-spacing:.3pt;}
    h1,h2,h3,.number{font-family:Space,sans-serif;font-weight:400;letter-spacing:-.5pt;}
    h1{font-size:47pt;line-height:1.04;margin:0;} h2{font-size:30pt;line-height:1.12;margin:2mm 0 6mm;}
    h3{font-size:15pt;line-height:1.2;margin:0 0 3mm;} p{margin:0 0 5mm;color:#404245;}
    .eyebrow{font-size:8pt;letter-spacing:1.1pt;color:#3E5862;font-weight:600;text-transform:uppercase;margin-bottom:3mm;}
    .lead{font-size:12pt;line-height:1.5;max-width:230mm;} .columns{display:grid;grid-template-columns:1fr 1fr;gap:12mm;}
    .three{display:grid;grid-template-columns:repeat(3,1fr);gap:10mm;} .rule{border-top:.6pt solid #B9BABA;padding-top:5mm;margin-top:6mm;}
    .number{font-size:38pt;line-height:1.1;color:#3E5862;} .metric{font-size:8pt;letter-spacing:.4pt;color:#404245;margin-top:2mm;}
    .moss{color:#657B56;} .small{font-size:9pt;line-height:1.5;} .note{font-size:8pt;line-height:1.45;color:#5F5D5C;}
    .source{position:absolute;left:17mm;right:17mm;bottom:20mm;font-size:7.2pt;color:#5F5D5C;}
    table{width:100%;border-collapse:collapse;font-size:9pt;line-height:1.35;} th{text-align:left;font-weight:600;background:#404245;color:#EEEFEF;padding:3mm;}
    td{padding:2.8mm 3mm;border-bottom:.5pt solid #D1D3D3;vertical-align:top;} tr:nth-child(even) td{background:#E3E5E5;}
    .compact{font-size:8pt;} .compact td{padding:2mm 2.5mm;} .compact th{padding:2.5mm;}
    .flow{display:flex;align-items:flex-start;gap:5mm;margin:8mm 0;} .flow>div{flex:1;border-top:2pt solid #3E5862;padding-top:4mm;}
    .flow b{font-family:Space;font-size:19pt;font-weight:400;color:#657B56;} .flow p{font-size:9pt;margin-top:3mm;}
    .cover{background:#141616;color:#EEEFEF;padding-top:17mm;} .cover .logo{width:58mm;}
    .cover .descriptor{font-size:8pt;letter-spacing:1.5pt;color:#B9BABA;margin-top:4mm;}
    .cover .cover-title{position:absolute;left:17mm;top:61mm;max-width:220mm;}
    .cover .cover-title p{font-size:17pt;color:#D1D3D3;margin-top:7mm;}
    .cover .cover-bottom{position:absolute;left:17mm;bottom:29mm;font-size:10pt;color:#D1D3D3;border-top:1.5pt solid #657B56;padding-top:5mm;width:155mm;}
    .cover footer{color:#B9BABA;border-color:#404245;}
    .shot{padding-top:23mm;} .shot h2{font-size:20pt;margin:0;} .shot .eyebrow{margin:0 0 2mm;}
    .shot img.capture{position:absolute;left:22mm;top:43mm;width:253mm;height:157mm;object-fit:contain;object-position:top;}
    .shot footer{background:#EEEFEF;bottom:6mm;} .shot .shot-note{position:absolute;top:36.5mm;left:17mm;font-size:7.5pt;color:#5F5D5C;}
    .status{border-left:3pt solid #3E5862;padding:3mm 0 3mm 5mm;margin:6mm 0;}
    .status p{margin:0;} .closing-title{font-size:35pt;max-width:220mm;}
    code{font-family:Switzer;font-size:8pt;background:#E3E5E5;padding:.5mm 1mm;}
    a{color:#3E5862;text-decoration:none;}
    '''
    pages = []

    def page(body, section='', capture=False, cover=False):
        num = len(pages) + 1
        logo = 'image3.svg' if cover else 'image5.svg'
        top = '' if cover else f'<div class="top"><img class="logo" src="recursos/{logo}"><span>AURELIA JEWELRY / DATA ANALYTICS &amp; BI v1</span></div>'
        pages.append(f'<section class="page {"shot" if capture else ""} {"cover" if cover else ""}">{top}{body}<footer><span>PLATHEL / CASO SINTÉTICO</span><span>05 DIC 2026</span><span>{num:02d} / 12</span></footer></section>')

    def heading(kicker, title):
        return f'<div class="eyebrow">{kicker}</div><h2>{title}</h2>'

    def table(headers, rows, compact=False):
        return '<table class="'+('compact' if compact else '')+'"><thead><tr>'+''.join(f'<th>{x}</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'

    page('''<img class="logo" src="recursos/image3.svg"><div class="descriptor">DATA · AI · AUTOMATION</div>
    <div class="cover-title"><div class="eyebrow" style="color:#B9BABA">PROYECTO 01 / ENTREGA ANALÍTICA</div><h1>Data Analytics<br>&amp; Business Intelligence</h1><p>Aurelia Jewelry</p></div>
    <div class="cover-bottom">Jewelry Commerce Intelligence Platform<br>Demostración sintética original de PLATHEL.<br>Aceptación acotada al snapshot local validado.</div>''', cover=True)

    page(heading('01 / Resumen ejecutivo', 'De datos conciliados<br>a una lectura controlada.')+'''
    <p class="lead">Un análisis exploratorio reproducible y un modelo Power BI conectan pedidos, artículos, pagos y ajustes sin mezclar sus granularidades. El resultado es un dashboard de tres páginas con indicadores definidos y contrastados.</p>
    <div class="three rule"><div><div class="number">09 / 08</div><div class="metric">TABLAS / RELACIONES ACTIVAS</div></div><div><div class="number">21</div><div class="metric">MEDIDAS PÚBLICAS + 9 AUXILIARES</div></div><div><div class="number">28 / 28</div><div class="metric">CONTRASTES DAX COINCIDENTES</div></div></div>
    <div class="columns rule"><div><h3>Objetivo analítico</h3><p class="small">Describir el conjunto, conciliar los importes y explorar productos y postventa con filtros compatibles. Hacer visible qué responde cada indicador y qué no puede atribuirse.</p></div><div><h3>Decisión de aceptación</h3><p class="small">EDA cerrado. Dashboard editorial v3 aprobado estéticamente por la propietaria. BI aceptado para consulta del snapshot local; la actualización normal tras reapertura sigue pendiente por privacidad de Power Query.</p></div></div>
    <div class="source">Base: EDA_ACCEPTANCE, BI_SEMANTIC_MODEL y validación de la sesión reabierta del 05.12.2026. No acredita una implantación productiva.</div>''')

    page(heading('02 / Metodología', 'Separar antes de agregar.')+'''
    <p class="lead">Se utilizan exclusivamente las seis exportaciones analíticas del paquete sintético seed42/orders30 y su referencia SQLite. No se incorporan REES46, Olist ni fuentes de clientes.</p>
    <div class="flow"><div><b>01</b><h3>Referencia</h3><p>Contratos de exportación, claves y hashes. EDA conciliado con las vistas SQLite.</p></div><div><b>02</b><h3>Proyección</h3><p>Power Query tipa y proyecta hechos y dimensiones. Enriquecimiento de devolución por línea validada.</p></div><div><b>03</b><h3>Contexto</h3><p>DAX conserva filtros compatibles y devuelve BLANK cuando la atribución sería inválida.</p></div><div><b>04</b><h3>Contraste</h3><p>Totales, desgloses, vacíos, etiquetas y reapertura verificados en el motor local.</p></div></div>
    <div class="columns rule"><div><h3>Tiempo y unidades</h3><p class="small">Importes de origen en centavos enteros USD; división por 100 en medidas. El calendario filtra por fecha del pedido, no por fecha de captura o de evento de postventa.</p></div><div><h3>Protección contra doble conteo</h3><p class="small">No se cruzan detalles de artículos, pagos y reembolsos. El neto es la diferencia de dos agregados. Los pedidos que contienen productos se cuentan como distintos, no se suman entre categorías.</p></div></div>
    <div class="source">Fuentes de método: AURELIA_EDA, BI_SEMANTIC_MODEL, BI_MEASURES y BI_VALIDATION. No se reejecutó ni modificó Data Engineering o EDA para esta edición.</div>''')

    diagram = '''<svg viewBox="0 0 740 200" style="width:100%;height:62mm" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke="#B9BABA" stroke-width="1.4"><path d="M105 30H240M300 55V90H65V130M300 90H200V130M300 90H335V130M300 90H470V130M300 90H605V130M650 30H710V110H200V130M710 110H470V130"/></g><g fill="#3E5862"><rect x="0" y="6" width="150" height="48"/><rect x="240" y="6" width="120" height="48"/><rect x="575" y="6" width="150" height="48"/></g><g fill="#EEEFEF" font-family="Switzer" font-size="13" text-anchor="middle"><text x="75" y="35">DimFechaPedido</text><text x="300" y="35">DimPedido</text><text x="650" y="35">DimProducto</text></g><g fill="#404245"><rect x="5" y="130" width="120" height="42"/><rect x="140" y="130" width="120" height="42"/><rect x="275" y="130" width="120" height="42"/><rect x="410" y="130" width="120" height="42"/><rect x="545" y="130" width="120" height="42"/></g><g fill="#EEEFEF" font-family="Switzer" font-size="11" text-anchor="middle"><text x="65" y="155">FactPedido</text><text x="200" y="155">FactArticulo</text><text x="335" y="155">FactPago</text><text x="470" y="155">FactDevolucion</text><text x="605" y="155">FactReembolso</text></g><text x="10" y="195" fill="#5F5D5C" font-family="Switzer" font-size="10">Ocho conexiones activas 1:*; propagación simple desde dimensiones. Medidas: contenedor sin relaciones.</text></svg>'''
    page(heading('03 / Modelo semántico', 'Un grano explícito para cada lectura.')+diagram+table(['Tabla / filas', 'Granularidad', 'Clave o papel'],[
        ['DimPedido 30 · FactPedido 30','Una cabecera por pedido','order_id; dimensión compartida y hecho separados'],
        ['FactArticulo 70 · FactPago 35','Línea / componente o intento de pago','(order_id, item_no) / (order_id, payment_no)'],
        ['FactDevolucion 5 · FactReembolso 7','Evento físico / evento financiero','return_id / refund_id; sin relación entre hechos'],
        ['DimProducto 3 · DimFechaPedido 365','Producto / día de 2025','product_code / Date; fecha del pedido'],
        ['Medidas 1','Contenedor técnico','21 medidas públicas y nueve auxiliares ocultas']
    ],True)+'<div class="source">Diagrama propio de arquitectura, no captura de la vista Modelo. Relaciones y cantidades contrastadas mediante TOM/ADOMD. Claves originales conservadas.</div>')

    left=[['Pedidos / pagados','30 / 15','Cabecera; conteo total / estado Pagado'],['Importe pedidos pagados','USD 920','Cabecera; suma esperada en Pagado'],['Media / mediana esperada','62,50 / 52,50','USD por pedido; todos los estados'],['Mínimo / máximo esperado','5 / 185','USD por pedido; todos los estados'],['Unidades / pagadas','135 / 64','Línea; cantidad / pedidos Pagado'],['Importe artículos pagados','USD 920','Línea; admite producto'],['Pedidos con artículos','30','Distintos en líneas; no aditivo por producto']]
    right=[['Pagos capturados','USD 920','Pago; solo capturas contractuales'],['Reembolsos completados','USD 14','Evento financiero completado'],['Saldo neto capturado','USD 906','Capturado menos completado'],['Devoluciones eventos','5','Evento físico, cualquier estado'],['Unidades por evento devolución','5','Suma nominal; incluye no recibidas'],['Unidades recibidas / pendientes','3 / 1','Físico recibido / solicitado pendiente'],['Reembolsos eventos','7','Evento financiero, cualquier estado'],['Comprometidos / pendientes','USD 16 / 2','Completado + pendiente / solo pendiente']]
    page(heading('04 / Indicadores', 'Definiciones que delimitan el uso.')+'<p class="small">Catálogo de 21 medidas públicas. Los pares de medidas se agrupan aquí para lectura; fórmulas exactas, formatos y matriz completa en BI_MEASURES. Valores sin filtros del snapshot aceptado.</p><div class="columns" style="gap:7mm">'+table(['Indicador','Valor','Definición / grano'],left,True)+table(['Indicador','Valor','Definición / grano'],right,True)+'</div><div class="source">USD, sin moneda inferida. Reembolsos financieros y neto no se atribuyen a producto. Neto no significa ingreso contable ni beneficio. BLANK en contexto incompatible no significa cero.</div>')

    for n,title,subtitle in [(1,'Resumen ejecutivo','Pedidos, distribución de importes esperados y conciliación financiera.'),(2,'Product Intelligence','Unidades, importes de líneas pagadas y devoluciones recibidas por producto.'),(3,'Devoluciones y reembolsos','Lecturas físicas y financieras separadas; filtros locales independientes.')]:
        page(f'<div class="eyebrow">0{4+n} / Dashboard aprobado</div><h2>{title}</h2><div class="shot-note">{subtitle} Captura de la exportación nativa de Power BI; sin reconstruir gráficos.</div><img class="capture" src="recursos/dashboard-{n}.png">',capture=True)

    page(heading('08 / Hallazgos analíticos', 'Describir la simulación.<br>No extrapolar un negocio.')+table(['Observación comprobada','Lectura permitida','Límite'],[
        ['30 pedidos: 15 pagados, 10 abiertos, 5 cancelados','Distribución del estado actual del snapshot','No es tasa de conversión ni historia de estados'],
        ['Anillos 74; aros 36; colgantes 25 unidades','Los anillos concentran más unidades en esta muestra','No demuestra demanda, preferencia o rentabilidad real'],
        ['Capturado 920 − completado 14 = neto 906 USD','Conciliación financiera bajo el contrato sintético','No se resta otra vez el comprometido de 16 USD'],
        ['3 eventos físicos recibidos; 1 solicitado; 1 rechazado','Separar recepción efectiva de solicitudes','No asumir que cada devolución implica reembolso'],
        ['Un pedido diario del 1 al 30 de enero de 2025','Regularidad introducida por la simulación','Sin evidencia de tendencia o estacionalidad']
    ],True)+'''<div class="columns rule"><div><h3>Qué podría ofrecer PLATHEL</h3><p class="small">Un catálogo gobernado de indicadores, reconciliación entre fuentes y visuales, y lectura por dominio con trazabilidad. Son capacidades demostradas, no beneficios económicos cuantificados.</p></div><div><h3>Aplicación a un cliente</h3><p class="small">La adaptación requeriría sus contratos, reglas financieras y controles de acceso; además de pruebas de actualización y aceptación con datos autorizados. Esta demostración no sustituye esa implantación.</p></div></div>''')

    page(heading('09 / Calidad y aceptación', 'Evidencia de ejecución.<br>Un pendiente visible.')+table(['Comprobación','Resultado real','Alcance'],[
        ['Modelo y medidas','9 tablas; 8 relaciones activas simples; 30 medidas','TOM/ADOMD en sesión reabierta; particiones Ready'],
        ['V01–V13 y V15','Coinciden con referencia','Totales, producto, estados, fechas, vacíos y no aditividad'],
        ['V14: quitar filtro incompatible','Confirmada por propietaria; repetida en UI','Anillos 74/39/640; al restablecer 135/64/920'],
        ['V16: persistencia','Guardar/cerrar/reabrir comprobados','Totales y medidas conservados'],
        ['V16: actualizar tras reapertura','NO APROBADO: bloqueo de privacidad','FactDevolucion / Final; siete consultas bloqueadas'],
        ['Controles DAX adicionales','12/12 correctos; total 28/28','11 contextos de etiquetas + cobertura sin Unmapped'],
        ['Pruebas editoriales previas','9 + 13 aprobadas el 05.12.2026','Evidencia histórica de v3; no reejecutadas para este PDF']
    ],True)+'''<div class="status"><p class="small"><b>No hay cierre operativo integral de BI.</b> Se acepta la consulta e interacción del snapshot local y su diseño aprobado. V16 sigue parcial: una actualización en la sesión previa completó, pero al reabrir el bloqueo reapareció. No se desactivó privacidad ni se modificaron consultas para ocultarlo.</p></div>''')

    page(heading('10 / Alcance y límites', 'Aceptado para demostrar.<br>No certificado para operar.')+'''
    <div class="columns"><div><h3>Incluido y aceptado</h3><p>EDA descriptivo previamente cerrado. Modelo local importado; medidas y contextos ejecutados; dashboard editorial v3 de tres páginas; etiquetas comerciales; navegación y restablecimiento; persistencia del snapshot.</p><h3 class="rule">Criterio pendiente</h3><p>Resolver el bloqueo de combinación de datos de Power Query sin reducir privacidad, repetir el ciclo guardar/reabrir/actualizar y contrastar otra vez los resultados. Solo entonces puede ampliarse el cierre operativo.</p></div><div><h3>Fuera del alcance</h3><p>Power BI Service, refresco programado, gateway, RLS, usuarios simultáneos, clientes reales, conversión, margen, beneficios, causalidad, predicción y Machine Learning.</p><h3 class="rule">Condiciones de consumo</h3><p>Fuentes personalizadas instaladas en cada equipo. La edición inglesa traduce el contenido comercial, pero conserva cultura numérica del modelo y textos nativos del idioma de Desktop. No se certificó ese entorno final.</p></div></div>
    <div class="source">REES46 permanece independiente; no se verificó el hash de su base SQLite retenida. Data Engineering, EDA y su entregable anterior no se modifican. Derechos reservados de PLATHEL sobre materiales originales.</div>''')

    page(heading('11 / Cierre institucional', 'Una lectura defendible<br>empieza por sus límites.')+'''
    <p class="lead">PLATHEL entrega una demostración analítica con definiciones explícitas, visuales aprobados y resultados contrastados. El documento conserva la diferencia entre una capacidad técnica demostrada y una operación de negocio real.</p>
    <div class="columns rule"><div><h3>Activos de la entrega</h3><p class="small">PDF corporativo; fuente HTML editable; imágenes nativas del dashboard; registro de validaciones y control editorial. Proyectos español e inglés independientes en el área BI local, excluida de Git.</p><h3>Reproducción y consulta</h3><p class="small">Abrir Aurelia_editorial_v3_es/Aurelia.pbip en Desktop. Consultar BI_EDITORIAL_V3 para generación y BI_ACCEPTANCE para el acta. La referencia financiera sigue siendo 920 − 14 = 906 USD sintéticos.</p></div><div><h3>Fuentes de evidencia</h3><p class="small">EDA_ACCEPTANCE y AURELIA_EDA: método y hallazgos.<br>BI_SEMANTIC_MODEL y BI_MEASURES: grano, relaciones y fórmulas.<br>BI_VALIDATION y resultados TOM/ADOMD: contrastes.<br>BI_EDITORIAL_V3: diseño y tipografía.<br>Manual maestro y entrega DE: referencia institucional.</p><h3>Continuidad</h3><p class="small">Primero, resolver y verificar V16. No se inicia Machine Learning ni se presenta esta aceptación acotada como despliegue productivo.</p></div></div>
    <div class="source">Edición 05.12.2026. Aurelia Jewelry es ficticia; todos los resultados son sintéticos. PLATHEL · código y materiales originales con derechos reservados.</div>''')
    assert len(pages) == 12
    document = '<!doctype html><html lang="es"><head><meta charset="utf-8"><title>PLATHEL | Aurelia | Data Analytics &amp; BI v1</title><style>'+css+'</style></head><body>'+''.join(pages)+'</body></html>'
    source = output / 'fuente/entregable.html'
    source.write_text(document, encoding='utf-8')
    profile = output / 'qa/chrome-print-profile'
    command = [str(chrome), '--headless=new', '--disable-gpu', '--disable-extensions', '--no-pdf-header-footer', '--allow-file-access-from-files',
               '--user-data-dir='+str(profile), '--virtual-time-budget=6000', '--print-to-pdf='+str(pdf), source.as_uri()]
    completed = subprocess.run(command, capture_output=True, timeout=120)
    (output / 'qa/print.log').write_bytes(completed.stderr)
    if completed.returncode or not pdf.is_file():
        raise RuntimeError('Native print failed; inspect private qa/print.log')
    print(json.dumps({'pages_planned':12, 'pdf':pdf.relative_to(ROOT).as_posix(), 'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()}, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--chrome', type=Path, required=True)
    parser.add_argument('--fonts', type=Path, default=Path(os.environ.get('LOCALAPPDATA', ''))/'Microsoft/Windows/Fonts')
    args = parser.parse_args()
    build(args.output, args.chrome, args.fonts)
