param([int]$Port=8093,[switch]$CodexDemo)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$prefix=if($CodexDemo){'data\assurance-demo-codex-'}else{'data\assurance-demo-'}
$assuranceRun=Join-Path $PSScriptRoot ($prefix+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $assuranceRun | Out-Null
$env:HVAC_DB=Join-Path $assuranceRun 'assurance.db'
$env:HVAC_TEST='1'
$env:HVAC_AI_PROVIDER='fallback'
$env:HVAC_CODEX_DEMO=if($CodexDemo){'1'}else{'0'}
if($CodexDemo){Write-Host 'Personal fictional demo: manual Terra review uses your signed-in Codex plan allowance.'}
python -m app.assurance_demo
if($LASTEXITCODE -ne 0){throw 'Fictional database preparation failed'}
Write-Host "Resume this session later with HVAC_DB=$env:HVAC_DB and HVAC_TEST=1"
Write-Host 'Open the printed URL with /?view=assurance and select Charlotte / owner.'
python -m app.launch --port $Port
