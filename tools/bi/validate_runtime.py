"""Ejecuta DAX mediante ADOMD instalado; nunca modifica una base ajena.

PowerShell se usa como cliente .NET Framework, sin cambiar ExecutionPolicy,
Invoke-Expression, instalaciones o herramientas auxiliares descargadas.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[2]
PS=Path('C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe')

def literal(value):
    return "'"+str(value).replace("'","''")+"'"

def row(measures):
    return 'ROW('+', '.join('"'+n+'", ['+m+']' for n,m in measures.items())+')'

def cases():
    names=['Pedidos','Pedidos pagados','Importe pedidos pagados USD','Importe medio esperado USD','Mediana importe esperado USD',
           'Min importe esperado USD','Max importe esperado USD','Unidades pedidas','Unidades pagadas','Importe articulos pagados USD',
           'Pedidos con articulos','Pagos capturados USD','Reembolsos completados USD','Saldo neto capturado USD','Devoluciones eventos',
           'Unidades por evento devolucion','Unidades devueltas recibidas','Unidades devolucion pendientes','Reembolsos eventos',
           'Reembolsos comprometidos USD','Reembolsos pendientes USD']
    values=[30,15,920,62.5,52.5,5,185,135,64,920,30,920,14,906,5,5,3,1,7,16,2]
    tests=[]
    def add(id,m,expected,filters=None,scope='AUTOMATICO'):
        expr=row(m)
        if filters:expr='CALCULATETABLE('+expr+', '+', '.join(filters)+')'
        tests.append({'id':id,'scope':scope,'query':'EVALUATE '+expr,'expected':[expected]})
    money={'Pedidos':'Pedidos','PAID':'Pedidos pagados','ImportePAID':'Importe pedidos pagados USD','Capturado':'Pagos capturados USD','Reembolsado':'Reembolsos completados USD','Neto':'Saldo neto capturado USD'}
    add('V01',dict(zip(names,names)),dict(zip(names,values)))
    for id,status,count in [('V02','OPEN',10),('V03','CANCELLED',5)]:
        add(id,money,{'Pedidos':count,'PAID':0,'ImportePAID':0,'Capturado':0,'Reembolsado':0,'Neto':0},[f'TREATAS({{"{status}"}}, DimPedido[order_status])'])
    product={'Unidades':'Unidades pedidas','PAID':'Unidades pagadas','Importe':'Importe articulos pagados USD','PedidosConArticulos':'Pedidos con articulos','Recibidas':'Unidades devueltas recibidas','Cabeceras':'Pedidos','Capturado':'Pagos capturados USD','Reembolsado':'Reembolsos completados USD','Neto':'Saldo neto capturado USD'}
    add('V04',product,{'Unidades':74,'PAID':39,'Importe':640,'PedidosConArticulos':30,'Recibidas':2,'Cabeceras':None,'Capturado':None,'Reembolsado':None,'Neto':None},['TREATAS({"SIM-RING"}, DimProducto[product_code])'])
    add('V05',product,{'Unidades':25,'PAID':11,'Importe':120,'PedidosConArticulos':14,'Recibidas':0,'Cabeceras':None,'Capturado':None,'Reembolsado':None,'Neto':None},['TREATAS({"SIM-PENDANT"}, DimProducto[product_code])'])
    add('V06',{'Eventos':'Devoluciones eventos','Nominal':'Unidades por evento devolucion','Recibidas':'Unidades devueltas recibidas','Pendientes':'Unidades devolucion pendientes','Neto':'Saldo neto capturado USD','Pedidos':'Pedidos'},
        {'Eventos':1,'Nominal':1,'Recibidas':0,'Pendientes':1,'Neto':None,'Pedidos':None},['TREATAS({"REQUESTED"}, FactDevolucion[return_status])'])
    add('V07',{'Eventos':'Reembolsos eventos','Completado':'Reembolsos completados USD','Pendiente':'Reembolsos pendientes USD','Comprometido':'Reembolsos comprometidos USD','Capturado':'Pagos capturados USD','Neto':'Saldo neto capturado USD'},
        {'Eventos':1,'Completado':0,'Pendiente':2,'Comprometido':2,'Capturado':None,'Neto':None},['TREATAS({"REQUESTED"}, FactReembolso[refund_status])'])
    add('V08',{'Capturado':'Pagos capturados USD','Reembolsado':'Reembolsos completados USD','Neto':'Saldo neto capturado USD'},
        {'Capturado':0,'Reembolsado':None,'Neto':None},['TREATAS({"FAILED"}, FactPago[payment_status])'])
    period={k:money[k] for k in ['Pedidos','Capturado','Reembolsado','Neto']}
    add('V09',period,{'Pedidos':15,'Capturado':385,'Reembolsado':14,'Neto':371},['DATESBETWEEN(DimFechaPedido[Date],DATE(2025,1,1),DATE(2025,1,15))'])
    add('V10',period,{'Pedidos':15,'Capturado':535,'Reembolsado':0,'Neto':535},['DATESBETWEEN(DimFechaPedido[Date],DATE(2025,1,16),DATE(2025,1,30))'])
    add('V11',{'Pedidos':'Pedidos','Capturado':'Pagos capturados USD','Neto':'Saldo neto capturado USD','Media':'Importe medio esperado USD'},
        {'Pedidos':0,'Capturado':0,'Neto':0,'Media':None},['TREATAS({DATE(2025,2,1)},DimFechaPedido[Date])'])
    add('V12',product,{'Unidades':39,'PAID':39,'Importe':640,'PedidosConArticulos':15,'Recibidas':2,'Cabeceras':None,'Capturado':None,'Reembolsado':None,'Neto':None},
        ['TREATAS({"SIM-RING"},DimProducto[product_code])','TREATAS({"PAID"},DimPedido[order_status])'])
    add('V13',dict(zip(names,names)),dict.fromkeys(names),['TREATAS({"SIM-RING"},DimProducto[product_code])','TREATAS({"REQUESTED"},FactReembolso[refund_status])'])
    tests.append({'id':'V14','scope':'PARCIAL_DAX_SIN_INTERACCION_UI','query':'EVALUATE CALCULATETABLE(ROW("Antes",[Saldo neto capturado USD],"Despues",CALCULATE([Saldo neto capturado USD],REMOVEFILTERS(DimProducto))),TREATAS({"SIM-RING"},DimProducto[product_code]))','expected':[{'Antes':None,'Despues':906}]})
    tests.append({'id':'V15','scope':'AUTOMATICO','query':'EVALUATE UNION(SUMMARIZECOLUMNS(DimProducto[product_code],"Unidades",[Unidades pedidas],"PedidosConArticulos",[Pedidos con articulos]),ROW("product_code","TOTAL","Unidades",[Unidades pedidas],"PedidosConArticulos",[Pedidos con articulos]))',
                  'expected':[{'product_code':'SIM-EARRING','Unidades':36,'PedidosConArticulos':19},{'product_code':'SIM-PENDANT','Unidades':25,'PedidosConArticulos':14},{'product_code':'SIM-RING','Unidades':74,'PedidosConArticulos':30},{'product_code':'TOTAL','Unidades':135,'PedidosConArticulos':30}]})
    add('V16',period,{'Pedidos':30,'Capturado':920,'Reembolsado':14,'Neto':906},scope='PARCIAL_SIN_GUARDAR_REABRIR_DESKTOP')
    return tests

def main(server,database,project,pbi_pid):
    if not re.fullmatch(r'localhost:\d{1,5}',server) or not re.fullmatch(r'[a-zA-Z0-9_-]+',database):raise ValueError('Solo motor local e ID explicito')
    project=Path(project).resolve()
    if ROOT/'data/aurelia/bi' not in project.parents:raise ValueError('Proyecto fuera del area BI privada')
    report=project/'qa';report.mkdir(exist_ok=True)
    result_path=report/'validation_results.json'
    result_path.write_text(json.dumps({'status':'RUNNING','startedUtc':datetime.now(timezone.utc).isoformat()}),encoding='utf-8')
    baseline=json.loads((ROOT/'data/aurelia/eda/seed42-orders30-v1/results.json').read_text(encoding='utf-8'))
    sources={name:ROOT/'data/aurelia/runs/seed42-orders30'/name for name in baseline['input_sha256']}
    def sha(path):
        with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    inputs_before={name:sha(path) for name,path in sources.items()}
    assert inputs_before==baseline['input_sha256'],'Fuentes no coinciden con el EDA aceptado'
    tests=cases();requests=report/'validation_requests.json';requests.write_text(json.dumps(tests,ensure_ascii=False,indent=2),encoding='utf-8')
    observed=report/'observed.json'
    command=r'''
$ErrorActionPreference='Stop'
$bin=(Get-AppxPackage '*PowerBI*').InstallLocation+'/bin'
foreach($f in @('Microsoft.PowerBI.Amo.Core.dll','Microsoft.PowerBI.Tabular.dll','Microsoft.PowerBI.AdomdClient.dll')){[Reflection.Assembly]::LoadFrom((Join-Path $bin $f))|Out-Null}
$port=[int](($ServerName -split ':')[1])
$listeners=@(Get-NetTCPConnection -LocalPort $port -State Listen)
if($listeners.Count -lt 1){throw 'Motor no disponible'}
$engine=Get-CimInstance Win32_Process -Filter ('ProcessId='+$listeners[0].OwningProcess)
if($engine.Name -ne 'msmdsrv.exe' -or $engine.ParentProcessId -ne $ExpectedPbiPid){throw 'El motor no pertenece a la sesion autorizada'}
$s=New-Object Microsoft.AnalysisServices.Tabular.Server
$s.Connect($ServerName)
$target=@($s.Databases|Where-Object {$_.ID -eq $DatabaseId})
if($target.Count -ne 1){throw 'ID de base no coincide'}
$db=$target[0]
$marker=@($db.Model.Annotations|Where-Object {$_.Name -eq 'PLATHEL_Project' -and $_.Value -eq 'Aurelia_Semantic_v1'})
if($marker.Count -ne 1){throw 'No es el proyecto Aurelia marcado'}
$tableInfo=@($db.Model.Tables|ForEach-Object { [ordered]@{name=$_.Name;partitionState=[string]$_.Partitions[0].State;columns=$_.Columns.Count;measures=$_.Measures.Count} })
$rels=@($db.Model.Relationships|ForEach-Object { [ordered]@{name=$_.Name;active=$_.IsActive;from=$_.FromTable.Name;fromColumn=$_.FromColumn.Name;fromCardinality=[string]$_.FromCardinality;to=$_.ToTable.Name;toColumn=$_.ToColumn.Name;toCardinality=[string]$_.ToCardinality;direction=[string]$_.CrossFilteringBehavior} })
$measureInfo=@($db.Model.Tables['Medidas'].Measures|ForEach-Object { [ordered]@{name=$_.Name;hidden=$_.IsHidden;format=$_.FormatString;description=$_.Description} })
$conn=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection
$conn.ConnectionString='Data Source='+$ServerName+';Initial Catalog='+$DatabaseId+';Application Name=PLATHEL BI QA'
$conn.Open()
$schemaCmd=$conn.CreateCommand()
$schemaCmd.CommandText='EVALUATE ROW("DimPedido",COUNTROWS(DimPedido),"FactPedido",COUNTROWS(FactPedido),"FactArticulo",COUNTROWS(FactArticulo),"FactPago",COUNTROWS(FactPago),"FactDevolucion",COUNTROWS(FactDevolucion),"FactReembolso",COUNTROWS(FactReembolso),"DimProducto",COUNTROWS(DimProducto),"DimFechaPedido",COUNTROWS(DimFechaPedido),"Medidas",COUNTROWS(Medidas))'
$schemaReader=$schemaCmd.ExecuteReader();$schemaCounts=[ordered]@{}
while($schemaReader.Read()){
    for($i=0;$i -lt $schemaReader.FieldCount;$i++){
        $n=$schemaReader.GetName($i) -replace '^.*\[([^\]]+)\]$','$1'
        $schemaCounts[$n]=$schemaReader.GetValue($i)
    }
}
$schemaReader.Close()
$results=@()
foreach($test in (Get-Content -LiteralPath $RequestsPath -Raw -Encoding UTF8|ConvertFrom-Json)){
    $cmd=$conn.CreateCommand();$cmd.CommandText=$test.query;$cmd.CommandTimeout=60
    $reader=$cmd.ExecuteReader();$rows=@()
    while($reader.Read()){
        $record=[ordered]@{}
        for($i=0;$i -lt $reader.FieldCount;$i++){
            $name=$reader.GetName($i) -replace '^.*\[([^\]]+)\]$','$1'
            $record[$name]=if($reader.IsDBNull($i)){$null}else{$reader.GetValue($i)}
        }
        $rows+=,$record
    }
    $reader.Close();$results+=,[ordered]@{id=$test.id;rows=$rows}
}
$conn.Close()
$snapshot=Join-Path $ProjectPath 'engine_snapshot'
if(!(Test-Path -LiteralPath $snapshot)){[Microsoft.AnalysisServices.Tabular.TmdlSerializer]::SerializeDatabaseToFolder($db,$snapshot)}
[ordered]@{culture=$db.Model.Culture;tables=$tableInfo;rowCounts=$schemaCounts;relationships=$rels;measures=$measureInfo;calendarCategory=$db.Model.Tables['DimFechaPedido'].DataCategory;calendarKey=$db.Model.Tables['DimFechaPedido'].Columns['Date'].IsKey;expressions=@($db.Model.Expressions|ForEach-Object {$_.Name});results=$results}|ConvertTo-Json -Depth 20|Set-Content -LiteralPath $ObservedPath -Encoding UTF8
$s.Disconnect()
'''
    variables={'ServerName':server,'DatabaseId':database,'RequestsPath':requests,'ObservedPath':observed,'ProjectPath':project}
    prefix=';'.join('$'+n+'='+literal(v) for n,v in variables.items())+';$ExpectedPbiPid='+str(int(pbi_pid))+';'
    subprocess.run([str(PS),'-NoProfile','-NonInteractive','-Command',prefix+command],check=True)
    data=json.loads(observed.read_text(encoding='utf-8-sig'))
    assert len(data['tables'])==9 and all(t['partitionState']=='Ready' for t in data['tables']),data['tables']
    assert len(data['relationships'])==8 and all(r['active'] and r['direction']=='OneDirection' and r['fromCardinality']=='Many' and r['toCardinality']=='One' for r in data['relationships'])
    assert len(data['measures'])==30 and sum(m['hidden'] for m in data['measures'])==9
    assert all(m['hidden']==m['name'].startswith('_') and m['description'] for m in data['measures'])
    edges={(r['from'],r['fromColumn'],r['to'],r['toColumn']) for r in data['relationships']}
    expected_edges={('DimPedido','OrderDate','DimFechaPedido','Date')}
    expected_edges|={(f,'order_id','DimPedido','order_id') for f in ['FactPedido','FactArticulo','FactPago','FactDevolucion','FactReembolso']}
    expected_edges|={(f,'product_code','DimProducto','product_code') for f in ['FactArticulo','FactDevolucion']}
    assert edges==expected_edges
    assert data['calendarCategory']=='Time' and data['calendarKey'] is True
    base_expressions={'pExportFolder','fnRead','stgOrders','stgItems','stgProducts','stgPayments','stgReturns','stgRefunds'}
    assert set(data['expressions']) in (base_expressions,base_expressions|{'srcAurelia'})
    assert data['rowCounts']=={'DimPedido':30,'FactPedido':30,'FactArticulo':70,'FactPago':35,'FactDevolucion':5,'FactReembolso':7,'DimProducto':3,'DimFechaPedido':365,'Medidas':1},data['rowCounts']
    def equal(a,b):
        if a is None or b is None:return a is b
        if isinstance(a,(float,int)) and isinstance(b,(float,int)):return math.isclose(a,b,rel_tol=0,abs_tol=1e-9)
        return a==b
    summary=[]
    for test,result in zip(tests,data['results']):
        assert result['id']==test['id']
        actual=result['rows']
        if isinstance(actual,dict):actual=[actual]
        expected=test['expected']
        key=lambda r:json.dumps(r,sort_keys=True)
        actual=sorted(actual,key=key);expected=sorted(expected,key=key)
        passed=len(actual)==len(expected) and all(set(a)==set(b) and all(equal(a[k],b[k]) for k in a) for a,b in zip(actual,expected))
        summary.append({'id':test['id'],'scope':test['scope'],'dax_pass':passed,'expected':expected,'observed':actual})
    assert inputs_before=={name:sha(path) for name,path in sources.items()},'Fuentes alteradas durante validacion'
    output={'status':'PASSED_DAX_DESKTOP_PENDING' if all(t['dax_pass'] for t in summary) else 'FAILED',
            'executedUtc':datetime.now(timezone.utc).isoformat(),'server':server,'database':database,'pbiPid':pbi_pid,
            'input_sha256':inputs_before,'engine':'Power BI Desktop local / ADOMD','metadata_pass':True,'cases':summary,'all_dax_pass':all(t['dax_pass'] for t in summary),
            'manual_pending':['V14 interaccion real Borrar seleccion','V16 guardar, cerrar, reabrir y actualizar en Desktop']}
    (report/'validation_results.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'metadata_pass':True,'dax_pass':sum(t['dax_pass'] for t in summary),'dax_cases':len(summary),'manual_pending':output['manual_pending']},ensure_ascii=False))
    if not output['all_dax_pass']:
        for case in summary:
            if not case['dax_pass']:print(json.dumps(case,ensure_ascii=False))
        raise SystemExit(1)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--server',required=True);p.add_argument('--database',required=True);p.add_argument('--project',type=Path,required=True);p.add_argument('--pbi-pid',type=int,required=True)
    a=p.parse_args();main(a.server,a.database,a.project,a.pbi_pid)
