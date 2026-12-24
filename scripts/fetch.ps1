param([switch]$Audit)
. .\scripts\bootstrap.ps1
$url='https://www.sciencebase.gov/catalog/item/5702a5a3e4b0328dcb817435?format=json'
$catalog=Resolve-ProjectPath 'data/raw/item.json'
if(!(Test-Path -LiteralPath $catalog)){
 $pending=Resolve-ProjectPath 'data/raw/item.json.partial'
 curl.exe -q -fsS --proto '=https' --max-time 60 --max-filesize 2000000 $url -o $pending
 if($LASTEXITCODE){throw 'USGS metadata unavailable'}
 $item=Get-Content $pending -Raw | ConvertFrom-Json
 if($item.id -ne '5702a5a3e4b0328dcb817435'){throw 'Source ID'}
 [IO.File]::Move($pending,$catalog)
}
$j=Get-Content $catalog -Raw|ConvertFrom-Json
$expected=[ordered]@{'11_01'='18583d2f9cc51738c18cd9b5cabfcc25';'12_01'='3f5c369008abaf9d259f0e0df450663f'}
if($Audit){$expected['07_01']='982cdf911efd02ef16670db63118651b';$expected['11_10']='2d9ae1663bb2ac1cffba20c81544e23d'}
foreach($day in $expected.Keys){
 $name="sr530_2014_$day.zip"
 $f=@($j.files | Where-Object name -eq $name)
 if($f.Count -ne 1 -or $f[0].url -notlike 'https://www.sciencebase.gov/catalog/file/get/5702a5a3e4b0328dcb817435*' -or $f[0].checksum.value -ne $expected[$day]){throw 'Unexpected provider revision'}
 $p=Resolve-ProjectPath "data/raw/$name"
 if(!(Test-Path $p)){
  $tmp=Resolve-ProjectPath "data/raw/$name.partial"
  curl.exe -q -fsSL --proto '=https' --max-time 900 --max-filesize 173000000 -C - $f[0].url -o $tmp
  if($LASTEXITCODE){throw "Incomplete $name. Rerun fetch to resume."}
  if((Get-FileHash $tmp -Algorithm MD5).Hash -ne $expected[$day]){throw 'Archive mismatch'}
  [IO.File]::Move($tmp,$p)
 }
 if((Get-FileHash $p -Algorithm MD5).Hash -ne $expected[$day]){throw "Archive mismatch $name"}
 "Verified $name"
}

