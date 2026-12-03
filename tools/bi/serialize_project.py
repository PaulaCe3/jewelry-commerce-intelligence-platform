"""Serialización TOM/TMDL con bibliotecas ya instaladas. No cambia ExecutionPolicy."""
import argparse
from pathlib import Path
import subprocess
from validate_runtime import PS, ROOT, literal

def main(project):
    project=Path(project).resolve()
    if ROOT/'data/aurelia/bi' not in project.parents:raise ValueError('Fuera de area BI privada')
    model=project/'Aurelia.SemanticModel/model.bim'
    target=project/'Aurelia.SemanticModel/definition'
    if target.exists():raise FileExistsError('No sobrescribir TMDL existente')
    command=r'''
$ErrorActionPreference='Stop'
$bin=(Get-AppxPackage '*PowerBI*').InstallLocation+'/bin'
foreach($n in @('Microsoft.PowerBI.Amo.Core.dll','Microsoft.PowerBI.Tabular.dll','Microsoft.PowerBI.Tabular.Json.dll')){[Reflection.Assembly]::LoadFrom((Join-Path $bin $n))|Out-Null}
$db=[Microsoft.AnalysisServices.Tabular.JsonSerializer]::DeserializeDatabase([IO.File]::ReadAllText($SourcePath),$null,[Microsoft.AnalysisServices.CompatibilityMode]::PowerBI)
[Microsoft.AnalysisServices.Tabular.TmdlSerializer]::SerializeDatabaseToFolder($db,$TargetPath)
$check=[Microsoft.AnalysisServices.Tabular.TmdlSerializer]::DeserializeDatabaseFromFolder($TargetPath)
if($check.Model.Tables.Count -ne 9 -or $check.Model.Relationships.Count -ne 8){throw 'Metadatos incompatibles'}
Write-Output 'TOM_TMDL_ROUNDTRIP_PASS tables=9 relationships=8; NOT_ENGINE_PROCESSED'
'''
    prefix='$SourcePath='+literal(model)+';$TargetPath='+literal(target)+';'
    subprocess.run([str(PS),'-NoProfile','-NonInteractive','-Command',prefix+command],check=True)
    model.unlink() # solo la representacion alternativa nueva, tras validar TMDL

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',type=Path,required=True)
    main(p.parse_args().project)
