$ErrorActionPreference='Stop'
$root='D:\Chatgpt projects\TerraMetrics-AI'
if ((Get-Location).Path -cne $root -or (Get-PSDrive D).DisplayRoot -or (Get-PSDrive D).Free -lt 500MB){throw 'Check project directory and disk'}
foreach($p in 'D:\','D:\Chatgpt projects',$root){if((Get-Item -LiteralPath $p).Attributes -band 1024){throw 'Reparse point'}}
function Resolve-ProjectPath([string]$name){
 $p=$root
 foreach($part in ($name -split '[\\/]')){
 if($part -notmatch '^[\w. -]+$' -or $part -match '[ .]$|^(con|prn|aux|nul|com\d|lpt\d)(\.|$)'){throw 'Invalid path'}
 $p=Join-Path $p $part
 if((Test-Path -LiteralPath $p) -and ((Get-Item -Force -LiteralPath $p).Attributes -band 1024)){throw 'Link denied'}
 }
 return $p
}
$local=Resolve-ProjectPath '.local'
foreach($key in ('TEMP TMP TMPDIR CPL_TMPDIR PIP_CACHE_DIR CONDA_PKGS_DIRS CONDA_ENVS_PATH PYTHONPYCACHEPREFIX TORCH_HOME HF_HOME XDG_CACHE_HOME npm_config_cache MPLCONFIGDIR QTWEBENGINE_PROFILE QTWEBENGINE_CACHE_PATH MLFLOW_TRACKING_URI DOTNET_CLI_HOME NUGET_PACKAGES PYTEST_DEBUG_TEMPROOT PYTHONUSERBASE HOME APPDATA LOCALAPPDATA USERPROFILE' -split ' ')){
 $dest=if($key -in 'TEMP','TMP','TMPDIR','CPL_TMPDIR'){'temp'}elseif($key -eq 'CONDA_ENVS_PATH'){'envs'}else{"cache\$key"}
 [Environment]::SetEnvironmentVariable($key,(Resolve-ProjectPath ".local\$dest"),'Process')
}
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$env:PIP_DISABLE_PIP_VERSION_CHECK='1'
$env:HF_HUB_OFFLINE='1'
$env:PYTHONNOUSERSITE='1'
foreach($d in '.local\temp','.local\cache','.local\envs','.local\logs','.local\state','docs','reports','scripts','src','tests','web','data\raw','runs','runtime','packaging\windows','dist\windows'){
 [void][IO.Directory]::CreateDirectory((Resolve-ProjectPath $d))
}

