"""Lista sesiones locales nuevas vacias o marcadas Aurelia, sin abrir PBIX."""
import json
import subprocess
from validate_runtime import PS

COMMAND=r'''
$ErrorActionPreference='Stop'
$pkg=Get-AppxPackage '*PowerBI*';$bin=$pkg.InstallLocation+'/bin'
foreach($f in @('Microsoft.PowerBI.Amo.Core.dll','Microsoft.PowerBI.Tabular.dll')){[Reflection.Assembly]::LoadFrom((Join-Path $bin $f))|Out-Null}
$rows=@()
foreach($proc in @(Get-CimInstance Win32_Process -Filter "Name='msmdsrv.exe'")){
    $parent=Get-Process -Id $proc.ParentProcessId -ErrorAction SilentlyContinue
    if($null -eq $parent -or $parent.ProcessName -ne 'PBIDesktop'){continue}
    $ports=@(Get-NetTCPConnection -OwningProcess $proc.ProcessId -State Listen|Select-Object -ExpandProperty LocalPort -Unique)
    if($ports.Count -ne 1){continue}
    $server=New-Object Microsoft.AnalysisServices.Tabular.Server
    try{
        $address='localhost:'+$ports[0];$server.Connect($address)
        foreach($db in $server.Databases){
            $marked=@($db.Model.Annotations|Where-Object {$_.Name -eq 'PLATHEL_Project' -and $_.Value -eq 'Aurelia_Semantic_v1'}).Count -eq 1
            if($marked -or $db.Model.Tables.Count -eq 0){
                $rows+=,[ordered]@{server=$address;database=$db.ID;pbiPid=$proc.ParentProcessId;tables=$db.Model.Tables.Count;aureliaMarker=$marked}
            }
        }
    }finally{$server.Disconnect()}
}
[ordered]@{powerBiVersion=[string]$pkg.Version;windowsPowerShell=$PSVersionTable.PSVersion.ToString();sdkAssemblyVersion=[Microsoft.AnalysisServices.Tabular.Server].Assembly.GetName().Version.ToString();sessions=$rows}|ConvertTo-Json -Depth 8
'''

if __name__=='__main__':
    result=subprocess.run([str(PS),'-NoProfile','-NonInteractive','-Command',COMMAND],check=True,capture_output=True)
    text=result.stdout.decode('utf-8',errors='replace')
    # Los metadatos JSON emitidos aqui contienen solo nombres ASCII y valores de version.
    print(json.dumps(json.loads(text),ensure_ascii=False,indent=2))
