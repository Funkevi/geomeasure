. .\scripts\bootstrap.ps1
foreach($x in 'C:\outside','..\outside','\\host\share','file:ads'){
 $reject=$false
 try{$null=Resolve-ProjectPath $x}catch{$reject=$true}
 if(!$reject){throw 'path test failed'}
}
"Isolation checks passed. Root $root"
"OS $([Environment]::OSVersion) PowerShell $($PSVersionTable.PSVersion) CPU $env:PROCESSOR_IDENTIFIER"
"Free D: $((Get-PSDrive D).Free) bytes"
"GPU Intel Iris Xe 31.0.101.4502 per CIM inventory, CPU only"
(Get-Command curl.exe).Source
(Get-Item C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe).VersionInfo.FileVersion
.local/envs/python/python.exe -B -c "import sys,tempfile,importlib.metadata as m, rasterio,PySide6;print(sys.executable,sys.version,tempfile.gettempdir(),rasterio.__gdal_version__);print(*sorted(d.name+'=='+d.version+' '+str(d.metadata.get('License-Expression') or d.metadata.get('License',''))[:30] for d in m.distributions()),sep='\n')"
