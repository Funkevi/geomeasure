. .\scripts\bootstrap.ps1
$dir=Resolve-ProjectPath 'dist/windows/TerraMetricsAI'
$dist=Split-Path $dir
$compiler='C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if(!(Test-Path $dir)){
 [void][IO.Directory]::CreateDirectory($dir)
 Copy-Item .local/envs/python $dir -Recurse
}
foreach($sub in 'web','src'){
 [void][IO.Directory]::CreateDirectory((Resolve-ProjectPath "dist/windows/TerraMetricsAI/$sub"))
 Copy-Item "$sub/*" "$dir\$sub" -Force
}
@('python311.zip','.','packages','..\src')|Set-Content "$dir\python\python311._pth" -Encoding ascii
& $compiler /nologo /target:winexe /platform:x64 "/out:$dir\TerraMetricsAI.exe" packaging\windows\Entry.cs
if($LASTEXITCODE){throw 'build'}
& $compiler /nologo /target:winexe /platform:x64 /define:SETUP "/out:$dist\TerraMetricsAI-Setup-x64.exe" packaging\windows\Entry.cs
if($LASTEXITCODE){throw 'setup'}
& .local\envs\python\python.exe -B packaging/windows/package.py manifest
if($LASTEXITCODE){throw 'Manifest'}
"GeoMeasure 0.2.1 unsigned x64" | Set-Content reports/build.txt -Encoding ascii
