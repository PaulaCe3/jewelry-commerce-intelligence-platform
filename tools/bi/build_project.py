"""Genera un proyecto BI privado desde contratos existentes; no genera datos.

Biblioteca estándar. Completar con serialize_project.ps1 usando TOM instalado.
"""
import argparse
import ast
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]

def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def generate(output,exports):
    output=Path(output).resolve();exports=Path(exports).resolve()
    if ROOT/'data/aurelia/bi' not in output.parents or output.exists():
        raise ValueError('Destino nuevo exclusivamente bajo data/aurelia/bi')
    node=next(n for n in ast.parse((ROOT/'src/aurelia/analytics.py').read_text(encoding='utf-8')).body
              if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='VIEWS' for x in n.targets))
    views=ast.literal_eval(node.value)
    for name in views:
        if not (exports/(name+'.csv')).is_file():raise FileNotFoundError(name)
    output.mkdir(parents=True)
    sm=output/'Aurelia.SemanticModel';report=output/'Aurelia.Report'
    expressions=[{'name':'pExportFolder','kind':'m','expression':json.dumps(exports.as_posix())+' meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'},
     {'name':'fnRead','kind':'m','expression':'''(name as text, expected as list, integers as list, stamps as list) as table =>
let
    Raw = Csv.Document(File.Contents(pExportFolder & "/" & name & ".csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),
    Shape = if Table.ColumnNames(Headers) = expected then Headers else error "Columnas incompatibles",
    Synthetic = if Table.RowCount(Table.SelectRows(Shape, each [synthetic] <> "1" or [currency] <> "USD")) = 0 then Shape else error "Solo sintetico USD",
    Ints = Table.TransformColumns(Synthetic, List.Transform(integers, (col) => {col, each let n=Number.FromText(_, "en-US") in if Number.RoundDown(n)=n and n>=0 then Int64.From(n) else error "Entero invalido", Int64.Type})),
    UTC = Table.TransformColumns(Ints, List.Transform(stamps, (col) => {col, each if _="" then null else DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.FromText(_),0)), type nullable datetime})),
    Optional = if List.Contains(expected,"return_id") and name="analytics_refunds" then Table.ReplaceValue(UTC,"",null,Replacer.ReplaceValue,{"return_id"}) else UTC,
    Dates = if List.Contains(expected,"order_date") then Table.TransformColumns(Optional, {{"order_date", each Date.FromText(_, [Format="yyyy-MM-dd", Culture="en-US"]), type date}}) else Optional
in Dates'''}]
    types={}
    aliases={'orders':'stgOrders','items':'stgItems','products':'stgProducts','payments':'stgPayments','returns':'stgReturns','refunds':'stgRefunds'}
    countcols={'synthetic','quantity','item_no','payment_no','returned_units','reserved_return_units','item_records','ordered_units','paid_units','event_quantity','received_units','reserved_units'}
    def mlist(values):return '{'+', '.join(json.dumps(v) for v in values)+'}'
    for name,(key,cols) in views.items():
        alias=aliases[name.removeprefix('analytics_')]
        ints=[c for c in cols if c.endswith('_cents') or c in countcols]
        stamps=[c for c in cols if c.endswith('_at_utc')]
        expressions.append({'name':alias,'kind':'m','expression':f'fnRead("{name}", {mlist(cols)}, {mlist(ints)}, {mlist(stamps)})'})
        types[alias]={c:('int64' if c in ints else 'dateTime' if c in stamps or c=='order_date' else 'string') for c in cols}
    tables=[]
    visible={'DimPedido':{'order_status'},'DimProducto':{'product_code'},'FactPago':{'payment_status'},'FactDevolucion':{'return_status'},'FactReembolso':{'refund_status','refund_reason'},'DimFechaPedido':{'Date','Anio','MesNumero','AnioMes'}}
    def table(name,source,coltypes,calculated=False):
        columns=[]
        for col,typ in coltypes.items():
            c={'name':col,'dataType':typ,'sourceColumn':'['+col+']' if calculated else col,'summarizeBy':'none','isHidden':col not in visible.get(name,set()),'description':('Timestamp UTC sin conversion local.' if col.endswith('_at_utc') else 'Dato sintetico Aurelia; contrato de consumo v1.')}
            if typ=='dateTime':c['formatString']='yyyy-MM-dd HH:mm:ss'
            if col in ['Date','OrderDate']:
                c['formatString']='yyyy-MM-dd';c['annotations']=[{'name':'UnderlyingDateTimeDataType','value':'Date'}]
            if calculated:c.update(type='calculatedTableColumn',isNameInferred=False,isDataTypeInferred=False)
            columns.append(c)
        t={'name':name,'description':'Simulacion original PLATHEL. No resultados de un negocio real.','columns':columns,
           'partitions':[{'name':name,'mode':'import','source':{'type':'calculated' if calculated else 'm','expression':source}}]}
        if name=='DimFechaPedido':
            t['dataCategory']='Time';next(c for c in columns if c['name']=='Date')['isKey']=True
            next(c for c in columns if c['name']=='AnioMes')['sortByColumn']='AnioMesOrden'
        tables.append(t)
    table('DimPedido','''let
    S=Table.RenameColumns(Table.SelectColumns(stgOrders,{"order_id","order_status","order_date","order_at_utc"}),{{"order_date","OrderDate"}}),
    U=Table.RowCount(S)=Table.RowCount(Table.Distinct(S,{"order_id"})),
    Checked=if U then S else error "Pedido duplicado"
in Checked''',{'order_id':'string','order_status':'string','OrderDate':'dateTime','order_at_utc':'dateTime'})
    ordercols={c:typ for c,typ in types['stgOrders'].items() if c not in ['synthetic','currency','order_at_utc','order_date','order_status']}
    table('FactPedido','Table.SelectColumns(stgOrders,'+mlist(ordercols)+')',ordercols)
    for name,alias in [('FactArticulo','stgItems'),('FactPago','stgPayments')]:
        drop=['synthetic','currency','order_at_utc','order_status']
        table(name,'Table.RemoveColumns('+alias+','+mlist(drop)+')',{c:t for c,t in types[alias].items() if c not in drop})
    table('DimProducto','''let
    S=Table.SelectColumns(stgProducts,{"product_code"}),
    U=Table.RowCount(S)=Table.RowCount(Table.Distinct(S)),
    Checked=if U then S else error "Producto duplicado"
in Checked''',{'product_code':'string'})
    table('FactDevolucion','''let
    S=Table.RemoveColumns(stgReturns,{"synthetic","currency"}),
    K=Table.SelectColumns(stgItems,{"order_id","item_no","product_code"}),
    U=if Table.RowCount(K)=Table.RowCount(Table.Distinct(K,{"order_id","item_no"})) then K else error "Linea duplicada",
    J=Table.NestedJoin(S,{"order_id","item_no"},U,{"order_id","item_no"},"Item",JoinKind.LeftOuter),
    C=if List.AllTrue(List.Transform(J[Item],each Table.RowCount(_)=1)) then J else error "Linea ausente o multiple",
    E=Table.ExpandTableColumn(C,"Item",{"product_code"},{"product_code"}),
    Final=if Table.RowCount(E)=Table.RowCount(S) then E else error "Expansion invalida"
in Final''',{**{c:t for c,t in types['stgReturns'].items() if c not in ['synthetic','currency']},'product_code':'string'})
    table('FactReembolso','Table.RemoveColumns(stgRefunds,{"synthetic","currency"})',{c:t for c,t in types['stgRefunds'].items() if c not in ['synthetic','currency']})
    table('DimFechaPedido','''VAR Inicio = DATE(YEAR(MIN(DimPedido[OrderDate])),1,1)
VAR Fin = DATE(YEAR(MAX(DimPedido[OrderDate])),12,31)
RETURN ADDCOLUMNS(CALENDAR(Inicio,Fin),"Anio",YEAR([Date]),"MesNumero",MONTH([Date]),"AnioMes",FORMAT([Date],"yyyy-MM"),"AnioMesOrden",YEAR([Date])*100+MONTH([Date]))''',{'Date':'dateTime','Anio':'int64','MesNumero':'int64','AnioMes':'string','AnioMesOrden':'int64'},True)
    table('Medidas','DATATABLE("Auxiliar",INTEGER,{{0}})',{'Auxiliar':'int64'},True)
    dax=(ROOT/'docs/bi/MEASURES.dax').read_text(encoding='utf-8');dax=dax.split('EVALUATE')[0]
    blocks=re.findall(r'MEASURE Medidas\[([^\]]+)\]\s*=\s*(.*?)(?=\n\s*(?://[^\n]*\n\s*)?MEASURE|\Z)',dax,re.S)
    descriptions={}
    for line in (ROOT/'docs/BI_MEASURES.md').read_text(encoding='utf-8').splitlines():
        if line.startswith('| ') and line.count('|')==6:
            parts=[v.strip() for v in line.split('|')[1:-1]]
            descriptions[parts[0]]=parts[-1]
    measures=[]
    for name,expr in blocks:
        expr=re.sub(r'//[^\n]*','',expr).strip()
        helper=name.startswith('_')
        measures.append({'name':name,'expression':expr,'description':descriptions.get(name,'Control de filtros del modelo sintetico. No seguridad RLS.'),
                         'isHidden':helper,'formatString':('"USD "#,0.00' if 'USD' in name else '0.00' if helper else '#,0'),
                         'displayFolder':'00 Controles' if helper else '01 Indicadores sinteticos'})
    assert len(measures)==30 and sum(not m['isHidden'] for m in measures)==21
    next(t for t in tables if t['name']=='Medidas')['measures']=measures
    rel=[]
    def relation(dim,key,fact,fk):
        rel.append({'name':dim+'_'+fact,'fromTable':fact,'fromColumn':fk,'fromCardinality':'many','toTable':dim,'toColumn':key,'toCardinality':'one','crossFilteringBehavior':'oneDirection','isActive':True})
    relation('DimFechaPedido','Date','DimPedido','OrderDate')
    for fact in ['FactPedido','FactArticulo','FactPago','FactDevolucion','FactReembolso']:relation('DimPedido','order_id',fact,'order_id')
    for fact in ['FactArticulo','FactDevolucion']:relation('DimProducto','product_code',fact,'product_code')
    model={'name':'Aurelia_Semantic_v1','id':'Aurelia_Semantic_v1','compatibilityLevel':1600,'model':{'culture':'es-AR','sourceQueryCulture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','discourageImplicitMeasures':True,'tables':tables,'relationships':rel,'expressions':expressions,'annotations':[{'name':'__PBI_TimeIntelligenceEnabled','value':'0'},{'name':'PLATHEL_Project','value':'Aurelia_Semantic_v1'}]}}
    write_json(sm/'model.bim',model)
    write_json(sm/'definition.pbism',{'version':'4.0','settings':{}})
    write_json(output/'Aurelia.pbip',{'version':'1.0','artifacts':[{'report':{'path':'Aurelia.Report'}}],'settings':{'enableAutoRecovery':True}})
    write_json(report/'definition.pbir',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../Aurelia.SemanticModel'}}})
    write_json(report/'definition/version.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json','version':'2.0.0'})
    write_json(report/'definition/report.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.1.0/schema.json','themeCollection':{}})
    write_json(report/'definition/pages/pages.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json','pageOrder':['Validacion'],'activePageName':'Validacion'})
    write_json(report/'definition/pages/Validacion/page.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json','name':'Validacion','displayName':'Modelo semantico - sin dashboard','displayOption':'FitToPage','height':720,'width':1280})
    (sm/'DAXQueries').mkdir()
    (sm/'DAXQueries/Validacion.dax').write_text((ROOT/'docs/bi/VALIDATE.dax').read_text(encoding='utf-8'),encoding='utf-8')
    write_json(output/'implementation_manifest.json',{'synthetic':True,'tables':len(tables),'relationships':len(rel),'public_measures':21,'helper_measures':9,'source':'six existing Aurelia CSV exports','status':'GENERATED_NOT_PROCESSED'})
    print('BI_PROJECT_GENERATED tables=9 relationships=8 measures=30; NOT_ENGINE_VALIDATED')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'data/aurelia/bi/Aurelia_semantic_v1')
    parser.add_argument('--exports',type=Path,default=ROOT/'data/aurelia/runs/seed42-orders30/exports')
    a=parser.parse_args();generate(a.output,a.exports)
