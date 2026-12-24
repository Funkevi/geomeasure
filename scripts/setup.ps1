. .\scripts\bootstrap.ps1
$zip=Resolve-ProjectPath '.local/temp/python.zip'
curl.exe -q -fsS --max-time 90 https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip -o $zip
if($LASTEXITCODE){throw 'python'}
if((Get-FileHash $zip).Hash -ne "009D6BF7E3B2DDCA3D784FA09F90FE54336D5B60F0E0F305C37F400BF83CFD3B"){throw "Python checksum"}
$z=[IO.Compression.ZipFile]::OpenRead($zip)
if(($z.Entries|Measure-Object Length -Sum).Sum -gt 60MB){throw 'size'}
$names=@{}
foreach($e in $z.Entries){$null=Resolve-ProjectPath ('.local/envs/python/'+$e.FullName);if($names[$e.FullName] -or ($e.ExternalAttributes -band 0xf0000000) -eq 0xa0000000){throw 'archive'};$names[$e.FullName]=1}
$z.Dispose()
[IO.Compression.ZipFile]::ExtractToDirectory($zip,(Resolve-ProjectPath '.local/envs/python'))
$py='.local/envs/python'
if((Get-AuthenticodeSignature "$py/python.exe").Status -ne 'Valid'){throw 'signature'}
@('python311.zip','.','packages','../../../src')|Set-Content "$py/python311._pth" -Encoding ascii
$w=(curl.exe -q -fsS https://pypi.org/pypi/pip/25.1.1/json | ConvertFrom-Json).urls|Where-Object filename -like '*.whl'
curl.exe -q -fsS $w.url -o .local/temp/pip.whl
if((Get-FileHash .local/temp/pip.whl).Hash -ne $w.digests.sha256){throw 'pip'}
& "$py/python.exe" -B -c "import sys,runpy;sys.path.insert(0,'.local/temp/pip.whl');runpy.run_module('pip',run_name='__main__')" install --only-binary=:all: --no-compile --target "$py/packages" -r requirements.lock > .local/logs/packages.txt
if($LASTEXITCODE){throw "Package install failed"}
