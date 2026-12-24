. .\scripts\bootstrap.ps1
function Test-StrataBuild($path){
 $r=Start-Process -FilePath (Resolve-ProjectPath $path) -ArgumentList '--test' -WindowStyle Hidden -PassThru -Wait
 "$path exit $($r.ExitCode)"|Tee-Object -FilePath reports/windows.txt -Append
 if($r.ExitCode){throw 'Windows check failed'}
}
Test-StrataBuild 'dist/windows/TerraMetricsAI/TerraMetricsAI.exe'
if(!(Test-Path installed)){Test-StrataBuild 'dist/windows/TerraMetricsAI-Setup-x64.exe'}
Test-StrataBuild 'installed/TerraMetricsAI.exe'
