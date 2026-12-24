. .\scripts\bootstrap.ps1
.local/envs/python/python.exe -B packaging/windows/package.py zip
if($LASTEXITCODE){throw 'ZIP'}
