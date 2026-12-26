param([int]$Port=8093)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$assuranceRun=Join-Path $PSScriptRoot ('data\assurance-demo-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $assuranceRun | Out-Null
$env:HVAC_DB=Join-Path $assuranceRun 'assurance.db'
$env:HVAC_TEST='1'
$env:HVAC_AI_PROVIDER='fallback'
python -m app.assurance_demo
if($LASTEXITCODE -ne 0){throw 'Fictional database preparation failed'}
Write-Host "Resume this session later with HVAC_DB=$env:HVAC_DB and HVAC_TEST=1"
Write-Host 'Open the printed URL with /?view=assurance and select Charlotte / owner.'
python -m app.launch --port $Port
