"""Independent ES/EN editorial copies; presentation labels, never business-key rewrites."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

from build_dashboard import Page, ROOT, PRIVATE, SCHEMA, lit, color, obj, named, m, c, uid, write
from build_plathel_dashboard import ROCK, GRAPHITE, BASALT, PLATINUM, MIST, FOAM, FJORD, MOSS

HEAD, BODY, MEDIUM, SEMIBOLD = 'Space Grotesk', 'Switzer', 'Switzer Medium', 'Switzer Semibold'
LABELS = {
 'es': {
  'product': {'SIM-RING':'Anillos','SIM-EARRING':'Aros','SIM-PENDANT':'Colgantes'},
  'order': {'PAID':'Pagado','OPEN':'Abierto','CANCELLED':'Cancelado'},
  'payment': {'CAPTURED':'Capturado','FAILED':'Fallido'},
  'return': {'RECEIVED':'Recibida','REQUESTED':'Solicitada','REJECTED':'Rechazada'},
  'refund': {'COMPLETED':'Completado','REQUESTED':'Pendiente','FAILED':'Fallido'},
 },
 'en': {
  'product': {'SIM-RING':'Rings','SIM-EARRING':'Earrings','SIM-PENDANT':'Pendants'},
  'order': {'PAID':'Paid','OPEN':'Open','CANCELLED':'Cancelled'},
  'payment': {'CAPTURED':'Captured','FAILED':'Failed'},
  'return': {'RECEIVED':'Received','REQUESTED':'Requested','REJECTED':'Rejected'},
  'refund': {'COMPLETED':'Completed','REQUESTED':'Pending','FAILED':'Failed'},
 },
}
PRESENTATION = {
 'DimProducto':('product_code','product_label','product'),
 'DimPedido':('order_status','order_status_label','order'),
 'FactPago':('payment_status','payment_status_label','payment'),
 'FactDevolucion':('return_status','return_status_label','return'),
 'FactReembolso':('refund_status','refund_status_label','refund'),
}
GUARDS = {'_Filtro Pago':('FactPago','payment_status_label'),
          '_Filtro Devolucion':('FactDevolucion','return_status_label'),
          '_Filtro Reembolso':('FactReembolso','refund_status_label')}

def amend_model(folder, locale):
    """Add five calculated labels and extend only three technical filter guards."""
    for table,(key,label,kind) in PRESENTATION.items():
        p=folder/'tables'/f'{table}.tmdl';text=p.read_text(encoding='utf-8')
        if f'\tcolumn {label}' in text:raise ValueError('Source already has editorial presentation columns')
        pairs=', '.join(json.dumps(v,ensure_ascii=False) for pair in LABELS[locale][kind].items() for v in pair)
        # ERROR() makes SWITCH variant-typed, which calculated columns reject.
        # A textual sentinel is audited as zero occurrences by the DAX suite.
        expression=f'SWITCH({table}[{key}], {pairs}, "Unmapped")'
        block=f'\t/// Controlled {locale} display label; original key retained.\n\tcolumn {label} = {expression}\n\t\tdataType: string\n\t\tsummarizeBy: none\n\n'
        text=text.replace('\tpartition ',block+'\tpartition ',1)
        text=re.sub(r'(\tcolumn '+re.escape(key)+r'\n\t\tdataType: string\n)(?!\t\tisHidden)',r'\1\t\tisHidden\n',text)
        p.write_text(text,encoding='utf-8')
    p=folder/'tables/Medidas.tmdl';text=p.read_text(encoding='utf-8')
    for name,(table,label) in GUARDS.items():
        pattern=r"(\tmeasure '"+re.escape(name)+r"' = )([^\n]+)"
        text,n=re.subn(pattern,lambda x:x[1]+x[2]+f' || ISFILTERED({table}[{label}])',text)
        if n!=1:raise ValueError('Expected technical guard absent: '+name)
    p.write_text(text,encoding='utf-8')

def frame(title=None,bg=None):
    value={'background':obj(show=lit(bg is not None),color=color(bg or FOAM),transparency=lit(0)),
           'border':obj(show=lit(False)), 'dropShadow':obj(show=lit(False)),
           'visualHeader':obj(show=lit(False)),
           'padding':obj(left=lit(8),right=lit(8),top=lit(8),bottom=lit(8))}
    if title:value['title']=obj(show=lit(True),text=lit(title),fontFamily=lit(HEAD),fontSize=lit(16),bold=lit(True),fontColor=color(ROCK))
    return value

class Editorial(Page):
    def text(self,key,text,x,y,w,h,size=14,fg=GRAPHITE,bg=None,heading=False):
        self.add(key,'textbox',x,y,w,h,objects={'general':obj(paragraphs=[{'textRuns':[{'value':text,'textStyle':{'fontFamily':HEAD if heading else BODY,'fontSize':f'{size}px','fontWeight':'600' if heading else '400','color':fg}}],'horizontalTextAlignment':'left'}])},vco=frame(bg=bg))
        self.visuals[-1]['visual']['visualContainerObjects']['padding']=obj(left=lit(0),right=lit(0),top=lit(0),bottom=lit(0))

    def button(self,key,text,x,y,w,target=None,reset=False):
        bg,fg=(FJORD,FOAM) if reset else (FOAM,GRAPHITE)
        objects={
          'text':[{'properties':{'show':lit(True)}},{'selector':{'id':'default'},'properties':{'text':lit(text),'fontFamily':lit(SEMIBOLD),'fontSize':lit(12),'fontColor':color(fg),'horizontalAlignment':lit('center')}},
                  {'selector':{'id':'hover'},'properties':{'fontColor':color(FOAM if reset else GRAPHITE)}},
                  {'selector':{'id':'disabled'},'properties':{'fontColor':color(GRAPHITE)}}],
          'icon':[{'properties':{'show':lit(False)}},{'selector':{'id':'default'},'properties':{'shapeType':lit('blank'),'placement':lit('left')}}],
          'fill':[{'properties':{'show':lit(True)}},{'selector':{'id':'default'},'properties':{'fillColor':color(bg),'transparency':lit(0)}},
                  {'selector':{'id':'hover'},'properties':{'fillColor':color(ROCK if reset else MIST),'transparency':lit(0)}},
                  {'selector':{'id':'disabled'},'properties':{'fillColor':color(MIST),'transparency':lit(0)}}],
          'outline':[{'properties':{'show':lit(reset)}},{'selector':{'id':'default'},'properties':{'lineColor':color(FJORD),'weight':lit(1)}}],
          'shape':[{'properties':{'tileShape':lit('rectangleRounded'),'roundEdge':lit(0)}},{'selector':{'id':'default'},'properties':{'tileShape':lit('rectangleRounded')}}]}
        vco=frame();vco['visualLink']=obj(show=lit(True),type=lit('ClearAllSlicers' if reset else 'PageNavigation'),**({'navigationSection':lit(target)} if target else {}),tooltip=lit(text))
        self.add(key,'actionButton',x,y,w,48,objects=objects,vco=vco)

    def header(self,allpages,subtitle,locale):
        self.add('brand','image',48,24,164,30,objects={'general':obj(imageUrl={'expr':{'ResourcePackageItem':{'PackageName':'RegisteredResources','PackageType':1,'ItemName':'PLATHEL_wordmark.svg'}}})},vco=frame())
        self.visuals[-1]['visual']['visualContainerObjects']['padding']=obj(left=lit(0),right=lit(0),top=lit(0),bottom=lit(0))
        self.text('institution','AURELIA JEWELRY / '+('DEMOSTRACIÓN SINTÉTICA' if locale=='es' else 'SYNTHETIC DEMONSTRATION'),240,30,408,30,12,FJORD)
        for i,page in enumerate(allpages):
            nav_label='Postventa' if locale=='es' and page.key=='adjustments' else page.name
            if page is self:
                self.text('nav-'+page.key,nav_label,672+i*244,24,232,48,14,FOAM,FJORD)
                v=self.visuals[-1]['visual'];v['objects']['general'][0]['properties']['paragraphs'][0]['horizontalTextAlignment']='center'
                for run in v['objects']['general'][0]['properties']['paragraphs'][0]['textRuns']:run['textStyle']['fontFamily']=SEMIBOLD
                v['visualContainerObjects']['padding']=obj(left=lit(0),right=lit(0),top=lit(12),bottom=lit(12))
            else:self.button('nav-'+page.key,nav_label,672+i*244,24,232,page.id)
        self.text('title',self.name,48,110,1250,52,34,ROCK,heading=True)
        self.text('subtitle',subtitle,48,166,1344,30,15,BASALT)

    def slicer(self,key,table,field,label,x,y,w,h=96):
        self.add(key,'slicer',x,y,w,h,{'Values':[c(table,field,label)]},
          {'data':obj(mode=lit('Dropdown')),'header':obj(show=lit(True),text=lit(label),fontFamily=lit(MEDIUM),fontSize=lit(12),fontColor=color(GRAPHITE)),
           'items':obj(fontFamily=lit(BODY),fontSize=lit(14),fontColor=color(ROCK),background=color(FOAM))},frame())

    def filters(self,locale,product=False):
        es=locale=='es'
        self.slicer('month','DimFechaPedido','AnioMes','Mes del pedido' if es else 'Order month',48,204,300)
        self.slicer('main','DimProducto' if product else 'DimPedido','product_label' if product else 'order_status_label',
                    ('Producto' if es else 'Product') if product else ('Estado del pedido' if es else 'Order status'),372,204,424)
        self.button('clear','Restablecer filtros' if es else 'Reset filters',1096,228,296,reset=True)

    def card(self,key,measure,label,x,y,w,h=128,hero=False,fg=ROCK,size=32):
        if measure.endswith('USD') and w<300:size=min(size,26)
        self.add(key,'cardVisual',x,y,w,h,{'Data':[m(measure,label)]},
          {'value':named(fontFamily=lit(HEAD),fontSize=lit(size),fontColor=color(FOAM if hero else fg),displayUnits=lit(0)),
           'label':named(show=lit(True),text=lit(label),fontFamily=lit(MEDIUM),fontSize=lit(12),fontColor=color(MIST if hero else GRAPHITE)),
           'fillCustom':named(show=lit(True),fillColor=color(ROCK if hero else FOAM)),
           'padding':named(paddingUniform=lit(8)),'layout':named(paddingUniform=lit(0)),'outline':named(show=lit(False))},frame(bg=ROCK if hero else None))

    def chart(self,key,title,table,field,measures,x,y,w,h,colors,category_colors=None,labels=True):
        series=[m(a,b) for a,b in measures]
        points=[{'properties':{'defaultColor':color(colors[0])}}]
        points += [{'properties':{'fill':color(fg)},'selector':{'metadata':p['queryRef']}} for p,fg in zip(series,colors)]
        for category,fg in (category_colors or {}).items():
            identity={'Comparison':{'ComparisonKind':0,'Left':c(table,field)['field'],'Right':{'Literal':{'Value':"'"+category.replace("'","''")+"'"}}}}
            points.append({'properties':{'fill':color(fg)},'selector':{'data':[{'scopeId':identity}]}})
        self.add(key,'clusteredBarChart',x,y,w,h,{'Category':[c(table,field,title)],'Y':series},
          {'dataPoint':points,'labels':obj(show=lit(labels),fontFamily=lit(BODY),fontSize=lit(12),color=color(ROCK)),
           'categoryAxis':obj(fontFamily=lit(BODY),fontSize=lit(12),fontColor=color(GRAPHITE),showTitle=lit(False),maxSize=lit(45)),
           'valueAxis':obj(fontFamily=lit(BODY),fontSize=lit(11),fontColor=color(BASALT),showTitle=lit(False),start=lit(0)),
           'legend':obj(show=lit(len(series)>1),fontFamily=lit(BODY),fontSize=lit(11),labelColor=color(GRAPHITE))},frame(title))
        self.visuals[-1]['visual']['query']['sortDefinition']={'sort':[{'field':series[0]['field'],'direction':'Descending'}],'isDefaultSort':False}

    def footer(self,text):self.text('footer',text,48,854,1344,36,12,BASALT)

    def save(self,root):
        super().save(root)
        path=root/self.id/'page.json';data=json.loads(path.read_text(encoding='utf-8'))
        # Local status filters must not contaminate the other grain.
        for key,allowed in [('physical-filter',{'physical-events','received','physical-chart'}),('financial-filter',{'financial-events','completed','pending','financial-chart'})]:
            source=uid(self.key+':'+key)
            if not any(v['name']==source for v in self.visuals):continue
            targets={uid(self.key+':'+k) for k in allowed}
            for target in self.visuals:
                if target['name']!=source:data['visualInteractions'].append({'source':source,'target':target['name'],'type':'DataFilter' if target['name'] in targets else 'NoFilter'})
        write(path,data)

def pages(locale):
    es=locale=='es';labels=LABELS[locale]
    names=['Resumen ejecutivo','Product Intelligence','Devoluciones y reembolsos'] if es else ['Executive Overview','Product Intelligence','Returns & Refunds']
    a,b,d=[Editorial(k,n) for k,n in zip(('executive','products','adjustments'),names)];allpages=[a,b,d]
    a.header(allpages,'Pedidos y conciliación financiera · USD · fecha del pedido' if es else 'Orders and payment reconciliation · USD · order date',locale);a.filters(locale)
    for key,measure,label,x,w,fg in [('orders','Pedidos','Pedidos' if es else 'Orders',48,156,FJORD),('paid','Pedidos pagados','Pagados' if es else 'Paid',220,164,MOSS),('captured','Pagos capturados USD','Capturado' if es else 'Captured',416,250,FJORD),('refunded','Reembolsos completados USD','Reembolsado' if es else 'Refunded',718,268,MOSS)]:
        a.card(key,measure,label,x,330,w,fg=fg)
    a.text('minus','−',674,364,36,50,30,BASALT,heading=True);a.text('equals','=',990,364,36,50,30,BASALT,heading=True)
    a.card('net','Saldo neto capturado USD','Saldo neto capturado' if es else 'Net captured balance',1040,330,352,hero=True,size=36)
    order_colors={labels['order']['PAID']:MOSS,labels['order']['OPEN']:FJORD,labels['order']['CANCELLED']:PLATINUM}
    a.chart('orders-chart','Pedidos por estado' if es else 'Orders by status','DimPedido','order_status_label',[('Pedidos','Pedidos' if es else 'Orders')],48,502,640,312,[FJORD],order_colors)
    a.chart('amount-chart','Importe esperado por pedido · USD' if es else 'Expected amount per order · USD','DimPedido','order_status_label',[('Importe medio esperado USD','Media' if es else 'Mean'),('Mediana importe esperado USD','Mediana' if es else 'Median')],736,502,656,312,[FJORD,GRAPHITE])
    a.footer('DATOS SINTÉTICOS · Neto = capturado − reembolso completado. No es ingreso contable ni beneficio.' if es else 'SYNTHETIC DATA · Net = captured − completed refunds. Not accounting revenue or profit.')
    b.header(allpages,'Unidades, importes de artículos pagados y devoluciones físicas' if es else 'Units, paid-order item amounts and physical returns',locale);b.filters(locale,True)
    for key,measure,label,x,fg in [('units','Unidades pedidas','Unidades pedidas' if es else 'Ordered units',48,FJORD),('paid-units','Unidades pagadas','Unidades en pedidos pagados' if es else 'Units in paid orders',508,MOSS),('amount','Importe articulos pagados USD','Artículos de pedidos pagados' if es else 'Paid-order item amount',968,FJORD)]:b.card(key,measure,label,x,330,424,fg=fg)
    b.chart('units-chart','Unidades por producto' if es else 'Units by product','DimProducto','product_label',[('Unidades pedidas','Pedidas' if es else 'Ordered'),('Unidades pagadas','Pagadas' if es else 'Paid-order units')],48,502,424,312,[FJORD,MOSS])
    b.chart('amount-chart','Artículos pagados · USD' if es else 'Paid-order items · USD','DimProducto','product_label',[('Importe articulos pagados USD','Importe' if es else 'Amount')],508,502,424,312,[FJORD])
    b.chart('return-chart','Unidades devueltas recibidas' if es else 'Received returned units','DimProducto','product_label',[('Unidades devueltas recibidas','Recibidas' if es else 'Received')],968,502,424,312,[MOSS],labels=False)
    b.footer('DATOS SINTÉTICOS · Importes de líneas; sin atribuir pagos, reembolsos financieros o rentabilidad a productos.' if es else 'SYNTHETIC DATA · Item amounts only; no payment, refund or profitability allocation to products.')
    d.header(allpages,'Devoluciones físicas y reembolsos financieros: granularidades separadas' if es else 'Physical returns and financial refunds: separate grains',locale);d.filters(locale)
    d.text('physical-title','Devoluciones físicas' if es else 'Physical returns',48,322,616,32,19,GRAPHITE,heading=True)
    d.text('financial-title','Reembolsos financieros' if es else 'Financial refunds',736,322,656,32,19,FJORD,heading=True)
    d.card('physical-events','Devoluciones eventos','Eventos' if es else 'Events',48,364,284,100,size=28)
    d.card('received','Unidades devueltas recibidas','Unidades recibidas' if es else 'Received units',356,364,308,100,fg=MOSS,size=28)
    for key,measure,label,x,w,fg in [('financial-events','Reembolsos eventos','Eventos' if es else 'Events',736,180,ROCK),('completed','Reembolsos completados USD','Completados' if es else 'Completed',940,216,MOSS),('pending','Reembolsos pendientes USD','Pendientes' if es else 'Pending',1180,212,FJORD)]:d.card(key,measure,label,x,364,w,100,fg=fg,size=26)
    d.slicer('physical-filter','FactDevolucion','return_status_label','Estado de devolución' if es else 'Return status',48,484,616)
    d.slicer('financial-filter','FactReembolso','refund_status_label','Estado de reembolso' if es else 'Refund status',736,484,656)
    d.chart('physical-chart','Devoluciones por estado' if es else 'Returns by status','FactDevolucion','return_status_label',[('Devoluciones eventos','Eventos' if es else 'Events')],48,624,616,190,[GRAPHITE],{labels['return']['RECEIVED']:MOSS,labels['return']['REQUESTED']:FJORD,labels['return']['REJECTED']:PLATINUM})
    d.chart('financial-chart','Reembolsos por estado · USD' if es else 'Refunds by status · USD','FactReembolso','refund_status_label',[('Reembolsos comprometidos USD','Importe' if es else 'Amount')],736,624,656,190,[MOSS],{labels['refund']['COMPLETED']:MOSS,labels['refund']['REQUESTED']:FJORD,labels['refund']['FAILED']:PLATINUM},labels=False)
    d.footer('DATOS SINTÉTICOS · Fecha del pedido original. Una devolución física no equivale a un reembolso financiero.' if es else 'SYNTHETIC DATA · Original order date. A physical return does not necessarily imply a financial refund.')
    return allpages

def build(source,output,locale):
    source,output=source.resolve(),output.resolve()
    if locale not in LABELS or PRIVATE not in source.parents or PRIVATE not in output.parents or output.exists():raise ValueError('Choose an independent, new private destination and es/en locale')
    if not (source/'Aurelia.Report/definition/version.json').is_file():raise ValueError('Saved compatible PBIP required')
    output.mkdir(parents=True);shutil.copy2(source/'Aurelia.pbip',output/'Aurelia.pbip')
    for name in ['Aurelia.Report','Aurelia.SemanticModel']:
        shutil.copytree(source/name,output/name,ignore=shutil.ignore_patterns('.pbi','pages') if name=='Aurelia.Report' else shutil.ignore_patterns('.pbi'))
    model=output/'Aurelia.SemanticModel/definition';amend_model(model,locale)
    theme=json.loads((ROOT/'themes/PLATHEL_Mineral_Mar.json').read_text(encoding='utf-8'))
    write(output/'Aurelia.Report/StaticResources/RegisteredResources/PLATHEL_Mineral_Mar.json',theme)
    root=output/'Aurelia.Report/definition/pages';root.mkdir();pp=pages(locale)
    for p in pp:p.save(root)
    write(root/'pages.json',{'$schema':SCHEMA+'pagesMetadata/1.0.0/schema.json','pageOrder':[p.id for p in pp],'activePageName':pp[0].id})
    write(output/'editorial_manifest.json',{'locale':locale,'source':source.name,'pages':3,'visuals':sum(len(p.visuals) for p in pp),'presentation_columns':5,'technical_guards_extended':list(GUARDS),'financial_measure_calculations':'UNCHANGED','fonts_configured':[HEAD,BODY,MEDIUM,SEMIBOLD],'rendering_status':'REQUIRES_REAL_DESKTOP_REVIEW','source_semantic_sha256':{str(p.relative_to(source/'Aurelia.SemanticModel')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'Aurelia.SemanticModel').rglob('*') if p.is_file() and '.pbi' not in p.parts}})
    print(f'EDITORIAL_GENERATED locale={locale} pages=3 visuals={sum(len(p.visuals) for p in pp)}')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--locale',choices=['es','en'],default='es');p.add_argument('--source',type=Path,default=PRIVATE/'Aurelia_dashboard_PLATHEL_v2_fjord');p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();build(a.source,a.output,a.locale)
