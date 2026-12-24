. .\scripts\bootstrap.ps1
$id='5702a5a3e4b0328dcb817435'
$dir=Resolve-ProjectPath ('data/quarantine/'+[guid]::NewGuid().ToString('N'))
[void][IO.Directory]::CreateDirectory($dir)
$prior=Resolve-ProjectPath 'data/raw/overview.xml'
if(Test-Path -LiteralPath $prior){[IO.File]::Move($prior,"$dir\original.xml")}
$catalog="https://www.sciencebase.gov/catalog/item/"+$id+"?format=json"
curl.exe -q -fsS --max-time 45 --max-filesize 1000000 $catalog -o "$dir\catalog.json"
if($LASTEXITCODE){throw 'Catalog unavailable'}
$j=Get-Content "$dir\catalog.json" -Raw |ConvertFrom-Json
$f=@($j.files|Where-Object name -eq SR530_SfM_DEMs_metadata_overview.xml)
if($f.Count -ne 1 -or $f[0].url -notlike "https://www.sciencebase.gov/catalog/file/get/$id*" -or $f[0].checksum.type -ne 'MD5'){throw 'Unexpected metadata source'}
$file=$f[0]
$urls=@($file.url,$file.viewUri)
foreach($i in 0,1){
 if($urls[$i] -notlike "https://www.sciencebase.gov/catalog/file/get/$id*"){throw 'Provider'}
 $dest="$dir\copy$i.xml"
 curl.exe -q -fsSL --proto '=https' --max-time 45 --max-filesize 1000000 $urls[$i] -o $dest
 if($LASTEXITCODE){continue}
 $hash=(Get-FileHash $dest -Algorithm MD5).Hash
 [pscustomobject]@{time=[datetime]::UtcNow;provider=$urls[$i];revision=$file.dateUploaded;expected=$file.checksum.value;observed=$hash;bytes=(Get-Item $dest).Length;match=($hash -eq $file.checksum.value);sha256=(Get-FileHash $dest).Hash}|ConvertTo-Json|Tee-Object "$dir\check$i.json"
}
$dir
