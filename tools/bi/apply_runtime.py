"""Aplica TOM solo a sesion NUEVA vacia o refresca un modelo Aurelia marcado.

No lanza ni guarda PBIX. Puerto y PID deben corresponder a la sesion independiente.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
from validate_runtime import ROOT, PS, literal

def main(server,database,project,pbi_pid,initialize):
    if not re.fullmatch(r'localhost:\d{1,5}',server) or not re.fullmatch(r'[a-zA-Z0-9_-]+',database):raise ValueError('Solo motor local explicito')
    project=Path(project).resolve()
    if ROOT/'data/aurelia/bi' not in project.parents:raise ValueError('Solo proyecto BI privado')
    report=project/'qa';report.mkdir(exist_ok=True)
    (report/'refresh.json').write_text(json.dumps({'status':'RUNNING'}),encoding='utf-8')
    command=r'''
$ErrorActionPreference='Stop'
$bin=(Get-AppxPackage '*PowerBI*').InstallLocation+'/bin'
foreach($n in @('Microsoft.PowerBI.Amo.Core.dll','Microsoft.PowerBI.Tabular.dll')){[Reflection.Assembly]::LoadFrom((Join-Path $bin $n))|Out-Null}
$port=[int](($ServerName -split ':')[1]);$listeners=@(Get-NetTCPConnection -LocalPort $port -State Listen)
if($listeners.Count -lt 1){throw 'Motor ausente'}
$engine=Get-CimInstance Win32_Process -Filter ('ProcessId='+$listeners[0].OwningProcess)
if($engine.Name -ne 'msmdsrv.exe' -or $engine.ParentProcessId -ne $ExpectedPbiPid){throw 'Sesion ajena'}
$s=New-Object Microsoft.AnalysisServices.Tabular.Server;$s.Connect($ServerName)
$targets=@($s.Databases|Where-Object {$_.ID -eq $DatabaseId})
if($targets.Count -ne 1){throw 'ID de base distinto'}
$db=$targets[0]
if($Initialize){
    if($db.Model.Tables.Count -ne 0){throw 'Inicializar requiere base NUEVA VACIA. No se reemplaza un modelo existente'}
    $source=[Microsoft.AnalysisServices.Tabular.TmdlSerializer]::DeserializeDatabaseFromFolder($DefinitionPath)
    $source.Model.Culture=$db.Model.Culture;$source.Model.Collation=$db.Model.Collation
    $source.Model.CopyTo($db.Model)
    $db.Model.SaveChanges()|Out-Null
}
$marker=@($db.Model.Annotations|Where-Object {$_.Name -eq 'PLATHEL_Project' -and $_.Value -eq 'Aurelia_Semantic_v1'})
if($marker.Count -ne 1 -or $db.Model.Tables.Count -ne 9){throw 'Modelo no marcado o esquema distinto'}
$db.Model.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Full)
$db.Model.SaveChanges()|Out-Null
[ordered]@{metadataApplied=$Initialize;refresh='COMPLETED';culture=$db.Model.Culture;tables=$db.Model.Tables.Count;relationships=$db.Model.Relationships.Count;datetimeUtc=[DateTime]::UtcNow.ToString('o')}|ConvertTo-Json|Set-Content -LiteralPath $ReportPath -Encoding UTF8
$s.Disconnect()
Write-Output 'TOM_REFRESH_COMPLETED; Desktop Save/Reopen NOT validated'
'''
    args={'ServerName':server,'DatabaseId':database,'DefinitionPath':project/'Aurelia.SemanticModel/definition','ReportPath':report/'refresh.json'}
    prefix=';'.join('$'+n+'='+literal(v) for n,v in args.items())+';$ExpectedPbiPid='+str(int(pbi_pid))+';$Initialize='+('$true' if initialize else '$false')+';'
    subprocess.run([str(PS),'-NoProfile','-NonInteractive','-Command',prefix+command],check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--server',required=True);p.add_argument('--database',required=True);p.add_argument('--project',type=Path,required=True);p.add_argument('--pbi-pid',type=int,required=True)
    p.add_argument('--initialize-empty',action='store_true',help='Nunca reemplaza un modelo con tablas')
    a=p.parse_args();main(a.server,a.database,a.project,a.pbi_pid,a.initialize_empty)
