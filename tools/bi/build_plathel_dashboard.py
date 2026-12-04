"""PLATHEL editorial PBIR v2, en copia privada y sin mutaciones semánticas.

Solo biblioteca estándar. Recursos oficiales se leen del manual, nunca de la red.
No incluye fuentes, logos o datos en archivos versionables.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

from build_dashboard import Page, ROOT, PRIVATE, SCHEMA, lit, color, obj, named, m, c, uid, write

ROCK, GRAPHITE, BASALT = '#141616','#404245','#5F5D5C'
PLATINUM, MIST, FOAM = '#B9BABA','#D1D3D3','#EEEFEF'
FJORD, MOSS, WINE = '#3E5862','#657B56','#6B3037'
# Complementos autorizados por la propietaria el 2026-12-04.
# Musgo: cifras grandes o marcas gráficas; no texto pequeño sobre Foam (4,03:1).
METRIC_COLORS = {
    'Pedidos': FJORD, 'Pedidos pagados': MOSS,
    'Pagos capturados USD': FJORD, 'Reembolsos completados USD': MOSS,
    'Reembolsos pendientes USD': FJORD, 'Importe medio esperado USD': FJORD,
    'Mediana importe esperado USD': MOSS, 'Unidades pedidas': FJORD,
    'Unidades pagadas': MOSS, 'Importe articulos pagados USD': FJORD,
    'Unidades devueltas recibidas': MOSS,
}
FONT='Segoe UI' # fallback portable: no instalación de Space Grotesk/Inter
W,H=1440,900

def frame(title=None,bg=None):
    v={'background':obj(show=lit(bg is not None),**({'color':color(bg),'transparency':lit(0)} if bg else {})),
       'border':obj(show=lit(False)), 'dropShadow':obj(show=lit(False)),
       'padding':obj(left=lit(8),right=lit(8),top=lit(8),bottom=lit(8))}
    if title:v['title']=obj(show=lit(True),text=lit(title),fontFamily=lit(FONT),fontSize=lit(16),fontColor=color(ROCK))
    return v

class EditorialPage(Page):
    def text(self,key,text,x,y,w,h,size=16,fg=GRAPHITE,bg=None):
        self.add(key,'textbox',x,y,w,h,objects={'general':obj(paragraphs=[{'textRuns':[{'value':text,'textStyle':{'fontFamily':FONT,'fontSize':f'{size}px','color':fg}}],'horizontalTextAlignment':'left'}])},vco=frame(bg=bg))
        self.visuals[-1]['visual']['visualContainerObjects']['padding']=obj(left=lit(0),right=lit(0),top=lit(0),bottom=lit(0))

    def button(self,key,label,x,y,w,target=None,clear=False):
        bg=FOAM;fg=GRAPHITE
        objects={
         'text':[{'properties':{'show':lit(True)}},{'selector':{'id':'default'},'properties':{'text':lit(label),'fontFamily':lit(FONT),'fontSize':lit(12),'fontColor':color(fg),'horizontalAlignment':lit('center')}}],
         'icon':[{'properties':{'show':lit(False)}},{'selector':{'id':'default'},'properties':{'shapeType':lit('blank'),'placement':lit('left')}}],
         'fill':[{'properties':{'show':lit(True)}},{'selector':{'id':'default'},'properties':{'fillColor':color(bg)}},{'selector':{'id':'hover'},'properties':{'fillColor':color(MIST)}}],
         'outline':obj(show=lit(False)),
         'shape':[{'properties':{'tileShape':lit('rectangleRounded'),'roundEdge':lit(0)}},{'selector':{'id':'default'},'properties':{'tileShape':lit('rectangleRounded')}}]}
        objects['fill'].append({'selector':{'id':'disabled'},'properties':{'fillColor':color(MIST)}})
        objects['text'].extend([
            {'selector':{'id':'hover'},'properties':{'fontColor':color(GRAPHITE)}},
            {'selector':{'id':'disabled'},'properties':{'fontColor':color(GRAPHITE)}}])
        vco=frame();vco['visualLink']=obj(show=lit(True),type=lit('ClearAllSlicers' if clear else 'PageNavigation'),**({'navigationSection':lit(target)} if target else {}),tooltip=lit('Borrar los filtros de esta página' if clear else 'Ir a '+label))
        self.add(key,'actionButton',x,y,w,44,objects=objects,vco=vco)

    def header(self,num,title,sub,allpages):
        self.add('official-wordmark','image',48,28,160,26,objects={'general':obj(imageUrl={'expr':{'ResourcePackageItem':{'PackageName':'RegisteredResources','PackageType':1,'ItemName':'PLATHEL_wordmark.svg'}}})},vco=frame())
        self.visuals[-1]['visual']['visualContainerObjects']['padding']=obj(left=lit(0),right=lit(0),top=lit(0),bottom=lit(0))
        self.text('project','AURELIA JEWELRY   /   INTELIGENCIA COMERCIAL SINTÉTICA',238,29,550,30,13,FJORD)
        for i,page in enumerate(allpages):
            if page is self:
                # Un botón hacia su propia página se atenúa por Desktop.
                # Pestaña nativa informativa: azul exacto y sin acción redundante.
                self.text('nav-'+page.key,page.name,824+i*192,24,184,44,16,FOAM,FJORD)
                tab=self.visuals[-1]['visual']
                tab['objects']['general'][0]['properties']['paragraphs'][0]['horizontalTextAlignment']='center'
                tab['visualContainerObjects']['padding']=obj(left=lit(0),right=lit(0),top=lit(10),bottom=lit(10))
            else:self.button('nav-'+page.key,page.name,824+i*192,24,184,page.id)
        self.text('title',title,48,102,852,58,35,ROCK)
        self.text('subtitle',sub,48,164,1344,40,16,BASALT)

    def slicer(self,key,table,field,label,x,y,w=216,h=70,mode='Dropdown'):
        self.add(key,'slicer',x,y,w,h,{'Values':[c(table,field,label)]},
            {'data':obj(mode=lit(mode)), 'header':obj(show=lit(True),text=lit(label),fontSize=lit(12),fontColor=color(BASALT)),
             'items':obj(fontSize=lit(13),fontColor=color(GRAPHITE),background=color(FOAM))},frame())

    def common_filters(self,product=False):
        self.slicer('month','DimFechaPedido','AnioMes','Mes del pedido',944,102,216,60)
        self.slicer('product' if product else 'status','DimProducto' if product else 'DimPedido','product_code' if product else 'order_status','Producto · referencia' if product else 'Estado del pedido',1176,102,216,60)

    def card(self,key,measure,label,x,y,w,h=140,hero=False,size=36):
        if measure.endswith('USD') and w<280:size=min(size,26)
        self.add(key,'cardVisual',x,y,w,h,{'Data':[m(measure,label)]},
            {'value':named(fontSize=lit(size),fontColor=color(FOAM if hero else METRIC_COLORS.get(measure,ROCK)),fontFamily=lit(FONT)),
             'label':named(show=lit(True),text=lit(label),fontSize=lit(11 if w<240 else 13),fontColor=color(MIST if hero else BASALT),fontFamily=lit(FONT)),
             'fillCustom':named(show=lit(True),fillColor=color(ROCK if hero else FOAM)),
             'padding':named(paddingUniform=lit(8)),
             'layout':named(paddingUniform=lit(0)),
             'outline':named(show=lit(False))},frame(bg=ROCK if hero else None))

    def chart(self,key,title,table,field,measures,x,y,w,h,tooltip=None):
        series=[m(a,b) for a,b in measures]
        q={'Category':[c(table,field)],'Y':series}
        if tooltip:q['Tooltips']=[m(t) for t in tooltip]
        self.add(key,'clusteredColumnChart' if table=='DimProducto' else 'clusteredBarChart',x,y,w,h,q,
            {'dataPoint':[{'properties':{'defaultColor':color(METRIC_COLORS.get(measures[0][0],GRAPHITE))}}]+[{'properties':{'fill':color(METRIC_COLORS.get(measure,GRAPHITE))},'selector':{'metadata':s['queryRef']}} for (measure,_),s in zip(measures,series)],
             'labels':obj(show=lit(True),fontSize=lit(13),color=color(ROCK)),
             'categoryAxis':obj(fontSize=lit(10 if table=='DimProducto' else 13),fontFamily=lit(FONT),fontColor=color(GRAPHITE),maxSize=lit(45)),
             'valueAxis':obj(start=lit(0),fontSize=lit(12),fontFamily=lit(FONT),fontColor=color(BASALT)),
             'legend':obj(show=lit(len(series)>1),fontSize=lit(12),fontFamily=lit(FONT))},frame(title))

    def footer(self,text):
        self.text('footer',text,48,828,1112,50,14,BASALT)
        self.button('clear','Restablecer filtros',1184,824,208,clear=True)

    def save(self,root):
        super().save(root)
        path=root/self.id/'page.json';page=json.loads(path.read_text(encoding='utf-8'))
        page['objects']['background']=obj(color=color(FOAM),transparency=lit(0),image={'image':{
            'name':lit('PLATHEL_grid.svg'),'url':{'expr':{'ResourcePackageItem':{'PackageName':'RegisteredResources','PackageType':1,'ItemName':'PLATHEL_grid.svg'}}},'scaling':lit('Fit')}})
        # Los estados locales se limitan a su región; no se vacían indicadores ajenos.
        for source in self.visuals:
            group=('physical' if source['name']==uid(self.key+':return-status') else 'financial' if source['name']==uid(self.key+':refund-status') else None)
            if not group:continue
            allowed={'physical':{'return-events','received-units','returns-chart'},'financial':{'refund-events','completed','pending','refund-chart'}}[group]
            targets={uid(self.key+':'+k) for k in allowed}
            for target in self.visuals:
                if target is source:continue
                page['visualInteractions'].append({'source':source['name'],'target':target['name'],'type':'DataFilter' if target['name'] in targets else 'NoFilter'})
        write(path,page)

def pages():
    a,b,d=[EditorialPage(k,n) for k,n in [('executive','01 Resumen'),('products','02 Productos'),('adjustments','03 Postventa')]]
    allpages=[a,b,d]
    a.header('01','Resumen ejecutivo','Pedidos y conciliación financiera · USD · filtros por fecha del pedido',allpages);a.common_filters()
    a.card('orders','Pedidos','Pedidos',48,238,156,144,size=34)
    a.card('paid','Pedidos pagados','Pagados',220,238,164,144,size=34)
    a.card('captured','Pagos capturados USD','Capturado · USD',416,238,250,144,size=30)
    a.text('minus','−',674,273,36,56,32,BASALT)
    a.card('refunded','Reembolsos completados USD','Reembolsado · USD',718,238,268,144,size=30)
    a.text('equals','=',990,273,36,56,32,BASALT)
    a.card('net','Saldo neto capturado USD','SALDO NETO CAPTURADO · USD',1040,238,352,144,hero=True,size=38)
    a.chart('states-chart','¿En qué estado están los pedidos?','DimPedido','order_status',[('Pedidos','Pedidos')],48,430,640,336)
    a.chart('amount-chart','Importe esperado por pedido · USD','DimPedido','order_status',[('Importe medio esperado USD','Media'),('Mediana importe esperado USD','Mediana')],736,430,656,336)
    a.text('state-key','PAID · pagados     OPEN · abiertos     CANCELLED · cancelados',48,777,1344,36,14,BASALT)
    a.footer('DATOS SINTÉTICOS · Neto = capturado − reembolso completado. No representa beneficio ni ingreso contable.')
    b.header('02','Inteligencia de productos','Unidades, importes de líneas pagadas y devoluciones físicas',allpages);b.common_filters(product=True)
    for key,measure,label,x in [('units','Unidades pedidas','Unidades pedidas',48),('paid-units','Unidades pagadas','Unidades en pedidos pagados',508),('line-amount','Importe articulos pagados USD','Importe de artículos pagados · USD',968)]:
        b.card(key,measure,label,x,238,424,144,size=36)
    b.chart('units-chart','Unidades por producto','DimProducto','product_code',[('Unidades pedidas','Pedidas'),('Unidades pagadas','En pedidos pagados')],48,430,424,336,tooltip=['Pedidos con articulos'])
    b.chart('amount-chart','Importe de artículos pagados · USD','DimProducto','product_code',[('Importe articulos pagados USD','Importe · USD')],508,430,424,336)
    b.chart('returns-chart','Unidades devueltas recibidas','DimProducto','product_code',[('Unidades devueltas recibidas','Unidades recibidas')],968,430,424,336,tooltip=['Devoluciones eventos'])
    b.text('product-key','Pendientes · SIM-EARRING      Colgantes · SIM-PENDANT      Anillos · SIM-RING',48,777,1344,36,14,GRAPHITE)
    b.footer('DATOS SINTÉTICOS · Se conservan las referencias originales. Sin pagos, saldo neto o reembolsos financieros por producto.')
    d.header('03','Devoluciones y reembolsos','Seguimiento separado de operaciones físicas y financieras',allpages);d.common_filters()
    d.text('physical-label','01   DEVOLUCIONES FÍSICAS',48,224,616,35,15,GRAPHITE)
    d.text('financial-label','02   REEMBOLSOS FINANCIEROS',712,224,680,35,15,FJORD)
    d.card('return-events','Devoluciones eventos','Eventos de devolución',48,274,284,124,size=32)
    d.card('received-units','Unidades devueltas recibidas','Unidades recibidas',356,274,308,124,size=32)
    d.card('refund-events','Reembolsos eventos','Eventos de reembolso',712,274,210,124,size=32)
    d.card('completed','Reembolsos completados USD','Completados · USD',944,274,210,124,size=32)
    d.card('pending','Reembolsos pendientes USD','Pendientes · USD',1176,274,216,124,size=32)
    d.slicer('return-status','FactDevolucion','return_status','Estado de devolución · solo región física',48,414,616,64)
    d.slicer('refund-status','FactReembolso','refund_status','Estado de reembolso · solo región financiera',712,414,680,64)
    d.chart('returns-chart','Devoluciones por estado · eventos','FactDevolucion','return_status',[('Devoluciones eventos','Eventos')],48,506,616,274,tooltip=['Unidades por evento devolucion','Unidades devueltas recibidas'])
    d.chart('refund-chart','Reembolsos por estado · USD','FactReembolso','refund_status',[('Reembolsos completados USD','Completados'),('Reembolsos pendientes USD','Pendientes')],712,506,680,274)
    d.footer('DATOS SINTÉTICOS · Fecha del pedido original, no fecha del evento. Los filtros locales no afectan a la otra región.')
    return allpages

def build(source,output,manual):
    source,output,manual=source.resolve(),output.resolve(),manual.resolve()
    if PRIVATE not in source.parents or PRIVATE not in output.parents or output.exists():raise ValueError('Elegir copia privada nueva')
    with zipfile.ZipFile(manual) as z:wordmark=z.read('word/media/image5.svg')
    if b'#141616' not in wordmark or b'<path' not in wordmark:raise ValueError('Wordmark oficial oscuro no encontrado')
    output.mkdir(parents=True)
    shutil.copy2(source/'Aurelia.pbip',output/'Aurelia.pbip')
    for name in ['Aurelia.Report','Aurelia.SemanticModel']:
        shutil.copytree(source/name,output/name,ignore=shutil.ignore_patterns('.pbi','pages') if name=='Aurelia.Report' else shutil.ignore_patterns('.pbi'))
    resource=output/'Aurelia.Report/StaticResources/RegisteredResources';resource.mkdir(parents=True,exist_ok=True)
    (resource/'PLATHEL_wordmark.svg').write_bytes(wordmark)
    grid='<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="900" viewBox="0 0 1440 900"><rect width="1440" height="900" fill="#EEEFEF"/><g stroke="#B9BABA" stroke-width="0.7"><path d="M48 80 H1392 M48 211 H1392 M48 407 H1392 M48 815 H1392"/></g></svg>'
    (resource/'PLATHEL_grid.svg').write_text(grid,encoding='utf-8')
    theme=json.loads((ROOT/'themes/PLATHEL_Mineral_Mar.json').read_text(encoding='utf-8'))
    write(resource/'PLATHEL_Mineral_Mar.json',theme)
    report=output/'Aurelia.Report/definition/report.json';r=json.loads(report.read_text(encoding='utf-8'))
    r['resourcePackages']=[{'name':'RegisteredResources','type':'RegisteredResources','items':[{'name':n,'path':n,'type':t} for n,t in [('PLATHEL_wordmark.svg','Image'),('PLATHEL_grid.svg','Image'),('PLATHEL_Mineral_Mar.json','CustomTheme')]]}]
    r['themeCollection']['customTheme']={'name':'PLATHEL_Mineral_Mar.json','reportVersionAtImport':{'visual':'2.9.0','page':'2.1.0','report':'3.4.0'},'type':'RegisteredResources'}
    write(report,r)
    root=output/'Aurelia.Report/definition/pages';root.mkdir();pp=pages()
    for page in pp:page.save(root)
    write(root/'pages.json',{'$schema':SCHEMA+'pagesMetadata/1.0.0/schema.json','pageOrder':[p.id for p in pp],'activePageName':pp[0].id})
    count=0
    for f in (source/'Aurelia.SemanticModel').rglob('*'):
        if f.is_file() and '.pbi' not in f.parts:assert f.read_bytes()==(output/f.relative_to(source)).read_bytes();count+=1
    write(output/'design_manifest.json',{'source_version':source.name,'design':'PLATHEL_v2_Fjord_Moss_20261204','pages':3,'visuals':sum(len(p.visuals) for p in pp),'semantic_files_unchanged':count,'wordmark_sha256':hashlib.sha256(wordmark).hexdigest(),'font':'Segoe UI fallback; official wordmark SVG preserved','status':'GENERATED_REQUIRES_DESKTOP_REVIEW'})
    print('PLATHEL_V2_GENERATED pages=3 visuals='+str(sum(len(p.visuals) for p in pp))+'; model byte-identical; Desktop review pending')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=PRIVATE/'Aurelia_dashboard_PLATHEL_v2')
    p.add_argument('--output',type=Path,default=PRIVATE/'Aurelia_dashboard_PLATHEL_v2_fjord')
    p.add_argument('--brand-manual',type=Path,default=ROOT.parents[1]/'LOGOS/PLATHEL_Manual_Maestro_Identidad.docx')
    a=p.parse_args();build(a.source,a.output,a.brand_manual)
